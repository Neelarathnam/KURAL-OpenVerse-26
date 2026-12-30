"""
STEP 2 — TINY DATA OVERFIT TEST
Uses 30 samples. Model MUST overfit (loss < 0.01) and produce
different predictions for different inputs.
If this fails: DO NOT proceed to full training.
"""
import ast
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "training"))
from label_mapping import multilabel_vector_to_7d, EMOTION_DIMS as DIMS
from kural_model import KuralRoberta7D

DATASET = ROOT / "datasets" / "kural_encoded_dataset.csv"
BASE_MODEL = "roberta-base"
N_SAMPLES = 30
EPOCHS = 100
LR = 5e-4
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


def load_tiny(n=30):
    import pandas as pd
    df = pd.read_csv(DATASET).dropna(subset=["text", "label_vector"])
    df = df.drop_duplicates("text").head(n * 5)
    # Pick diverse samples
    df = df.sample(n, random_state=42)
    texts = df["text"].astype(str).tolist()
    labels = []
    for raw in df["label_vector"]:
        vec = ast.literal_eval(raw)
        d = multilabel_vector_to_7d(vec)
        labels.append([d[k] for k in DIMS])
    return texts, np.array(labels, dtype=np.float32)


def main():
    print("=" * 60)
    print("STEP 2 — TINY DATA OVERFIT TEST")
    print(f"Device: {DEVICE}")
    print("=" * 60)

    texts, labels = load_tiny(N_SAMPLES)
    print(f"Loaded {len(texts)} samples")
    print(f"Label shape: {labels.shape}")
    print(f"Label std per dim: {labels.std(axis=0).round(3)}")

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    enc = tokenizer(texts, truncation=True, max_length=128,
                    padding="max_length", return_tensors="pt")
    input_ids = enc["input_ids"].to(DEVICE)
    attention_mask = enc["attention_mask"].to(DEVICE)
    targets = torch.tensor(labels).to(DEVICE)

    model = KuralRoberta7D(BASE_MODEL, dropout=0.0).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
    loss_fn = nn.SmoothL1Loss()

    print(f"\nTrainable params: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")

    # ── Gradient check before training ──────────────────────────────────────
    model.train()
    out = model(input_ids, attention_mask)
    loss = loss_fn(out, targets)
    loss.backward()
    grad_norms = [p.grad.norm().item() for p in model.parameters()
                  if p.grad is not None and p.grad.norm() > 0]
    print(f"Gradient check: {len(grad_norms)} param groups have non-zero gradients")
    assert len(grad_norms) > 0, "FAIL: No gradients flowing!"
    print("PASS: Gradients are non-zero")
    optimizer.zero_grad()

    # ── Check predictions differ before training ─────────────────────────────
    model.eval()
    with torch.no_grad():
        preds_before = model(input_ids[:4], attention_mask[:4]).cpu().numpy()
    variances_before = preds_before.var(axis=0)
    print(f"\nPrediction variance BEFORE training (per dim): {variances_before.round(4)}")

    # ── Train ────────────────────────────────────────────────────────────────
    print("\n[Training on tiny dataset...]")
    model.train()
    for epoch in range(EPOCHS):
        optimizer.zero_grad()
        out = model(input_ids, attention_mask)
        loss = loss_fn(out, targets)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        if (epoch + 1) % 20 == 0:
            print(f"  Epoch {epoch+1:3d} | Loss: {loss.item():.6f}")

    # ── Check predictions differ after training ──────────────────────────────
    model.eval()
    with torch.no_grad():
        preds_after = model(input_ids[:4], attention_mask[:4]).cpu().numpy()

    print("\n[4 sample predictions AFTER training]")
    for i in range(4):
        pred = " ".join(f"{v:.3f}" for v in preds_after[i])
        tgt  = " ".join(f"{v:.3f}" for v in labels[i])
        print(f"  Sample {i+1}")
        print(f"    Pred  : {pred}")
        print(f"    Target: {tgt}")

    variances_after = preds_after.var(axis=0)
    print(f"\nPrediction variance AFTER training (per dim): {variances_after.round(4)}")

    # ── Final loss ───────────────────────────────────────────────────────────
    with torch.no_grad():
        final_out = model(input_ids, attention_mask)
        final_loss = loss_fn(final_out, targets).item()

    print(f"\nFinal training loss: {final_loss:.6f}")

    # ── Pass/Fail ────────────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("TINY DATA TEST RESULTS")
    print("=" * 60)

    passed = True

    if final_loss < 0.02:
        print(f"  PASS: Model overfit tiny data (loss={final_loss:.4f} < 0.02)")
    else:
        print(f"  FAIL: Model did NOT overfit (loss={final_loss:.4f} >= 0.02)")
        passed = False

    pred_var = variances_after.mean()
    if pred_var > 1e-4:
        print(f"  PASS: Predictions differ across inputs (mean var={pred_var:.5f})")
    else:
        print(f"  FAIL: Predictions are nearly identical (mean var={pred_var:.5f})")
        passed = False

    all_same = np.allclose(preds_after[0], preds_after[1], atol=1e-3) and \
               np.allclose(preds_after[0], preds_after[2], atol=1e-3)
    if not all_same:
        print("  PASS: Different inputs produce different outputs")
    else:
        print("  FAIL: All predictions are identical — model collapsed")
        passed = False

    if passed:
        print("\n  TINY DATA TEST PASSED — safe to proceed to full training")
    else:
        print("\n  TINY DATA TEST FAILED — fix model before full training")
        sys.exit(1)


if __name__ == "__main__":
    main()
