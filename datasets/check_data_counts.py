"""
Check actual available real data counts from all external sources.
Run this FIRST to decide what TARGET_COUNT is realistic.

  python datasets/check_data_counts.py
"""

from pathlib import Path
from datasets import load_dataset

ROOT = Path(__file__).resolve().parent.parent

BASE = {
    "joy":      21057,
    "neutral":  18088,
    "anger":    13492,
    "optimism": 12865,
    "confusion": 2867,
    "sadness":   2357,
    "anxiety":    991,
}

counts = dict(BASE)
print("[KURAL] Checking available real data...\n")


def safe_load(name, cfg=None):
    try:
        ds = load_dataset(name, cfg) if cfg else load_dataset(name)
        print(f"  [ok] {name}")
        return ds
    except Exception as e:
        print(f"  [skip] {name}: {e}")
        return None


# dair-ai/emotion
print("Loading dair-ai/emotion...")
ds = safe_load("dair-ai/emotion", "split")
if ds:
    MAP = {0: "sadness", 1: "joy", 2: "joy", 3: "anger", 4: "anxiety", 5: "confusion"}
    for sp in ds:
        for r in ds[sp]:
            lbl = MAP.get(r["label"])
            if lbl:
                counts[lbl] += 1
                print(f"  {lbl:<12} +1", end="\r")
    print()

# tweet_eval
print("Loading cardiffnlp/tweet_eval emotion...")
ds = safe_load("cardiffnlp/tweet_eval", "emotion")
if ds:
    MAP = {0: "anger", 1: "joy", 2: "optimism", 3: "sadness"}
    for sp in ds:
        for r in ds[sp]:
            lbl = MAP.get(r["label"])
            if lbl:
                counts[lbl] += 1

# empathetic_dialogues parquet mirror
print("Loading bdotloh/empathetic-dialogues...")
ANXIETY_E   = {"afraid","anxious","terrified","nervous","apprehensive","embarrassed"}
SADNESS_E   = {"sad","grieving","lonely","devastated","disappointed","guilty","ashamed"}
CONFUSION_E = {"confused","surprised","curious"}
OPTIMISM_E  = {"hopeful","anticipating","excited","proud","prepared","trusting"}
ds = safe_load("bdotloh/empathetic-dialogues")
if ds:
    for sp in ds:
        for r in ds[sp]:
            ctx = r.get("context") or r.get("emotion", "")
            if ctx in ANXIETY_E:   counts["anxiety"]   += 1
            if ctx in SADNESS_E:   counts["sadness"]   += 1
            if ctx in CONFUSION_E: counts["confusion"] += 1
            if ctx in OPTIMISM_E:  counts["optimism"]  += 1

# isear
print("Loading google-research-datasets/isear...")
ds = safe_load("google-research-datasets/isear")
if ds:
    MAP = {"joy":"joy","fear":"anxiety","anger":"anger","sadness":"sadness",
           "disgust":"anger","shame":"anxiety","guilt":"sadness"}
    for sp in ds:
        for r in ds[sp]:
            lbl = MAP.get(str(r.get("label","")).lower())
            if lbl:
                counts[lbl] += 1

# wassa2017
print("Loading caisa-aut/wassa2017...")
ds = safe_load("caisa-aut/wassa2017")
if ds:
    MAP = {"anger":"anger","fear":"anxiety","joy":"joy","sadness":"sadness"}
    for sp in ds:
        for r in ds[sp]:
            lbl = MAP.get(str(r.get("emotion","")).lower())
            if lbl:
                counts[lbl] += 1

# daily_dialog
print("Loading roskoN/daily_dialog...")
ds = safe_load("roskoN/daily_dialog")
if ds:
    for sp in ds:
        for r in ds[sp]:
            for act in r["act"]:
                if act == 1:
                    counts["neutral"] += 1

LABELS = ["joy","neutral","anger","optimism","confusion","sadness","anxiety"]
print("\n" + "="*50)
print(f"  {'Class':<12} {'Total Real':>12}  {'Safe Target':>12}")
print("="*50)
for cls in LABELS:
    n = counts[cls]
    print(f"  {cls:<12} {n:>12,}  {n*2:>12,}")

smallest = min(counts[c] for c in LABELS)
print("="*50)
print(f"\n  Smallest class : {smallest:,}")
print(f"  Safe TARGET    : {smallest*2:,}  (2x smallest)")
print(f"  Current TARGET : 6,000  ({'OK' if 6000 <= smallest*2 else 'TOO HIGH'})")
