"""
KURAL — RoBERTa-large 7-class emotion classifier.
Kaggle-ready.

Run:
  !python train_roberta_cls.py --epochs 10 --batch-size 16 --skip-download
"""

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.utils import resample
from sklearn.model_selection import train_test_split

# ── CONFIGURE THIS ────────────────────────────────────────────────────────────
import os
CAPESTONE_DIR = Path(os.environ.get("CAPESTONE_DIR", "/kaggle/input/kural-dataset"))
MODEL_OUT     = Path("/kaggle/working/kural-roberta")
# ─────────────────────────────────────────────────────────────────────────────

DATASET        = CAPESTONE_DIR / "datasets" / "kural_merged_dataset.csv"
AUG_SPLITS_DIR = CAPESTONE_DIR / "datasets" / "splits"   # output of augment_train.py
EXTRA_DIR      = CAPESTONE_DIR / "datasets" / "extra"
SPLITS_DIR     = Path("/kaggle/working/splits")

BASE_MODEL     = "roberta-large"
MAX_LENGTH     = 128  # GoEmotions median ~60 tokens; 128 covers 99%+ without wasting compute
TARGET_COUNT   = 3000    # 7 x 3,000 = 21,000 balanced train samples (anxiety has ~991 real)
MIN_CLASS_SIZE = 3000    # resample fallback if class falls below this

GOEMOTIONS_LABELS = [
    "admiration", "amusement", "anger", "annoyance", "approval", "caring",
    "confusion", "curiosity", "desire", "disappointment", "disapproval",
    "disgust", "embarrassment", "excitement", "fear", "gratitude", "grief",
    "joy", "love", "nervousness", "optimism", "pride", "realization", "relief",
    "remorse", "sadness", "surprise", "neutral",
]

GE_TO_7 = {
    "admiration": "joy", "amusement": "joy", "excitement": "joy",
    "gratitude": "joy", "love": "joy", "pride": "joy", "joy": "joy",
    "relief": "joy", "caring": "joy",
    # optimism: keep only clearly positive-future labels; curiosity/surprise → confusion
    "optimism": "optimism", "approval": "optimism", "desire": "optimism",
    "anger": "anger", "annoyance": "anger", "disgust": "anger", "disapproval": "anger",
    "fear": "anxiety", "nervousness": "anxiety", "embarrassment": "anxiety",
    # curiosity and surprise are cognitively ambiguous → confusion bucket
    "confusion": "confusion", "realization": "confusion",
    "curiosity": "confusion", "surprise": "confusion",
    "sadness": "sadness", "grief": "sadness", "remorse": "sadness", "disappointment": "sadness",
    "neutral": "neutral",
}

KURAL_LABELS = ["joy", "neutral", "anger", "optimism", "confusion", "sadness", "anxiety"]
LABEL2ID = {l: i for i, l in enumerate(KURAL_LABELS)}
ID2LABEL  = {i: l for i, l in enumerate(KURAL_LABELS)}

TEST_SIZE = 0.10
VAL_SIZE  = 0.10


# ── Helpers ───────────────────────────────────────────────────────────────────

def _pull(ds, label_field, label_value, text_field="text"):
    rows = []
    for split in ds.keys():
        rows += [str(r[text_field]).strip() for r in ds[split] if r[label_field] == label_value]
    return rows


def _pull_empathetic(ds, emotion_set):
    rows = []
    for split in ds.keys():
        rows += [
            r["utterance"].replace("_comma_", ",").strip()
            for r in ds[split] if r["context"] in emotion_set
        ]
    return rows


def _safe_load(name, config=None):
    from datasets import load_dataset
    try:
        ds = load_dataset(name, config) if config else load_dataset(name)
        print(f"  [ok]   {name}")
        return ds
    except Exception as e:
        print(f"  [skip] {name}: {e}")
        return None


# ── Download ──────────────────────────────────────────────────────────────────

