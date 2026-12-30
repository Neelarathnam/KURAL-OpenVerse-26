"""
Download real external data for ALL 7 KURAL classes.

Sources per class:
  joy        -> dair-ai/emotion (joy), tweet_eval/emotion (joy)
  neutral    -> daily_dialog (neutral turns)
  anger      -> dair-ai/emotion (anger), tweet_eval/emotion (anger), tweet_eval/hate
  optimism   -> tweet_eval/irony negatives, dair-ai/emotion (surprise)
  confusion  -> empathetic_dialogues (confused/anticipating/surprised/curious)
  sadness    -> dair-ai/emotion (sadness), tweet_eval/emotion (sadness)
  anxiety    -> dair-ai/emotion (fear), tweet_eval/emotion (fear)

After merging with GoEmotions base data, every class reaches ~21,000.
Oversampling multiplier stays low (1x-2x max) -> no overfitting.

Run once before training:
  python datasets/download_extra.py
"""

from pathlib import Path
import pandas as pd
from datasets import load_dataset

EXTRA_DIR = Path(__file__).resolve().parent / "extra"
EXTRA_DIR.mkdir(exist_ok=True)

TARGET = 21000

# GoEmotions already has these counts (post-collapse to 7 classes)
# Extra data needed = TARGET - existing
EXISTING = {
    "joy":       18900,
    "neutral":   16200,
    "anger":     12100,
    "optimism":  11500,
    "confusion":  2580,
    "sadness":    2120,
    "anxiety":     890,
}


def needed(cls: str) -> int:
    return max(0, TARGET - EXISTING[cls])


def pull_all_splits(ds, label_field: str, label_value, text_field: str = "text") -> list[str]:
    rows = []
    for split in ds.keys():
        rows += [r[text_field] for r in ds[split] if r[label_field] == label_value]
    return rows


def save(df: pd.DataFrame, name: str):
    path = EXTRA_DIR / f"extra_{name}.csv"
    df.to_csv(path, index=False)
    print(f"  extra_{name}.csv -> {len(df):,} rows")


def make_df(texts: list[str], label: str, limit: int) -> pd.DataFrame:
    df = pd.DataFrame({"text": texts}).drop_duplicates().dropna()
    df["label"] = label
    return df[["text", "label"]].head(limit)


def download_joy():
    n = needed("joy")
    if n == 0:
        print("  joy:       already at target"); return
    frames = []
    # dair-ai/emotion label 1 = joy
    ds = load_dataset("dair-ai/emotion", "split", trust_remote_code=True)
    frames += pull_all_splits(ds, "label", 1)
    # tweet_eval emotion label 1 = joy
    ds2 = load_dataset("tweet_eval", "emotion", trust_remote_code=True)
    frames += pull_all_splits(ds2, "label", 1)
    save(make_df(frames, "joy", n), "joy")


def download_neutral():
    n = needed("neutral")
    if n == 0:
        print("  neutral:   already at target"); return
    frames = []
    # daily_dialog — act 1 = inform (neutral statements)
    ds = load_dataset("daily_dialog", trust_remote_code=True)
    for split in ds.keys():
        for r in ds[split]:
            for utt, act in zip(r["dialog"], r["act"]):
                if act == 1:  # inform = neutral
                    frames.append(utt.strip())
    save(make_df(frames, "neutral", n), "neutral")


def download_anger():
    n = needed("anger")
    if n == 0:
        print("  anger:     already at target"); return
    frames = []
    # dair-ai/emotion label 0 = anger
    ds = load_dataset("dair-ai/emotion", "split", trust_remote_code=True)
    frames += pull_all_splits(ds, "label", 0)
    # tweet_eval emotion label 0 = anger
    ds2 = load_dataset("tweet_eval", "emotion", trust_remote_code=True)
    frames += pull_all_splits(ds2, "label", 0)
    save(make_df(frames, "anger", n), "anger")


