# ============================================================
# KURAL RoBERTa 7D — Complete Colab Training Script
# Upload this file to Colab and run: !python kural_train_colab.py
# Or paste each section into separate cells.
# ============================================================

# ── CELL 1: Install dependencies ────────────────────────────
# !pip install -q transformers==4.40.0 datasets scikit-learn pandas numpy torch

# ── CELL 2: Mount Drive ──────────────────────────────────────
# from google.colab import drive
# drive.mount('/content/drive')

# ── CELL 3: All imports ──────────────────────────────────────
import ast
import os
import sys
import json
import math
import random
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer,
    RobertaModel,
    get_cosine_schedule_with_warmup,
)

# ── CELL 4: Configuration ────────────────────────────────────
# Change DRIVE_ROOT to your actual Google Drive CapeStone path
DRIVE_ROOT   = Path("/content/drive/MyDrive/CapeStone")
DATASET_PATH = DRIVE_ROOT / "datasets" / "kural_encoded_dataset.csv"
MODEL_OUT    = DRIVE_ROOT / "model" / "kural_roberta_7d_v2"
CHECKPOINT   = MODEL_OUT / "best_checkpoint.pt"

BASE_MODEL   = "roberta-base"   # free T4 fits base; large needs A100
MAX_LEN      = 128
BATCH_SIZE   = 16               # 16 works on free T4 with base
GRAD_ACCUM   = 2                # effective batch = 32
EPOCHS       = 8
LR           = 2e-5
WEIGHT_DECAY = 0.01
WARMUP_RATIO = 0.1
DROPOUT      = 0.2
SEED         = 42
VAL_SPLIT    = 0.10
TEST_SPLIT   = 0.10
DEVICE       = "cuda" if torch.cuda.is_available() else "cpu"

DIMS = [
    "Stress",
    "Anxiety",
    "Depressive Affect",
    "Positive Affect",
    "Cognitive Clarity",
    "Social Connectedness",
    "Motivation",
]

print(f"Device : {DEVICE}")
print(f"Dataset: {DATASET_PATH}")
print(f"Output : {MODEL_OUT}")
MODEL_OUT.mkdir(parents=True, exist_ok=True)

# ── CELL 5: Reproducibility ──────────────────────────────────
def set_seed(seed=42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

set_seed(SEED)


# ── CELL 6: Label mapping (28 GoEmotions → 7D) ──────────────
GOEMOTIONS_LABELS = [
    "admiration","amusement","anger","annoyance","approval","caring",
    "confusion","curiosity","desire","disappointment","disapproval",
    "disgust","embarrassment","excitement","fear","gratitude","grief",
    "joy","love","nervousness","optimism","pride","realization","relief",
    "remorse","sadness","surprise","neutral",
]

EMOTION_TO_7D = {
    "admiration":     [0.05,0.05,0.00,0.70,0.50,0.40,0.60],
    "amusement":      [0.05,0.05,0.00,0.80,0.50,0.50,0.60],
    "anger":          [0.80,0.50,0.30,0.10,0.30,0.20,0.30],
    "annoyance":      [0.60,0.40,0.20,0.15,0.35,0.25,0.30],
    "approval":       [0.05,0.05,0.00,0.60,0.55,0.45,0.55],
    "caring":         [0.05,0.10,0.05,0.65,0.50,0.70,0.55],
    "confusion":      [0.40,0.45,0.25,0.20,0.15,0.30,0.25],
    "curiosity":      [0.10,0.15,0.05,0.55,0.60,0.40,0.65],
    "desire":         [0.15,0.20,0.10,0.60,0.45,0.35,0.70],
    "disappointment": [0.50,0.40,0.55,0.15,0.30,0.25,0.20],
    "disapproval":    [0.45,0.35,0.30,0.15,0.35,0.25,0.25],
    "disgust":        [0.50,0.40,0.45,0.10,0.30,0.20,0.20],
    "embarrassment":  [0.45,0.55,0.40,0.15,0.25,0.20,0.20],
    "excitement":     [0.10,0.15,0.00,0.75,0.55,0.50,0.75],
    "fear":           [0.60,0.85,0.35,0.10,0.25,0.20,0.20],
    "gratitude":      [0.05,0.05,0.00,0.75,0.55,0.60,0.60],
    "grief":          [0.40,0.50,0.85,0.05,0.20,0.15,0.10],
    "joy":            [0.05,0.05,0.00,0.90,0.60,0.65,0.75],
    "love":           [0.05,0.10,0.05,0.85,0.50,0.75,0.65],
    "nervousness":    [0.55,0.80,0.35,0.15,0.30,0.25,0.30],
    "optimism":       [0.05,0.10,0.00,0.70,0.60,0.50,0.75],
    "pride":          [0.05,0.05,0.00,0.75,0.55,0.45,0.70],
    "realization":    [0.20,0.25,0.15,0.45,0.65,0.35,0.50],
    "relief":         [0.10,0.15,0.10,0.65,0.55,0.45,0.55],
    "remorse":        [0.45,0.50,0.60,0.15,0.30,0.25,0.20],
    "sadness":        [0.40,0.45,0.75,0.10,0.25,0.20,0.15],
    "surprise":       [0.20,0.30,0.10,0.50,0.45,0.35,0.45],
    "neutral":        [0.25,0.25,0.20,0.45,0.50,0.40,0.45],
}

MAPPING_MATRIX = np.array(
    [EMOTION_TO_7D[l] for l in GOEMOTIONS_LABELS], dtype=np.float32
)

def multilabel_to_7d(label_vector):
    vec = np.array(label_vector, dtype=np.float32)
    active = np.where(vec == 1)[0]
    if len(active) == 0:
        probs = np.zeros(28, dtype=np.float32)
        probs[GOEMOTIONS_LABELS.index("neutral")] = 1.0
    else:
        probs = vec / vec.sum()
    result = (MAPPING_MATRIX * probs[:, None]).sum(axis=0)
    return np.clip(result, 0.0, 1.0)


# ── CELL 7: Load and split dataset ──────────────────────────
def load_dataset():
    print(f"Loading {DATASET_PATH} ...")
    df = pd.read_csv(DATASET_PATH)
    df = df.dropna(subset=["text", "label_vector"])
    df = df.drop_duplicates(subset=["text"]).reset_index(drop=True)
    print(f"  Rows after dedup: {len(df):,}")

    texts, labels = [], []
    for _, row in df.iterrows():
        vec = ast.literal_eval(row["label_vector"])
        target = multilabel_to_7d(vec)
        texts.append(str(row["text"]).strip())
        labels.append(target)

    labels = np.array(labels, dtype=np.float32)
    print(f"  Label shape : {labels.shape}")
    print(f"  Label mean  : {labels.mean(axis=0).round(3)}")
    print(f"  Label std   : {labels.std(axis=0).round(3)}")
    return texts, labels


def split_data(texts, labels):
    n = len(texts)
    idx = np.random.permutation(n)
    n_test = int(n * TEST_SPLIT)
    n_val  = int(n * VAL_SPLIT)
    test_idx  = idx[:n_test]
    val_idx   = idx[n_test:n_test + n_val]
    train_idx = idx[n_test + n_val:]

    def pick(i):
        return [texts[j] for j in i], labels[i]

    tr_t, tr_l = pick(train_idx)
    va_t, va_l = pick(val_idx)
    te_t, te_l = pick(test_idx)
    print(f"  Train: {len(tr_t):,}  Val: {len(va_t):,}  Test: {len(te_t):,}")

    # Save held-out test split BEFORE any oversampling
    test_df = pd.DataFrame({"text": te_t})
    for i, d in enumerate(DIMS):
        test_df[d] = te_l[:, i]
    test_path = MODEL_OUT / "test_split.csv"
    test_df.to_csv(test_path, index=False)
    print(f"  Test split saved -> {test_path}")
    return tr_t, tr_l, va_t, va_l, te_t, te_l


# ── CELL 8: PyTorch Dataset ──────────────────────────────────
class EmotionDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_len=128):
        self.encodings = tokenizer(
            texts, truncation=True, max_length=max_len,
            padding="max_length", return_tensors="pt"
        )
        self.labels = torch.tensor(labels, dtype=torch.float32)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return {
            "input_ids":      self.encodings["input_ids"][idx],
            "attention_mask": self.encodings["attention_mask"][idx],
            "labels":         self.labels[idx],
        }


