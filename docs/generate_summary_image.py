"""
KURAL — Project Summary Image Generator
Run: python docs/generate_summary_image.py
Output: docs/figures/kural_project_summary.png
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(OUT, exist_ok=True)

C = {
    "blue":   "#2563EB", "indigo": "#4F46E5", "violet": "#7C3AED",
    "teal":   "#0D9488", "green":  "#16A34A", "amber":  "#D97706",
    "red":    "#DC2626", "slate":  "#475569", "light":  "#F8FAFC",
    "white":  "#FFFFFF", "border": "#CBD5E1", "text":   "#1E293B",
    "muted":  "#64748B", "bg":     "#0F172A",
}


def box(ax, x, y, w, h, title, subtitle="", fc="#2563EB", tc="white", fs=9, fs2=7.5):
    p = FancyBboxPatch((x - w/2, y - h/2), w, h,
                       boxstyle="round,pad=0.01,rounding_size=0.03",
                       fc=fc, ec="white", lw=0.8, alpha=0.92, zorder=3)
    ax.add_patch(p)
    dy = 0.013 if subtitle else 0
    ax.text(x, y + dy, title, ha="center", va="center",
            fontsize=fs, fontweight="bold", color=tc, zorder=4)
    if subtitle:
        ax.text(x, y - dy*2.2, subtitle, ha="center", va="center",
                fontsize=fs2, color=tc, alpha=0.85, zorder=4)


def arrow(ax, x0, y0, x1, y1, col="#475569"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=col, lw=1.2, mutation_scale=11))


def section_header(ax, x, y, w, label, col):
    p = FancyBboxPatch((x, y), w, 0.38,
                       boxstyle="round,pad=0.01,rounding_size=0.02",
                       fc=col, ec=col, lw=0, zorder=2)
    ax.add_patch(p)
    ax.text(x + w/2, y + 0.19, label, ha="center", va="center",
            fontsize=11, fontweight="bold", color="white", zorder=3)


# ── Main canvas ───────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(20, 26))
fig.patch.set_facecolor(C["light"])

# Title
fig.text(0.5, 0.977, "KURAL — Academic Burnout Detection System",
         ha="center", va="center", fontsize=22, fontweight="bold", color=C["text"])
fig.text(0.5, 0.970, "Dataset · Preprocessing · Methodology · Results",
         ha="center", va="center", fontsize=13, color=C["muted"])

# ── SECTION 1: DATASET SOURCES ────────────────────────────────────────────────
ax1 = fig.add_axes([0.03, 0.835, 0.94, 0.125])
ax1.set_xlim(0, 20); ax1.set_ylim(0, 2.6)
ax1.axis("off")
ax1.set_facecolor(C["light"])
section_header(ax1, 0, 2.22, 20, "① DATASET SOURCES", C["indigo"])

sources = [
    ("GoEmotions\n(Google)", "28-class, ~58K", C["indigo"]),
    ("dair-ai/\nemotion", "joy/anger/\nsadness/fear", C["blue"]),
    ("tweet_eval\n/emotion", "joy/anger/\noptimism/sadness", C["blue"]),
    ("empathetic\ndialogues", "anxiety/sadness/\nconfusion/optimism", C["teal"]),
    ("daily_dialog", "neutral\nutterances", C["teal"]),
    ("SemEval\n2018 T1", "multi-label\nemotion tweets", C["violet"]),
    ("ISEAR", "fear/guilt/\nshame→anxiety", C["violet"]),
    ("XED /\nWASSA", "fear→anxiety\naugmentation", C["slate"]),
]
xs = np.linspace(1.2, 18.8, len(sources))
for x, (name, desc, col) in zip(xs, sources):
    box(ax1, x, 1.15, 2.1, 1.6, name, desc, fc=col, fs=8.5, fs2=7.5)

# Total badge
p = FancyBboxPatch((8.5, 0.0), 3.0, 0.55,
                   boxstyle="round,pad=0.01,rounding_size=0.03",
                   fc=C["green"], ec=C["green"], zorder=3)
ax1.add_patch(p)
ax1.text(10.0, 0.275, "Total: 9 sources  |  7 KURAL classes  |  ~135K+ samples",
         ha="center", va="center", fontsize=9.5, fontweight="bold", color="white", zorder=4)

# ── SECTION 2: LABEL MAPPING ──────────────────────────────────────────────────
ax2 = fig.add_axes([0.03, 0.700, 0.94, 0.125])
ax2.set_xlim(0, 20); ax2.set_ylim(0, 2.6)
ax2.axis("off")
ax2.set_facecolor(C["light"])
section_header(ax2, 0, 2.22, 20, "② LABEL MAPPING  (GoEmotions 28-class → KURAL 7-class)", C["violet"])

mapping = [
    ("joy", "admiration, amusement, excitement,\ngratitude, love, pride, joy, relief, caring", C["amber"]),
    ("optimism", "optimism, approval, desire,\ncuriosity, surprise", C["green"]),
    ("anger", "anger, annoyance,\ndisgust, disapproval", C["red"]),
    ("anxiety", "fear, nervousness,\nembarrassment", C["violet"]),
    ("confusion", "confusion,\nrealization", C["blue"]),
    ("sadness", "sadness, grief,\nremorse, disappointment", C["indigo"]),
    ("neutral", "neutral", C["slate"]),
]
xs = np.linspace(1.4, 18.6, 7)
for x, (kural, ge, col) in zip(xs, mapping):
    box(ax2, x, 1.2, 2.55, 1.7, kural.upper(), ge, fc=col, fs=9, fs2=7)

# ── SECTION 3: PREPROCESSING PIPELINE ────────────────────────────────────────
ax3 = fig.add_axes([0.03, 0.565, 0.94, 0.125])
ax3.set_xlim(0, 20); ax3.set_ylim(0, 2.6)
ax3.axis("off")
ax3.set_facecolor(C["light"])
section_header(ax3, 0, 2.22, 20, "③ PREPROCESSING PIPELINE", C["teal"])

steps = [
    ("Raw Text\nInput", "", C["slate"]),
    ("Text\nCleaning", "strip URLs\nanonymize [NAME]", C["teal"]),
    ("Tokenization", "RoBERTa tokenizer\nmax_len=256", C["blue"]),
    ("Label\nEncoding", "28→7 class\nmapping", C["violet"]),
    ("Stratified\nSplit", "80/10/10\ntrain/val/test", C["indigo"]),
    ("Class\nBalancing", "10,400/class\n72,800 total", C["amber"]),
    ("Class\nWeights", "weighted\ncross-entropy", C["green"]),
]
xs = np.linspace(1.3, 18.7, len(steps))
for i, (x, (name, desc, col)) in enumerate(zip(xs, steps)):
    box(ax3, x, 1.2, 2.4, 1.7, name, desc, fc=col, fs=9, fs2=7.5)
    if i < len(steps) - 1:
        arrow(ax3, x + 1.2, 1.2, xs[i+1] - 1.2, 1.2, col=C["slate"])

# ── SECTION 4: MODEL ARCHITECTURE ────────────────────────────────────────────
ax4 = fig.add_axes([0.03, 0.430, 0.94, 0.125])
ax4.set_xlim(0, 20); ax4.set_ylim(0, 2.6)
ax4.axis("off")
ax4.set_facecolor(C["light"])
section_header(ax4, 0, 2.22, 20, "④ MODEL ARCHITECTURE & TRAINING CONFIG", C["blue"])

# Model flow
model_steps = [
    ("roberta-large\nBase Model", "125M params\npre-trained", C["blue"]),
    ("Fine-tune\n7-class Head", "num_labels=7\nclassification", C["indigo"]),
    ("Weighted\nCross-Entropy", "class_weights\nfrom distribution", C["violet"]),
    ("AdamW\nOptimizer", "lr=1e-5\nwarmup=0.1", C["teal"]),
    ("Best Model\nby Macro F1", "eval per epoch\nsave_total=2", C["green"]),
]
xs_m = np.linspace(1.5, 10.5, 5)
for i, (x, (name, desc, col)) in enumerate(zip(xs_m, model_steps)):
    box(ax4, x, 1.55, 1.9, 1.5, name, desc, fc=col, fs=8.5, fs2=7.5)
    if i < len(model_steps) - 1:
        arrow(ax4, x + 0.95, 1.55, xs_m[i+1] - 0.95, 1.55)

# Config table on right
cfg = [
    ("Epochs", "5"), ("Batch Size", "8"), ("Max Length", "256 tokens"),
    ("fp16", "GPU only"), ("Train Samples", "72,800"),
]
col_x = [13.0, 16.5]
row_ys = [2.05, 1.6, 1.15, 0.7, 0.25]
ax4.text(14.75, 2.4, "Training Config", ha="center", va="center",
         fontsize=9, fontweight="bold", color=C["text"])
for (param, val), ry in zip(cfg, row_ys):
    p1 = FancyBboxPatch((12.2, ry - 0.18), 3.0, 0.36,
                        boxstyle="round,pad=0.005,rounding_size=0.02",
                        fc=C["blue"]+"22", ec=C["border"], lw=0.6, zorder=2)
    p2 = FancyBboxPatch((15.3, ry - 0.18), 3.8, 0.36,
                        boxstyle="round,pad=0.005,rounding_size=0.02",
                        fc=C["indigo"]+"22", ec=C["border"], lw=0.6, zorder=2)
    ax4.add_patch(p1); ax4.add_patch(p2)
    ax4.text(13.7, ry, param, ha="center", va="center",
             fontsize=8.5, fontweight="bold", color=C["text"], zorder=3)
    ax4.text(17.2, ry, val, ha="center", va="center",
             fontsize=8.5, color=C["indigo"], zorder=3)

# ── SECTION 5: 7D EMOTIONAL STATE SPACE ──────────────────────────────────────
ax5 = fig.add_axes([0.03, 0.295, 0.94, 0.125])
ax5.set_xlim(0, 20); ax5.set_ylim(0, 2.6)
ax5.axis("off")
ax5.set_facecolor(C["light"])
section_header(ax5, 0, 2.22, 20, "⑤ 7D EMOTIONAL STATE SPACE  (TEDA Mapping)", C["teal"])

dims = [
    ("Stress", "Acute pressure\nload", C["red"]),
    ("Anxiety", "Worry /\nnervousness", C["violet"]),
    ("Depressive\nAffect", "Low mood /\ngrief signal", C["indigo"]),
    ("Positive\nAffect", "Joy /\ngratitude", C["green"]),
    ("Cognitive\nClarity", "Focus /\nrealization", C["blue"]),
    ("Social\nConnect.", "Caring /\nlove signal", C["teal"]),
    ("Motivation", "Desire /\noptimism", C["amber"]),
]
xs_d = np.linspace(1.4, 18.6, 7)
for x, (name, desc, col) in zip(xs_d, dims):
    box(ax5, x, 1.2, 2.55, 1.7, name, desc, fc=col, fs=9, fs2=7.5)

# ── SECTION 6: BURNOUT PREDICTION ────────────────────────────────────────────
ax6 = fig.add_axes([0.03, 0.160, 0.94, 0.125])
ax6.set_xlim(0, 20); ax6.set_ylim(0, 2.6)
ax6.axis("off")
ax6.set_facecolor(C["light"])
section_header(ax6, 0, 2.22, 20, "⑥ BURNOUT PREDICTION FORMULA & THRESHOLDS", C["amber"])

# Formula components
comps = [
    ("Negative Load\n×0.45", "Stress×0.35\n+Anxiety×0.30\n+Depressive×0.35", C["red"]),
    ("Protective\nDeficit ×0.30", "(1−Positive)×0.25\n+(1−Motivation)×0.25\n+(1−Social)×0.20\n+(1−Clarity)×0.15", C["amber"]),
    ("Drift\nMagnitude ×0.15", "|ΔStress|+|ΔAnxiety|\n×3.0 capped at 1.0", C["violet"]),
    ("Baseline\n+0.05", "Minimum\noffset", C["slate"]),
]
xs_c = [2.2, 5.8, 9.4, 12.2]
for x, (name, desc, col) in zip(xs_c, comps):
    box(ax6, x, 1.55, 2.9, 1.5, name, desc, fc=col, fs=8.5, fs2=7.5)
    if x != xs_c[-1]:
        ax6.text(x + 1.55, 1.55, "+", ha="center", va="center",
                 fontsize=16, fontweight="bold", color=C["text"])

arrow(ax6, 13.7, 1.55, 14.3, 1.55)

# Threshold boxes
thresholds = [
    ("LOW\n< 0.30", C["green"]),
    ("MILD\n0.30–0.50", "#84CC16"),
    ("MODERATE\n0.50–0.70", C["amber"]),
    ("HIGH\n≥ 0.70", C["red"]),
]
xs_t = [15.0, 16.3, 17.6, 18.9]
for x, (label, col) in zip(xs_t, thresholds):
    box(ax6, x, 1.55, 1.1, 1.5, label, fc=col, fs=8, fs2=7)

# ── SECTION 7: EVALUATION RESULTS ────────────────────────────────────────────
ax7 = fig.add_axes([0.03, 0.025, 0.94, 0.125])
ax7.set_xlim(0, 20); ax7.set_ylim(0, 2.6)
ax7.axis("off")
ax7.set_facecolor(C["light"])
section_header(ax7, 0, 2.22, 20, "⑦ EVALUATION METRICS & PIPELINE OUTPUTS", C["green"])

# Metrics table
metrics = [
    ("Overall Accuracy", "Held-out test set", C["blue"]),
    ("Macro F1", "Unweighted avg across 7 classes", C["indigo"]),
    ("Weighted F1", "Support-weighted avg F1", C["violet"]),
    ("Per-class P/R/F1", "joy/neutral/anger/optimism/\nconfusion/sadness/anxiety", C["teal"]),
    ("Confusion Matrix", "Normalized 7×7 matrix\n(saved as PNG)", C["slate"]),
]
xs_ev = np.linspace(1.5, 9.5, 5)
for x, (name, desc, col) in zip(xs_ev, metrics):
    box(ax7, x, 1.2, 2.9, 1.7, name, desc, fc=col, fs=8.5, fs2=7.5)

# Pipeline outputs
outputs = [
    ("EmotionPrediction", "emotion + confidence\n+ probabilities", C["blue"]),
    ("EmotionalState", "7D vector\n[0,1] per dim", C["teal"]),
    ("BurnoutPrediction", "level + score\n+ 7d forecast", C["amber"]),
    ("DriftTimeline", "DriftPoint[]\nper interaction", C["violet"]),
    ("XAI + Recs", "explanations[]\n+ top-5 recs", C["green"]),
]
xs_op = np.linspace(11.5, 19.0, 5)
ax7.text(15.25, 2.45, "Pipeline Outputs (ChatResponse)", ha="center", va="center",
         fontsize=9, fontweight="bold", color=C["text"])
for x, (name, desc, col) in zip(xs_op, outputs):
    box(ax7, x, 1.2, 2.9, 1.7, name, desc, fc=col, fs=8.5, fs2=7.5)

# Divider line
ax7.axvline(x=10.5, ymin=0.05, ymax=0.95, color=C["border"], lw=1.5, ls="--")

# ── Save ──────────────────────────────────────────────────────────────────────
out_path = os.path.join(OUT, "kural_project_summary.png")
fig.savefig(out_path, dpi=150, bbox_inches="tight", facecolor=C["light"])
plt.close(fig)
print(f"Saved -> {out_path}")
