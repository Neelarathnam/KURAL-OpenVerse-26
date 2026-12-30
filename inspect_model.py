import torch
import json
from pathlib import Path

model_path = Path(r'e:\CapeStone\model\kural_roberta_7d\kural_roberta_7d')

# --- training_args.bin ---
print("=" * 60)
print("TRAINING ARGUMENTS")
print("=" * 60)
try:
    tb = torch.load(model_path / 'training_args.bin', map_location='cpu', weights_only=False)
    for k, v in vars(tb).items():
        print(f"  {k}: {v}")
except Exception as e:
    print(f"  Could not read training_args.bin: {e}")

# --- model size ---
print()
print("=" * 60)
print("MODEL FILES")
print("=" * 60)
import os
for f in sorted(os.listdir(model_path)):
    size = os.path.getsize(model_path / f)
    print(f"  {f:<35} {size/1e6:>8.1f} MB")

# --- safetensors metadata ---
print()
print("=" * 60)
print("SAFETENSORS WEIGHT SHAPES (first 20)")
print("=" * 60)
try:
    from safetensors import safe_open
    with safe_open(model_path / 'model.safetensors', framework='pt', device='cpu') as f:
        keys = list(f.keys())
        print(f"  Total tensors: {len(keys)}")
        for k in keys[:20]:
            t = f.get_tensor(k)
            print(f"  {k:<60} {list(t.shape)}")
except Exception as e:
    print(f"  safetensors read error: {e}")