def download_extra():
    EXTRA_DIR.mkdir(parents=True, exist_ok=True)
    print("[KURAL] Downloading external datasets...\n")

    ds_dair   = _safe_load("dair-ai/emotion",               "split"  )
    ds_tweet  = _safe_load("cardiffnlp/tweet_eval",         "emotion")
    ds_emp    = _safe_load("facebook/empathetic_dialogues"            )
    ds_dialog = _safe_load("roskoN/daily_dialog"                      )

    semeval = {"anxiety": [], "anger": [], "joy": [], "sadness": [], "optimism": []}
    ds_sem = _safe_load("cardiffnlp/sem_eval_2018_task_1", "subtask5.english")
    if ds_sem:
        for split in ds_sem.keys():
            for r in ds_sem[split]:
                t = str(r["Tweet"]).strip()
                if r.get("fear") or r.get("disgust"):           semeval["anxiety"].append(t)
                if r.get("anger"):                              semeval["anger"].append(t)
                if r.get("joy"):                                semeval["joy"].append(t)
                if r.get("sadness"):                            semeval["sadness"].append(t)
                if r.get("optimism") or r.get("anticipation"): semeval["optimism"].append(t)

    isear_anxiety = []
    ds_isear = _safe_load("google-research-datasets/isear")
    if ds_isear:
        for split in ds_isear.keys():
            for r in ds_isear[split]:
                if r.get("label") in ["fear", "guilt", "shame"]:
                    isear_anxiety.append(str(r["text"]).strip())

    xed_anxiety = []
    ds_xed = _safe_load("Helsinki-NLP/xed_en_fi")
    if ds_xed:
        for split in ds_xed.keys():
            for r in ds_xed[split]:
                if 2 in r.get("labels", []):
                    xed_anxiety.append(str(r["sentence"]).strip())

    wassa_anxiety = []
    ds_wassa = _safe_load("caisa-aut/wassa2017")
    if ds_wassa:
        for split in ds_wassa.keys():
            for r in ds_wassa[split]:
                if str(r.get("emotion", "")).lower() == "fear":
                    wassa_anxiety.append(str(r["text"]).strip())

    sources = {
        "joy": (
            (_pull(ds_dair,  "label", 1) if ds_dair  else []) +
            (_pull(ds_tweet, "label", 1) if ds_tweet else []) +
            semeval["joy"]
        ),
        "neutral": (
            [
                utt.strip()
                for split in ds_dialog.keys()
                for r in ds_dialog[split]
                for utt, act in zip(r["dialog"], r["act"])
                if act == 1
            ] if ds_dialog else []
        ),
        "anger": (
            (_pull(ds_dair,  "label", 3) if ds_dair  else []) +
            (_pull(ds_tweet, "label", 0) if ds_tweet else []) +
            semeval["anger"]
        ),
        "optimism": (
            (_pull(ds_tweet, "label", 2) if ds_tweet else []) +
            (_pull_empathetic(ds_emp, {"hopeful", "anticipating", "excited", "proud", "prepared", "trusting"}) if ds_emp else []) +
            semeval["optimism"]
        ),
        "confusion": (
            (_pull_empathetic(ds_emp, {"confused", "surprised", "curious", "apprehensive"}) if ds_emp else []) +
            semeval.get("confusion", [])
        ),
        "sadness": (
            (_pull(ds_dair,  "label", 0) if ds_dair  else []) +
            (_pull(ds_tweet, "label", 3) if ds_tweet else []) +
            (_pull_empathetic(ds_emp, {"sad", "grieving", "lonely", "devastated", "disappointed", "guilty", "ashamed"}) if ds_emp else []) +
            semeval["sadness"]
        ),
        "anxiety": (
            (_pull(ds_dair,  "label", 4) if ds_dair  else []) +
            (_pull_empathetic(ds_emp, {"afraid", "anxious", "terrified", "nervous", "apprehensive", "embarrassed"}) if ds_emp else []) +
            isear_anxiety + xed_anxiety + wassa_anxiety +
            semeval["anxiety"]
        ),
    }

    print("\n[KURAL] Saving extra data:")
    for cls, texts in sources.items():
        df = pd.DataFrame({"text": texts, "label": cls}).drop_duplicates("text").dropna()
        if len(df) < MIN_CLASS_SIZE:
            needed = MIN_CLASS_SIZE - len(df)
            print(f"  {cls:<12} {len(df):>6,} — below {MIN_CLASS_SIZE:,}, resampling to fill {needed:,}...")
            df_fill = resample(df, replace=True, n_samples=MIN_CLASS_SIZE, random_state=42)
            df = df_fill
        df = df.head(21000)
        df.to_csv(EXTRA_DIR / f"extra_{cls}.csv", index=False)
        print(f"  {cls:<12} {len(df):>8,} rows saved")


# ── Load + merge ──────────────────────────────────────────────────────────────