# ── CELL 9: Model ────────────────────────────────────────────
class KuralRoberta7D(nn.Module):
    def __init__(self, base=BASE_MODEL, dropout=DROPOUT, hidden=256):
        super().__init__()
        self.roberta = RobertaModel.from_pretrained(base)
        hs = self.roberta.config.hidden_size
        self.head = nn.Sequential(
            nn.Linear(hs, hidden),
            nn.LayerNorm(hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, 7),
            nn.Sigmoid(),
        )

    def mean_pool(self, hidden, mask):
        m = mask.unsqueeze(-1).float()
        return (hidden * m).sum(1) / m.sum(1).clamp(min=1e-9)

    def forward(self, input_ids, attention_mask):
        out = self.roberta(input_ids=input_ids, attention_mask=attention_mask)
        pooled = self.mean_pool(out.last_hidden_state, attention_mask)
        return self.head(pooled)


# ── CELL 10: Metrics ─────────────────────────────────────────
def compute_metrics(preds, targets, tol=0.10):
    preds   = np.array(preds)
    targets = np.array(targets)
    rmse    = float(np.sqrt(np.mean((preds - targets) ** 2)))
    mae     = float(np.mean(np.abs(preds - targets)))
    dim_acc = float(np.mean(np.abs(preds - targets) <= tol))
    sample_acc = float(np.mean(
        np.all(np.abs(preds - targets) <= tol, axis=1)
    ))
    per_dim = {}
    for i, d in enumerate(DIMS):
        p, t = preds[:, i], targets[:, i]
        per_dim[d] = {
            "rmse": float(np.sqrt(np.mean((p - t) ** 2))),
            "mae":  float(np.mean(np.abs(p - t))),
            "acc":  float(np.mean(np.abs(p - t) <= tol)),
        }
    return rmse, mae, dim_acc, sample_acc, per_dim


# ── CELL 11: Training loop ───────────────────────────────────
def train_epoch(model, loader, optimizer, scheduler, scaler):
    model.train()
    total_loss = 0.0
    loss_fn = nn.SmoothL1Loss()
    optimizer.zero_grad()

    for step, batch in enumerate(loader):
        ids  = batch["input_ids"].to(DEVICE)
        mask = batch["attention_mask"].to(DEVICE)
        tgt  = batch["labels"].to(DEVICE)

        with torch.cuda.amp.autocast(enabled=(DEVICE == "cuda")):
            out  = model(ids, mask)
            loss = loss_fn(out, tgt) / GRAD_ACCUM

        scaler.scale(loss).backward()

        if (step + 1) % GRAD_ACCUM == 0:
            scaler.unscale_(optimizer)
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            optimizer.zero_grad()

        total_loss += loss.item() * GRAD_ACCUM

    return total_loss / len(loader)


