import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix

# -----------------------------
# 1. 7D Emotional State Chart
# -----------------------------
dims = [
    "Stress",
    "Anxiety",
    "Depressive Affect",
    "Positive Affect",
    "Cognitive Clarity",
    "Social Connectedness",
    "Motivation",
]
values = [0.82, 0.74, 0.76, 0.22, 0.34, 0.41, 0.28]

plt.figure(figsize=(10, 5))
bars = plt.bar(
    dims,
    values,
    color=["#d73027", "#fc8d59", "#fdbb84", "#91bfdb", "#80cdc1", "#a6dba0", "#1b7837"],
)
plt.ylabel("Value (0 to 1)")
plt.title("7D Emotional State Output")
plt.ylim(0, 1.0)
plt.xticks(rotation=30)
plt.grid(axis="y", linestyle="--", alpha=0.4)
for bar, val in zip(bars, values):
    plt.text(bar.get_x() + bar.get_width() / 2, val + 0.03, f"{val:.2f}", ha="center", va="bottom")
plt.tight_layout()
plt.savefig("7d_emotional_state.png", dpi=300)
plt.close()

# -----------------------------
# 2. Burnout Distribution
# -----------------------------
labels = ["Low", "Medium", "High"]
counts = [45, 30, 25]

plt.figure(figsize=(7, 5))
plt.pie(
    counts,
    labels=labels,
    autopct="%1.1f%%",
    startangle=90,
    colors=["#2ca02c", "#ffb000", "#d62728"],
)
plt.title("Burnout Risk Distribution")
plt.axis("equal")
plt.tight_layout()
plt.savefig("burnout_distribution.png", dpi=300)
plt.close()

# -----------------------------
# 3. Confusion Matrix
# -----------------------------
true = ["Low", "Low", "Medium", "High", "Medium", "High", "Low", "Medium"]
pred = ["Low", "Medium", "Medium", "High", "Low", "High", "Low", "High"]
classes = ["Low", "Medium", "High"]
cm = confusion_matrix(true, pred, labels=classes)

plt.figure(figsize=(7, 6))
plt.imshow(cm, cmap="Blues")
plt.title("Burnout Confusion Matrix")
plt.colorbar()

for i in range(cm.shape[0]):
    for j in range(cm.shape[1]):
        plt.text(j, i, cm[i, j], ha="center", va="center", color="black")

plt.xticks(np.arange(len(classes)), classes)
plt.yticks(np.arange(len(classes)), classes)
plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=300)
plt.close()

# -----------------------------
# 4. Training Loss Curve
# -----------------------------
epochs = [1, 2, 3, 4, 5, 6, 7, 8]
train_loss = [0.95, 0.72, 0.58, 0.46, 0.38, 0.34, 0.30, 0.28]
val_loss = [0.98, 0.80, 0.64, 0.52, 0.45, 0.41, 0.40, 0.39]

plt.figure(figsize=(9, 5))
plt.plot(epochs, train_loss, marker="o", label="Training Loss")
plt.plot(epochs, val_loss, marker="s", label="Validation Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.title("Training and Validation Loss")
plt.legend()
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("training_loss.png", dpi=300)
plt.close()

print("Generated images:")
print("- 7d_emotional_state.png")
print("- burnout_distribution.png")
print("- confusion_matrix.png")
print("- training_loss.png")