def load_raw() -> pd.DataFrame:
    df = pd.read_csv(DATASET)[["text", "label"]].dropna()
    df["text"] = df["text"].astype(str)
    df = df[df["label"].isin(KURAL_LABELS)].reset_index(drop=True)
    df_base = df

    extra_frames = []
    if EXTRA_DIR.exists():
        for csv_path in sorted(EXTRA_DIR.glob("*.csv")):
            df_extra = pd.read_csv(csv_path)[["text", "label"]].dropna()
            df_extra = df_extra[df_extra["label"].isin(KURAL_LABELS)]
            df_extra["text"] = df_extra["text"].astype(str)
            extra_frames.append(df_extra)

    if extra_frames:
        df_all = pd.concat([df_base] + extra_frames, ignore_index=True)
        return df_all.drop_duplicates("text").reset_index(drop=True)

    return df_base


# ── Split ─────────────────────────────────────────────────────────────────────

def stratified_split(df_raw):
    train_val, test = train_test_split(
        df_raw, test_size=TEST_SIZE, stratify=df_raw["label"], random_state=42
    )
    train, val = train_test_split(
        train_val, test_size=VAL_SIZE, stratify=train_val["label"], random_state=42
    )
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


# ── Balance ───────────────────────────────────────────────────────────────────

def balance_train(df_train: pd.DataFrame) -> pd.DataFrame:
    balanced = []
    print(f"\n[KURAL] Balancing train to exactly {TARGET_COUNT:,} per class:")
    for cls in KURAL_LABELS:
        subset = df_train[df_train["label"] == cls]
        n = len(subset)
        if n < TARGET_COUNT:
            subset = resample(subset, replace=True,  n_samples=TARGET_COUNT, random_state=42)
            print(f"  {cls:<12} {n:>8,} -> {TARGET_COUNT:,} (upsampled)")
        elif n > TARGET_COUNT:
            subset = resample(subset, replace=False, n_samples=TARGET_COUNT, random_state=42)
            print(f"  {cls:<12} {n:>8,} -> {TARGET_COUNT:,} (downsampled)")
        else:
            print(f"  {cls:<12} {n:>8,} (exact)")
        balanced.append(subset)
    df_bal = pd.concat(balanced).sample(frac=1, random_state=42).reset_index(drop=True)
    print(f"  Total: {len(df_bal):,}  ({len(KURAL_LABELS)} x {TARGET_COUNT:,})")
    return df_bal