def eval_epoch(model, loader):
    model.eval()
    loss_fn = nn.SmoothL1Loss()
    total_loss = 0.0
    all_preds, all_tgts = [], []

    with torch.no_grad():
        for batch in loader:
            ids  = batch["input_ids"].to(DEVICE)
            mask = batch["attention_mask"].to(DEVICE)
            tgt  = batch["labels"].to(DEVICE)
            out  = model(ids, mask)
            total_loss += loss_fn(out, tgt).item()
            all_preds.append(out.cpu().numpy())
            all_tgts.append(tgt.cpu().numpy())

    preds   = np.concatenate(all_preds)
    targets = np.concatenate(all_tgts)
    rmse, mae, dim_acc, sample_acc, per_dim = compute_metrics(preds, targets)
    return total_loss / len(loader), rmse, mae, dim_acc, sample_acc, per_dim


# ── CELL 12: Tiny-data overfit test ─────────────────────────
def tiny_data_test(tokenizer):
    print("\n" + "="*55)
    print("STEP 2 — TINY DATA OVERFIT TEST (30 samples)")
    print("="*55)
    df = pd.read_csv(DATASET_PATH).dropna(subset=["text","label_vector"])
    df = df.drop_duplicates("text").sample(30, random_state=42)
    texts = df["text"].astype(str).tolist()
    labels = []
    for raw in df["label_vector"]:
        labels.append(multilabel_to_7d(ast.literal_eval(raw)))
    labels = np.array(labels, dtype=np.float32)

    ds  = EmotionDataset(texts, labels, tokenizer, MAX_LEN)
    dl  = DataLoader(ds, batch_size=30, shuffle=False)
    mdl = KuralRoberta7D(dropout=0.0).to(DEVICE)
    opt = torch.optim.AdamW(mdl.parameters(), lr=5e-4)
    fn  = nn.SmoothL1Loss()

    # gradient check
    mdl.train()
    batch = next(iter(dl))
    out = mdl(batch["input_ids"].to(DEVICE), batch["attention_mask"].to(DEVICE))
    loss = fn(out, batch["labels"].to(DEVICE))
    loss.backward()
    grads = [p.grad.norm().item() for p in mdl.parameters()
             if p.grad is not None and p.grad.norm() > 0]
    assert len(grads) > 0, "FAIL: No gradients!"
    print(f"  Gradient check PASS ({len(grads)} param groups)")
    opt.zero_grad()

    # overfit
    for ep in range(150):
        opt.zero_grad()
        batch = next(iter(dl))
        out = mdl(batch["input_ids"].to(DEVICE), batch["attention_mask"].to(DEVICE))
        loss = fn(out, batch["labels"].to(DEVICE))
        loss.backward()
        nn.utils.clip_grad_norm_(mdl.parameters(), 1.0)
        opt.step()
        if (ep+1) % 50 == 0:
            print(f"  Epoch {ep+1:3d} | Loss: {loss.item():.5f}")

    mdl.eval()
    with torch.no_grad():
        batch = next(iter(dl))
        preds = mdl(batch["input_ids"].to(DEVICE),
                    batch["attention_mask"].to(DEVICE)).cpu().numpy()

    var = preds.var(axis=0).mean()
    final_loss = loss.item()
    passed = final_loss < 0.02 and var > 1e-4

    print(f"\n  Final loss : {final_loss:.5f}  (target < 0.02)")
    print(f"  Pred var   : {var:.5f}  (target > 1e-4)")
    print(f"  4 sample predictions:")
    for i in range(4):
        p = " ".join(f"{v:.3f}" for v in preds[i])
        t = " ".join(f"{v:.3f}" for v in labels[i])
        print(f"    [{i}] pred={p}")
        print(f"         tgt ={t}")

    if passed:
        print("\n  TINY DATA TEST PASSED — proceeding to full training")
    else:
        print("\n  TINY DATA TEST FAILED — check model/data before continuing")
        raise RuntimeError("Tiny data test failed")

    del mdl
    torch.cuda.empty_cache() if DEVICE == "cuda" else None