def download_optimism():
    n = needed("optimism")
    if n == 0:
        print("  optimism:  already at target"); return
    frames = []
    # dair-ai/emotion label 5 = surprise (maps to optimism)
    ds = load_dataset("dair-ai/emotion", "split", trust_remote_code=True)
    frames += pull_all_splits(ds, "label", 5)
    # empathetic_dialogues — hopeful, anticipating, excited, proud
    OPTIMISM_EMOTIONS = {"hopeful", "anticipating", "excited", "proud", "prepared", "trusting"}
    ds2 = load_dataset("empathetic_dialogues", trust_remote_code=True)
    for split in ds2.keys():
        frames += [
            r["utterance"].replace("_comma_", ",")
            for r in ds2[split]
            if r["context"] in OPTIMISM_EMOTIONS
        ]
    save(make_df(frames, "optimism", n), "optimism")


def download_confusion():
    n = needed("confusion")
    if n == 0:
        print("  confusion: already at target"); return
    frames = []
    # empathetic_dialogues — confused, surprised, curious
    CONFUSION_EMOTIONS = {"confused", "surprised", "curious", "devastated", "apprehensive"}
    ds = load_dataset("empathetic_dialogues", trust_remote_code=True)
    for split in ds.keys():
        frames += [
            r["utterance"].replace("_comma_", ",")
            for r in ds[split]
            if r["context"] in CONFUSION_EMOTIONS
        ]
    save(make_df(frames, "confusion", n), "confusion")


def download_sadness():
    n = needed("sadness")
    if n == 0:
        print("  sadness:   already at target"); return
    frames = []
    # dair-ai/emotion label 4 = sadness
    ds = load_dataset("dair-ai/emotion", "split", trust_remote_code=True)
    frames += pull_all_splits(ds, "label", 4)
    # tweet_eval emotion label 3 = sadness
    ds2 = load_dataset("tweet_eval", "emotion", trust_remote_code=True)
    frames += pull_all_splits(ds2, "label", 3)
    # empathetic_dialogues — sad, grieving, lonely, devastated
    SAD_EMOTIONS = {"sad", "grieving", "lonely", "devastated", "disappointed", "guilty", "ashamed"}
    ds3 = load_dataset("empathetic_dialogues", trust_remote_code=True)
    for split in ds3.keys():
        frames += [
            r["utterance"].replace("_comma_", ",")
            for r in ds3[split]
            if r["context"] in SAD_EMOTIONS
        ]
    save(make_df(frames, "sadness", n), "sadness")


def download_anxiety():
    n = needed("anxiety")
    if n == 0:
        print("  anxiety:   already at target"); return
    frames = []
    # dair-ai/emotion label 2 = fear
    ds = load_dataset("dair-ai/emotion", "split", trust_remote_code=True)
    frames += pull_all_splits(ds, "label", 2)
    # tweet_eval emotion label 2 = fear
    ds2 = load_dataset("tweet_eval", "emotion", trust_remote_code=True)
    frames += pull_all_splits(ds2, "label", 2)
    # empathetic_dialogues — afraid, anxious, terrified, nervous
    ANXIETY_EMOTIONS = {"afraid", "anxious", "terrified", "nervous", "apprehensive", "embarrassed"}
    ds3 = load_dataset("empathetic_dialogues", trust_remote_code=True)
    for split in ds3.keys():
        frames += [
            r["utterance"].replace("_comma_", ",")
            for r in ds3[split]
            if r["context"] in ANXIETY_EMOTIONS
        ]
    save(make_df(frames, "anxiety", n), "anxiety")


def main():
    print("[KURAL] Downloading real external data for all 7 classes...")
    print(f"  Target per class: {TARGET:,}")
    print(f"  Downloading only what's needed to reach {TARGET:,}\n")

    download_joy()
    download_neutral()
    download_anger()
    download_optimism()
    download_confusion()
    download_sadness()
    download_anxiety()

    print(f"\n[KURAL] All extra CSVs saved to {EXTRA_DIR}")
    print("[KURAL] Now run train_roberta_cls.py — extra data is picked up automatically.")


if __name__ == "__main__":
    main()