def compute_class_weights(labels):
    counts = np.bincount(labels, minlength=len(KURAL_LABELS)).astype(float)
    counts = np.where(counts == 0, 1.0, counts)
    return (counts.sum() / (len(KURAL_LABELS) * counts)).astype(np.float32)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs",        type=int,   default=10)
    parser.add_argument("--batch-size",    type=int,   default=8)
    parser.add_argument("--lr",            type=float, default=2e-5)
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--use-augmented", action="store_true",
                        help="Use pre-built augmented splits from datasets/splits/")
    parser.add_argument("--resume-from-checkpoint", type=str, default=None)
    args = parser.parse_args()

    import torch
    from datasets import Dataset
    from transformers import (
        AutoTokenizer, AutoModelForSequenceClassification,
        TrainingArguments, Trainer, EarlyStoppingCallback,
    )

    # ── Augmented path: use pre-split files from augment_train.py ──
    if args.use_augmented:
        train_path = AUG_SPLITS_DIR / "train_augmented.csv"
        val_path   = AUG_SPLITS_DIR / "val.csv"
        test_path  = AUG_SPLITS_DIR / "test.csv"
        if not train_path.exists():
            raise FileNotFoundError(
                f"{train_path} not found. Run: python datasets/augment_train.py first."
            )
        print("[KURAL] Using pre-augmented splits from datasets/splits/")
        df_train = pd.read_csv(train_path)[["text", "label"]].dropna()
        df_val   = pd.read_csv(val_path)[["text", "label"]].dropna()
        df_test  = pd.read_csv(test_path)[["text", "label"]].dropna()
        df_train["text"] = df_train["text"].astype(str)
        df_val["text"]   = df_val["text"].astype(str)
        df_test["text"]  = df_test["text"].astype(str)
        print(f"  Train: {len(df_train):,}  Val: {len(df_val):,}  Test: {len(df_test):,}")
        print("\n[KURAL] Train class distribution (augmented):")
        vc = df_train["label"].value_counts()
        for cls in KURAL_LABELS:
            print(f"  {cls:<12} {vc.get(cls, 0):>8,}")
        # No further balancing needed — augment_train.py already balanced to TARGET
        df_train_bal = df_train.sample(frac=1, random_state=42).reset_index(drop=True)
        train_label_ids = [LABEL2ID[l] for l in df_train_bal["label"]]
        class_weights   = compute_class_weights(train_label_ids)
        SPLITS_DIR.mkdir(parents=True, exist_ok=True)
        df_test.to_csv(SPLITS_DIR / "test.csv", index=False)
        df_val.to_csv(SPLITS_DIR  / "val_raw.csv", index=False)

    # ── Standard path: load merged CSV, split, balance ──
    else:
        # Step 1 — download
        if not args.skip_download and not any(EXTRA_DIR.glob("*.csv")):
            download_extra()
        else:
            print("[KURAL] Extra data found — skipping download")

        # Step 2 — load + merge
        print("\n[KURAL] Loading and merging all data...")
        df_raw = load_raw()
        print("\n[KURAL] Class counts after merge:")
        counts = df_raw["label"].value_counts()
        for cls in KURAL_LABELS:
            print(f"  {cls:<12} {counts.get(cls, 0):>8,}")

        # Step 3 — split
        print("\n[KURAL] Stratified split...")
        df_train, df_val, df_test = stratified_split(df_raw)
        print(f"  Train: {len(df_train):,}  Val: {len(df_val):,}  Test: {len(df_test):,}")
        SPLITS_DIR.mkdir(parents=True, exist_ok=True)
        df_test.to_csv(SPLITS_DIR / "test.csv",    index=False)
        df_val.to_csv( SPLITS_DIR / "val_raw.csv", index=False)

        # Step 4 — class weights (before balancing)
        train_label_ids = [LABEL2ID[l] for l in df_train["label"]]
        class_weights   = compute_class_weights(train_label_ids)

        # Step 5 — balance to exactly TARGET_COUNT per class
        df_train_bal = balance_train(df_train)

    # Step 6 — tokenize
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True, max_length=MAX_LENGTH, padding="max_length")

    ds_train = Dataset.from_dict({
        "text":   df_train_bal["text"].tolist(),
        "labels": [LABEL2ID[l] for l in df_train_bal["label"]],
    }).map(tokenize, batched=True, remove_columns=["text"])

    ds_val = Dataset.from_dict({
        "text":   df_val["text"].tolist(),
        "labels": [LABEL2ID[l] for l in df_val["label"]],
    }).map(tokenize, batched=True, remove_columns=["text"])

    print(f"\n[KURAL] Train: {len(ds_train):,}  Val: {len(ds_val):,}")

    # Step 7 — model
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=len(KURAL_LABELS), id2label=ID2LABEL, label2id=LABEL2ID,
    )

    weights_tensor = torch.tensor(class_weights)

    class WeightedTrainer(Trainer):
        def compute_loss(self, model, inputs, return_outputs=False, **kwargs):
            labels = inputs.pop("labels")
            outputs = model(**inputs)
            loss = torch.nn.functional.cross_entropy(
                outputs.logits, labels,
                weight=weights_tensor.to(outputs.logits.device),
            )
            return (loss, outputs) if return_outputs else loss

    def compute_metrics(eval_pred):
        preds, label_ids = eval_pred
        pred_ids = np.argmax(preds, axis=-1)
        acc = float((pred_ids == label_ids).mean())
        f1_scores = []
        for cls_id in range(len(KURAL_LABELS)):
            tp = int(((pred_ids == cls_id) & (label_ids == cls_id)).sum())
            fp = int(((pred_ids == cls_id) & (label_ids != cls_id)).sum())
            fn = int(((pred_ids != cls_id) & (label_ids == cls_id)).sum())
            prec = tp / (tp + fp) if (tp + fp) else 0.0
            rec  = tp / (tp + fn) if (tp + fn) else 0.0
            f1   = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
            f1_scores.append(f1)
        return {"accuracy": acc, "macro_f1": float(np.mean(f1_scores))}

    training_args = TrainingArguments(
        output_dir=str(MODEL_OUT),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.lr,
        warmup_ratio=0.06,
        weight_decay=0.01,
        gradient_accumulation_steps=4,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        save_total_limit=2,
        fp16=torch.cuda.is_available(),
        report_to="none",
    )

    trainer = WeightedTrainer(
        model=model,
        args=training_args,
        train_dataset=ds_train,
        eval_dataset=ds_val,
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)],
    )

    print("\n[KURAL] Training...")
    trainer.train(resume_from_checkpoint=args.resume_from_checkpoint)
    trainer.save_model(str(MODEL_OUT))
    tokenizer.save_pretrained(str(MODEL_OUT))
    print(f"\n[KURAL] Model saved -> {MODEL_OUT}")
    print(f"[KURAL] Run eval_model.py to evaluate on held-out test set.")


if __name__ == "__main__":
    main()