# ── CELL 13: Main training ───────────────────────────────────
def main():
    set_seed(SEED)

    # Load data
    texts, labels = load_dataset()
    tr_t, tr_l, va_t, va_l, te_t, te_l = split_data(texts, labels)

    # Tokenizer
    print(f"\nLoading tokenizer: {BASE_MODEL}")
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

    # Tiny-data test first
    tiny_data_test(tokenizer)

    # Datasets
    print("\nTokenizing datasets...")
    tr_ds = EmotionDataset(tr_t, tr_l, tokenizer, MAX_LEN)
    va_ds = EmotionDataset(va_t, va_l, tokenizer, MAX_LEN)
    te_ds = EmotionDataset(te_t, te_l, tokenizer, MAX_LEN)

    tr_dl = DataLoader(tr_ds, batch_size=BATCH_SIZE, shuffle=True,  num_workers=2, pin_memory=True)
    va_dl = DataLoader(va_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=2, pin_memory=True)
    te_dl = DataLoader(te_ds, batch_size=BATCH_SIZE, shuffle=False, num_workers=2, pin_memory=True)

    # Model
    print(f"\nBuilding model: {BASE_MODEL}")
    model = KuralRoberta7D().to(DEVICE)
    total_params = sum(p.numel() for p in model.parameters())
    trainable    = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  Total params    : {total_params:,}")
    print(f"  Trainable params: {trainable:,}")

    # Optimizer + scheduler
    no_decay = ["bias", "LayerNorm.weight"]
    param_groups = [
        {"params": [p for n,p in model.named_parameters()
                    if not any(nd in n for nd in no_decay)],
         "weight_decay": WEIGHT_DECAY},
        {"params": [p for n,p in model.named_parameters()
                    if any(nd in n for nd in no_decay)],
         "weight_decay": 0.0},
    ]
    optimizer = torch.optim.AdamW(param_groups, lr=LR)
    total_steps  = (len(tr_dl) // GRAD_ACCUM) * EPOCHS
    warmup_steps = int(total_steps * WARMUP_RATIO)
    scheduler = get_cosine_schedule_with_warmup(
        optimizer, num_warmup_steps=warmup_steps,
        num_training_steps=total_steps
    )
    scaler = torch.cuda.amp.GradScaler(enabled=(DEVICE == "cuda"))

    # Training
    print(f"\n{'='*55}")
    print(f"STEP 3 — FULL TRAINING")
    print(f"  Epochs       : {EPOCHS}")
    print(f"  Batch size   : {BATCH_SIZE} x {GRAD_ACCUM} accum = {BATCH_SIZE*GRAD_ACCUM}")
    print(f"  LR           : {LR}")
    print(f"  Total steps  : {total_steps:,}")
    print(f"  Warmup steps : {warmup_steps:,}")
    print(f"{'='*55}")

    best_val_loss = float("inf")
    best_epoch    = 0
    history       = []
    patience      = 3
    no_improve    = 0

    for epoch in range(1, EPOCHS + 1):
        tr_loss = train_epoch(model, tr_dl, optimizer, scheduler, scaler)
        va_loss, rmse, mae, dim_acc, samp_acc, per_dim = eval_epoch(model, va_dl)

        history.append({
            "epoch": epoch, "train_loss": tr_loss, "val_loss": va_loss,
            "rmse": rmse, "mae": mae, "dim_acc": dim_acc, "sample_acc": samp_acc
        })

        print(f"Epoch {epoch:2d}/{EPOCHS} | "
              f"Train={tr_loss:.4f} | Val={va_loss:.4f} | "
              f"RMSE={rmse:.4f} | DimAcc={dim_acc:.3f} | SampAcc={samp_acc:.3f}")

        if va_loss < best_val_loss:
            best_val_loss = va_loss
            best_epoch    = epoch
            no_improve    = 0
            torch.save({
                "epoch": epoch,
                "model_state": model.state_dict(),
                "val_loss": va_loss,
                "rmse": rmse,
                "dim_acc": dim_acc,
                "sample_acc": samp_acc,
                "per_dim": per_dim,
            }, CHECKPOINT)
            print(f"  *** Best checkpoint saved (epoch {epoch}) ***")
        else:
            no_improve += 1
            if no_improve >= patience:
                print(f"  Early stopping at epoch {epoch} (no improvement for {patience} epochs)")
                break

    # Save history
    with open(MODEL_OUT / "training_history.json", "w") as f:
        json.dump(history, f, indent=2)

    print(f"\nBest epoch    : {best_epoch}")
    print(f"Best val loss : {best_val_loss:.4f}")

    return model, tokenizer, te_dl, te_t, te_l, best_epoch


# ── CELL 14: Load best checkpoint and evaluate ───────────────
def evaluate_best(model, tokenizer, te_dl, te_t, te_l):
    print(f"\n{'='*55}")
    print("STEP 6 — LOADING BEST CHECKPOINT")
    print(f"{'='*55}")

    ckpt = torch.load(CHECKPOINT, map_location=DEVICE)
    model.load_state_dict(ckpt["model_state"])
    print(f"  Loaded epoch  : {ckpt['epoch']}")
    print(f"  Val loss      : {ckpt['val_loss']:.4f}")
    print(f"  Val RMSE      : {ckpt['rmse']:.4f}")
    print(f"  Val DimAcc    : {ckpt['dim_acc']:.3f}")
    print(f"  Val SampAcc   : {ckpt['sample_acc']:.3f}")

    # Test set evaluation
    te_loss, rmse, mae, dim_acc, samp_acc, per_dim = eval_epoch(model, te_dl)

    print(f"\n{'='*55}")
    print("HELD-OUT TEST SET RESULTS")
    print(f"{'='*55}")
    print(f"  Test Loss     : {te_loss:.4f}")
    print(f"  RMSE          : {rmse:.4f}")
    print(f"  MAE           : {mae:.4f}")
    print(f"  Dim Accuracy  : {dim_acc:.3f}  (target >= 0.90)")
    print(f"  Sample Acc    : {samp_acc:.3f}")
    print(f"\n  Per-dimension breakdown:")
    print(f"  {'Dimension':<22} {'RMSE':>6} {'MAE':>6} {'Acc':>6}")
    print(f"  {'-'*44}")
    for d in DIMS:
        m = per_dim[d]
        flag = "OK" if m["acc"] >= 0.90 else "LOW"
        print(f"  {d:<22} {m['rmse']:>6.3f} {m['mae']:>6.3f} {m['acc']:>6.3f}  {flag}")

    # Save results
    results = {
        "best_epoch": int(ckpt["epoch"]),
        "val_loss": float(ckpt["val_loss"]),
        "test_loss": float(te_loss),
        "test_rmse": float(rmse),
        "test_mae": float(mae),
        "test_dim_acc": float(dim_acc),
        "test_sample_acc": float(samp_acc),
        "per_dim": per_dim,
    }
    with open(MODEL_OUT / "eval_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n  Results saved -> {MODEL_OUT / 'eval_results.json'}")
    return model


# ── CELL 15: Inference helper ────────────────────────────────
def predict(model, tokenizer, text):
    model.eval()
    enc = tokenizer(
        text, truncation=True, max_length=MAX_LEN,
        padding="max_length", return_tensors="pt"
    )
    with torch.no_grad():
        out = model(
            enc["input_ids"].to(DEVICE),
            enc["attention_mask"].to(DEVICE)
        )
    return out[0].cpu().numpy()


def format_7d(vec, title="7D EMOTIONAL STATE"):
    levels = {
        (0.0, 0.25): "VERY LOW",
        (0.25, 0.45): "LOW",
        (0.45, 0.60): "MODERATE",
        (0.60, 0.75): "HIGH",
        (0.75, 1.01): "VERY HIGH",
    }
    def level(v):
        for (lo, hi), lbl in levels.items():
            if lo <= v < hi:
                return lbl
        return "HIGH"

    print(f"\n{'='*50}")
    print(title)
    print(f"{'='*50}")
    for i, d in enumerate(DIMS):
        pct = int(vec[i] * 100)
        lv  = level(vec[i])
        bar = "█" * (pct // 5) + "░" * (20 - pct // 5)
        print(f"  {d:<22} {pct:3d}%  {bar}  {lv}")

    dominant = DIMS[int(np.argmax(vec))]
    print(f"\n  Dominant dimension: {dominant}")


# ── CELL 16: 4-sentence sanity test ─────────────────────────
def sanity_test(model, tokenizer):
    print(f"\n{'='*55}")
    print("STEP 7 — 4-SENTENCE SANITY TEST")
    print(f"{'='*55}")

    tests = [
        {
            "text": "I am so stressed about my exams, I cannot sleep at night.",
            "expect": {"Stress": "HIGH", "Anxiety": "HIGH", "Positive Affect": "LOW"},
        },
        {
            "text": "Today was amazing, I aced my presentation and feel wonderful.",
            "expect": {"Stress": "LOW", "Anxiety": "LOW", "Positive Affect": "HIGH"},
        },
        {
            "text": "I feel completely empty and hopeless, nothing matters anymore.",
            "expect": {"Depressive Affect": "HIGH", "Positive Affect": "LOW"},
        },
        {
            "text": "I have no idea what is going on in any of my classes, I am confused.",
            "expect": {"Cognitive Clarity": "LOW"},
        },
    ]

    all_preds = []
    for i, t in enumerate(tests):
        vec = predict(model, tokenizer, t["text"])
        all_preds.append(vec)
        print(f"\nTEST {i+1}: {t['text']}")
        print(f"  Predictions: {' '.join(f'{v:.3f}' for v in vec)}")
        print(f"  Expected   : {t['expect']}")

    # Check predictions are NOT all identical
    all_preds = np.array(all_preds)
    variance  = all_preds.var(axis=0).mean()
    print(f"\n  Prediction variance across 4 sentences: {variance:.5f}")

    if variance < 1e-4:
        print("  FAIL: All predictions are identical — model collapsed!")
    else:
        print("  PASS: Predictions differ across inputs")

    # Check directional correctness
    stress_test  = all_preds[0][DIMS.index("Stress")]
    stress_happy = all_preds[1][DIMS.index("Stress")]
    pa_happy     = all_preds[1][DIMS.index("Positive Affect")]
    pa_hopeless  = all_preds[2][DIMS.index("Positive Affect")]
    dep_hopeless = all_preds[2][DIMS.index("Depressive Affect")]
    cog_confused = all_preds[3][DIMS.index("Cognitive Clarity")]
    cog_happy    = all_preds[1][DIMS.index("Cognitive Clarity")]

    checks = [
        ("Stress: exam > happy",    stress_test > stress_happy),
        ("PA: happy > hopeless",    pa_happy > pa_hopeless),
        ("Dep: hopeless > happy",   dep_hopeless < pa_happy),
        ("Cog: confused < happy",   cog_confused < cog_happy),
    ]
    print(f"\n  Directional checks:")
    for name, ok in checks:
        print(f"    {'PASS' if ok else 'FAIL'}: {name}")

    return all_preds


# ── CELL 17: 10-sentence generalization test ─────────────────
def generalization_test(model, tokenizer):
    print(f"\n{'='*55}")
    print("STEP 18 — GENERALIZATION TEST (10 unseen sentences)")
    print(f"{'='*55}")

    sentences = [
        "I have three exams tomorrow and I haven't slept in two days.",
        "I keep worrying that I will fail and disappoint everyone.",
        "I got an A on my final project and my professor praised my work.",
        "I feel so sad and alone, like nobody understands me.",
        "I don't understand the lecture material at all, everything is confusing.",
        "I have no energy or desire to study anymore, what's the point.",
        "None of my friends talk to me anymore, I feel completely isolated.",
        "I'm both excited about the new semester but nervous about the workload.",
        "Today was a normal day, nothing special happened.",
        "The deadline pressure is overwhelming, I can't think straight.",
    ]

    labels_expected = [
        "High Stress + High Anxiety",
        "High Anxiety",
        "High Positive Affect + High Motivation",
        "High Depressive Affect + Low Social Connectedness",
        "Low Cognitive Clarity",
        "Low Motivation + Low Positive Affect",
        "Low Social Connectedness",
        "Mixed: Positive + Anxiety",
        "Neutral / Balanced",
        "High Stress + Low Cognitive Clarity",
    ]

    for i, (sent, exp) in enumerate(zip(sentences, labels_expected)):
        vec = predict(model, tokenizer, sent)
        dominant = DIMS[int(np.argmax(vec))]
        vals = " ".join(f"{v:.3f}" for v in vec)
        print(f"\n[{i+1}] {sent}")
        print(f"     Pred     : {vals}")
        print(f"     Dominant : {dominant}")
        print(f"     Expected : {exp}")


# ── CELL 18: Save final model ────────────────────────────────
def save_model(model, tokenizer):
    print(f"\n{'='*55}")
    print("SAVING FINAL MODEL")
    print(f"{'='*55}")

    save_dir = MODEL_OUT / "model_files"
    save_dir.mkdir(parents=True, exist_ok=True)

    # Save RoBERTa backbone + tokenizer
    model.roberta.save_pretrained(str(save_dir))
    tokenizer.save_pretrained(str(save_dir))

    # Save head weights separately
    torch.save(model.head.state_dict(), save_dir / "head_weights.pt")

    # Save full model state
    torch.save(model.state_dict(), save_dir / "full_model.pt")

    # Save config
    config = {
        "base_model": BASE_MODEL,
        "max_len": MAX_LEN,
        "dims": DIMS,
        "dropout": DROPOUT,
        "hidden": 256,
    }
    with open(save_dir / "kural_config.json", "w") as f:
        json.dump(config, f, indent=2)

    print(f"  Model saved -> {save_dir}")
    print(f"  Files:")
    for p in sorted(save_dir.iterdir()):
        size = p.stat().st_size / 1e6
        print(f"    {p.name:<35} {size:.1f} MB")


# ── CELL 19: TEDA ────────────────────────────────────────────
class TEDA:
    """Temporal Emotion Drift Analysis."""
    def __init__(self):
        self.history = []  # list of 7D numpy arrays

    def add(self, vec):
        self.history.append(np.array(vec, dtype=np.float32))

    def analyze(self):
        if len(self.history) < 2:
            return None
        prev = self.history[-2]
        curr = self.history[-1]
        delta = curr - prev
        result = {}
        for i, d in enumerate(DIMS):
            if delta[i] > 0.05:
                trend = "↑ Increasing"
            elif delta[i] < -0.05:
                trend = "↓ Decreasing"
            else:
                trend = "→ Stable"
            result[d] = {"delta": float(delta[i]), "trend": trend}
        return result

    def slopes(self, window=7):
        if len(self.history) < 2:
            return {d: 0.0 for d in DIMS}
        recent = np.array(self.history[-window:])
        x = np.arange(len(recent), dtype=float)
        slopes = {}
        for i, d in enumerate(DIMS):
            y = recent[:, i]
            if len(y) >= 2:
                slopes[d] = float(np.polyfit(x, y, 1)[0])
            else:
                slopes[d] = 0.0
        return slopes

    def print_drift(self):
        drift = self.analyze()
        if drift is None:
            print("  TEDA: Insufficient temporal history")
            return
        print(f"\n  TEMPORAL EMOTION DRIFT ANALYSIS")
        print(f"  {'Dimension':<22} {'Delta':>7}  Trend")
        print(f"  {'-'*45}")
        for d in DIMS:
            print(f"  {d:<22} {drift[d]['delta']:>+7.3f}  {drift[d]['trend']}")


# ── CELL 20: ESI ─────────────────────────────────────────────
class ESI:
    """Emotional Stability Index."""
    def compute(self, history):
        if len(history) < 3:
            return None, "Insufficient temporal history"
        arr = np.array(history[-10:], dtype=np.float32)
        variability = arr.std(axis=0).mean()
        sudden = 0.0
        for i in range(1, len(arr)):
            sudden += np.abs(arr[i] - arr[i-1]).mean()
        sudden /= (len(arr) - 1)
        score = float(np.clip(1.0 - variability * 2 - sudden * 1.5, 0.0, 1.0))
        if score >= 0.75:
            label = "STABLE"
        elif score >= 0.50:
            label = "MODERATE"
        elif score >= 0.25:
            label = "UNSTABLE"
        else:
            label = "HIGHLY UNSTABLE"
        return round(score, 3), label

    def print_esi(self, history):
        score, label = self.compute(history)
        if score is None:
            print(f"  ESI: {label}")
        else:
            print(f"  ESI Score : {score:.3f}")
            print(f"  Stability : {label}")


# ── CELL 21: ABRE ────────────────────────────────────────────
class ABRE:
    """Academic Burnout Risk Estimation."""
    def compute(self, vec, slopes, esi_score=None):
        d = {dim: float(vec[i]) for i, dim in enumerate(DIMS)}
        negative = (d["Stress"]*0.35 + d["Anxiety"]*0.30
                    + d["Depressive Affect"]*0.35)
        protective = (
            (1 - d["Positive Affect"]) * 0.25
            + (1 - d["Motivation"]) * 0.25
            + (1 - d["Social Connectedness"]) * 0.20
            + (1 - d["Cognitive Clarity"]) * 0.15
        )
        drift_mag = (abs(slopes.get("Stress", 0))
                     + abs(slopes.get("Anxiety", 0)))
        drift_comp = min(1.0, drift_mag * 3.0) * 0.15
        instability = (1.0 - esi_score) * 0.05 if esi_score is not None else 0.0
        score = float(np.clip(
            negative*0.45 + protective*0.30 + drift_comp + instability + 0.05,
            0.0, 1.0
        ))
        if score < 0.30:
            level = "LOW"
        elif score < 0.50:
            level = "MILD"
        elif score < 0.70:
            level = "MODERATE"
        else:
            level = "HIGH"

        factors = []
        if d["Stress"] > 0.60:
            factors.append(f"High stress ({d['Stress']:.0%})")
        if d["Anxiety"] > 0.60:
            factors.append(f"High anxiety ({d['Anxiety']:.0%})")
        if d["Depressive Affect"] > 0.50:
            factors.append(f"Elevated depressive affect ({d['Depressive Affect']:.0%})")
        if d["Motivation"] < 0.40:
            factors.append(f"Low motivation ({d['Motivation']:.0%})")
        if d["Positive Affect"] < 0.35:
            factors.append(f"Low positive affect ({d['Positive Affect']:.0%})")
        if d["Cognitive Clarity"] < 0.40:
            factors.append(f"Reduced cognitive clarity ({d['Cognitive Clarity']:.0%})")
        if slopes.get("Stress", 0) > 0.02:
            factors.append("Stress trending upward")
        if slopes.get("Anxiety", 0) > 0.02:
            factors.append("Anxiety trending upward")

        return round(score, 3), level, factors

    def print_abre(self, vec, slopes, esi_score=None):
        score, level, factors = self.compute(vec, slopes, esi_score)
        print(f"\n  ACADEMIC BURNOUT RISK ESTIMATION")
        print(f"  Risk Score : {score:.3f}")
        print(f"  Risk Level : {level}")
        if factors:
            print(f"  Contributing Factors:")
            for i, f in enumerate(factors, 1):
                print(f"    {i}. {f}")
        print(f"\n  NOTE: This is a risk estimation, NOT a medical diagnosis.")


# ── CELL 22: XRE ─────────────────────────────────────────────
CATALOG = [
    {"id":"r1","title":"Guided Breathing Reset","category":"Stress Management",
     "desc":"5-min box breathing to lower acute stress before study sessions.",
     "impact":"Stress −12%","duration":"5 min","targets":["Stress","Anxiety"]},
    {"id":"r2","title":"Mindfulness Meditation","category":"Meditation",
     "desc":"Short body-scan meditation to calm anxiety and restore awareness.",
     "impact":"Anxiety −10%","duration":"10 min","targets":["Anxiety","Stress"]},
    {"id":"r3","title":"Pomodoro Focus Block","category":"Focus",
     "desc":"25/5 focused study cycles to rebuild cognitive clarity.",
     "impact":"Clarity +8%","duration":"25 min",
     "targets":["Cognitive Clarity","Motivation"]},
    {"id":"r4","title":"Weekly Goal Planning","category":"Goal Planning",
     "desc":"Break large assignments into achievable micro-goals.",
     "impact":"Motivation +15%","duration":"15 min",
     "targets":["Motivation","Stress"]},
    {"id":"r5","title":"Sleep Hygiene","category":"Sleep",
     "desc":"Consistent sleep window and screen-free wind-down routine.",
     "impact":"Affect +10%","duration":"Nightly",
     "targets":["Depressive Affect","Positive Affect"]},
    {"id":"r6","title":"Peer Check-in","category":"Social",
     "desc":"Schedule a meaningful conversation with a friend or mentor.",
     "impact":"Social +12%","duration":"30 min",
     "targets":["Social Connectedness","Depressive Affect"]},
    {"id":"r7","title":"Motivation Journal","category":"Motivation",
     "desc":"Write three wins from this week and one intention for tomorrow.",
     "impact":"Motivation +9%","duration":"8 min",
     "targets":["Motivation","Positive Affect"]},
]

def get_recommendations(vec, burnout_level, top_k=3):
    d = {dim: float(vec[i]) for i, dim in enumerate(DIMS)}
    scored = []
    for item in CATALOG:
        relevance = sum(d.get(t, 0.5) for t in item["targets"]) / len(item["targets"])
        boost = 0.1 if burnout_level in ("MODERATE","HIGH") else 0.0
        scored.append((relevance + boost, item))
    scored.sort(key=lambda x: -x[0])
    return [item for _, item in scored[:top_k]]

def print_recommendations(vec, burnout_level, slopes):
    recs = get_recommendations(vec, burnout_level)
    d = {dim: float(vec[i]) for i, dim in enumerate(DIMS)}
    print(f"\n  EXPLAINABLE RECOMMENDATIONS")
    for i, r in enumerate(recs, 1):
        print(f"\n  [{i}] {r['title']}  ({r['category']}, {r['duration']})")
        print(f"      WHAT  : {r['desc']}")
        print(f"      WHY   : Targets {', '.join(r['targets'])}")
        sigs = [f"{t}: {d[t]:.0%}" for t in r["targets"] if t in d]
        print(f"      SIGNAL: {', '.join(sigs)}")
        print(f"      IMPACT: {r['impact']}")


# ── CELL 23: Safety layer ────────────────────────────────────
CRISIS_KEYWORDS = [
    "kill myself","end my life","want to die","suicide","self-harm",
    "hurt myself","no reason to live","can't go on","give up on life",
    "not worth living",
]

def safety_check(text):
    t = text.lower()
    for kw in CRISIS_KEYWORDS:
        if kw in t:
            return True, kw
    return False, None

def safety_response():
    return (
        "\n  SAFETY NOTICE\n"
        "  I noticed something in what you shared that concerns me.\n"
        "  Please reach out to a counselor or crisis line right away:\n"
        "  • iCall (India): 9152987821\n"
        "  • Vandrevala Foundation: 1860-2662-345\n"
        "  • International: https://www.befrienders.org\n"
        "  You are not alone. Please talk to someone you trust."
    )


# ── CELL 24: Context-aware chatbot response ──────────────────
OPENINGS = {
    "stress":   "That sounds genuinely exhausting — carrying that much pressure isn't sustainable.",
    "anxiety":  "That kind of worry can feel relentless, especially when deadlines are looming.",
    "sadness":  "I'm really glad you shared that — it takes courage to name how you're feeling.",
    "positive": "That's genuinely great to hear — moments like this matter more than people realise.",
    "neutral":  "Thanks for checking in. How are things really going?",
    "confused": "When your mind feels foggy, it's often a signal — not a flaw.",
}

BURNOUT_CTX = {
    "LOW":      "Your overall burnout risk is low. Keep protecting what's working.",
    "MILD":     "Your burnout score is in the mild range. Small changes now can prevent escalation.",
    "MODERATE": "Your burnout risk is moderate. A genuine reduction in demands would help.",
    "HIGH":     "Your burnout score is high. Please consider talking to a counselor or advisor.",
}

def chatbot_response(text, vec, burnout_level, teda_result=None):
    is_crisis, kw = safety_check(text)
    if is_crisis:
        return safety_response()

    d = {dim: float(vec[i]) for i, dim in enumerate(DIMS)}
    dominant_dim = DIMS[int(np.argmax(vec))]

    if d["Stress"] > 0.65 or d["Anxiety"] > 0.65:
        key = "stress" if d["Stress"] > d["Anxiety"] else "anxiety"
    elif d["Depressive Affect"] > 0.55:
        key = "sadness"
    elif d["Positive Affect"] > 0.65:
        key = "positive"
    elif d["Cognitive Clarity"] < 0.35:
        key = "confused"
    else:
        key = "neutral"

    opening = OPENINGS[key]
    burnout_ctx = BURNOUT_CTX[burnout_level]

    insight = ""
    if d["Stress"] > 0.65:
        insight = f"Your stress is at {d['Stress']:.0%} — that's elevated."
    elif d["Anxiety"] > 0.65:
        insight = f"Your anxiety is at {d['Anxiety']:.0%}."
    elif d["Motivation"] < 0.35:
        insight = f"Your motivation has dropped to {d['Motivation']:.0%} — that's a signal, not laziness."
    elif d["Positive Affect"] > 0.65:
        insight = f"Your positive affect is at {d['Positive Affect']:.0%} — that's a real buffer."

    drift_note = ""
    if teda_result:
        rising = [d for d, v in teda_result.items() if "Increasing" in v["trend"]
                  and d in ("Stress","Anxiety","Depressive Affect")]
        if rising:
            drift_note = f"I also notice {', '.join(rising)} trending upward over recent interactions."

    parts = [p for p in [opening, insight, drift_note, burnout_ctx] if p]
    return " ".join(parts)


# ── CELL 25: Full pipeline demo ──────────────────────────────
def run_full_pipeline(model, tokenizer, text, teda_obj, esi_obj, abre_obj):
    print(f"\n{'='*55}")
    print("FULL PIPELINE")
    print(f"{'='*55}")
    print(f"Input: {text}")

    # Safety
    is_crisis, kw = safety_check(text)
    if is_crisis:
        print(safety_response())
        return

    # 7D prediction
    vec = predict(model, tokenizer, text)
    teda_obj.add(vec)

    # Format output
    format_7d(vec)

    # TEDA
    teda_obj.print_drift()

    # ESI
    esi_obj.print_esi(teda_obj.history)
    esi_score, _ = esi_obj.compute(teda_obj.history)

    # ABRE
    slopes = teda_obj.slopes()
    abre_obj.print_abre(vec, slopes, esi_score)
    score, level, _ = abre_obj.compute(vec, slopes, esi_score)

    # XRE
    print_recommendations(vec, level, slopes)

    # Chatbot
    teda_result = teda_obj.analyze()
    response = chatbot_response(text, vec, level, teda_result)
    print(f"\n  CHATBOT RESPONSE")
    print(f"  {response}")


# ── CELL 26: Entry point ─────────────────────────────────────
if __name__ == "__main__":
    # Train
    model, tokenizer, te_dl, te_t, te_l, best_epoch = main()

    # Load best and evaluate
    model = evaluate_best(model, tokenizer, te_dl, te_t, te_l)

    # Sanity test
    sanity_test(model, tokenizer)

    # Generalization test
    generalization_test(model, tokenizer)

    # Save model
    save_model(model, tokenizer)

    # Full pipeline demo
    teda = TEDA()
    esi  = ESI()
    abre = ABRE()

    demo_texts = [
        "I am so stressed about my exams, I cannot sleep at night.",
        "The pressure keeps building and I feel like I am falling behind.",
        "Today was amazing, I aced my presentation and feel wonderful.",
    ]
    for t in demo_texts:
        run_full_pipeline(model, tokenizer, t, teda, esi, abre)

    print("\n\nDONE. Model saved to:", MODEL_OUT)
