"""
KURAL — Architecture Diagram Generator
Run: python docs/generate_figures.py
Outputs: docs/figures/figure_1.png … figure_6.png
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

OUT = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(OUT, exist_ok=True)

# ── Colour palette ────────────────────────────────────────────────────────────
C = {
    "blue":    "#2563EB",
    "indigo":  "#4F46E5",
    "violet":  "#7C3AED",
    "teal":    "#0D9488",
    "green":   "#16A34A",
    "amber":   "#D97706",
    "red":     "#DC2626",
    "slate":   "#475569",
    "light":   "#F1F5F9",
    "white":   "#FFFFFF",
    "border":  "#CBD5E1",
    "text":    "#1E293B",
    "muted":   "#64748B",
}

ARROW = dict(arrowstyle="-|>", color=C["slate"], lw=1.4,
             mutation_scale=14, connectionstyle="arc3,rad=0.0")


def _box(ax, x, y, w, h, label, sublabel="", fc=C["blue"], tc=C["white"],
         fontsize=9, radius=0.04, bold=True):
    box = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                         boxstyle=f"round,pad=0.01,rounding_size={radius}",
                         fc=fc, ec=C["border"], lw=1.2, zorder=3)
    ax.add_patch(box)
    weight = "bold" if bold else "normal"
    ax.text(x, y + (0.012 if sublabel else 0), label,
            ha="center", va="center", fontsize=fontsize,
            color=tc, fontweight=weight, zorder=4)
    if sublabel:
        ax.text(x, y - 0.045, sublabel, ha="center", va="center",
                fontsize=fontsize - 1.5, color=tc, alpha=0.85, zorder=4)


def _arrow(ax, x0, y0, x1, y1, label="", color=C["slate"]):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4,
                                mutation_scale=13))
    if label:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(mx + 0.01, my, label, fontsize=7, color=C["muted"],
                ha="left", va="center", zorder=5)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=C["white"])
    plt.close(fig)
    print(f"  Saved -> {path}")


# ═══════════════════════════════════════════════════════════════════════════════
# Figure 1 — Overall Framework Architecture
# ═══════════════════════════════════════════════════════════════════════════════
def fig1():
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.set_xlim(0, 13); ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor(C["white"])
    ax.set_facecolor(C["light"])

    ax.text(6.5, 6.65, "Figure 1 — Overall Framework Architecture",
            ha="center", va="center", fontsize=13, fontweight="bold", color=C["text"])

    # ── Layer bands ──────────────────────────────────────────────────────────
    bands = [
        (0.2, 5.8, 1.1, "INPUT LAYER",    C["indigo"]),
        (0.2, 4.3, 1.1, "AI CORE",        C["blue"]),
        (0.2, 2.8, 1.1, "ANALYSIS LAYER", C["teal"]),
        (0.2, 1.3, 1.1, "OUTPUT LAYER",   C["green"]),
    ]
    for bx, by, bh, blabel, bc in bands:
        rect = FancyBboxPatch((bx, by - bh / 2), 12.6, bh,
                              boxstyle="round,pad=0.02,rounding_size=0.06",
                              fc=bc + "18", ec=bc + "55", lw=1.0, zorder=1)
        ax.add_patch(rect)
        ax.text(0.55, by, blabel, ha="center", va="center",
                fontsize=7, color=bc, fontweight="bold", rotation=90, zorder=2)

    # ── Input layer ──────────────────────────────────────────────────────────
    _box(ax, 3.0, 5.8, 2.2, 0.7, "Student Chat Input",
         "Natural language text", C["indigo"])
    _box(ax, 6.5, 5.8, 2.2, 0.7, "Text Pre-processing",
         "clean_text()", C["violet"])
    _box(ax, 10.0, 5.8, 2.2, 0.7, "Conversation History",
         "Session context", C["slate"])

    _arrow(ax, 4.1, 5.8, 5.4, 5.8)
    _arrow(ax, 7.6, 5.8, 8.9, 5.8)

    # ── AI Core ──────────────────────────────────────────────────────────────
    _box(ax, 4.0, 4.3, 2.6, 0.75, "Fine-tuned RoBERTa",
         "7D Regression Head", C["blue"])
    _box(ax, 8.5, 4.3, 2.6, 0.75, "7D Emotional State",
         "vector_from_probs()", C["indigo"])

    _arrow(ax, 6.5, 5.45, 4.8, 4.68)
    _arrow(ax, 5.3, 4.3, 7.2, 4.3)

    # ── Analysis layer ───────────────────────────────────────────────────────
    _box(ax, 2.5, 2.8, 2.4, 0.75, "Emotion Drift\nAnalysis (TEDA)",
         "compute_drift()", C["teal"])
    _box(ax, 6.5, 2.8, 2.4, 0.75, "Burnout Prediction",
         "predict_burnout()", C["amber"])
    _box(ax, 10.5, 2.8, 2.4, 0.75, "XAI Explanations",
         "generate_explanations()", C["violet"])

    _arrow(ax, 8.5, 3.93, 8.5, 3.18)   # 7D → burnout
    _arrow(ax, 7.2, 2.8, 5.7, 2.8)     # burnout ← drift
    _arrow(ax, 7.7, 2.8, 9.3, 2.8)     # burnout → XAI
    _arrow(ax, 8.5, 3.93, 2.5, 3.18)   # 7D → drift

    # ── Output layer ─────────────────────────────────────────────────────────
    _box(ax, 2.5, 1.3, 2.4, 0.7, "Drift Timeline",
         "DriftPoint[]", C["teal"])
    _box(ax, 5.5, 1.3, 2.4, 0.7, "Burnout Report",
         "BurnoutPrediction", C["amber"])
    _box(ax, 8.5, 1.3, 2.4, 0.7, "Recommendations",
         "generate_recommendations()", C["green"])
    _box(ax, 11.5, 1.3, 1.8, 0.7, "Assistant\nReply", "", C["slate"])

    _arrow(ax, 2.5, 2.43, 2.5, 1.65)
    _arrow(ax, 6.5, 2.43, 5.5, 1.65)
    _arrow(ax, 6.5, 2.43, 8.5, 1.65)
    _arrow(ax, 10.5, 2.43, 11.5, 1.65)

    save(fig, "figure_1_overall_framework.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Figure 2 — Layered System Architecture
# ═══════════════════════════════════════════════════════════════════════════════
def fig2():
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8)
    ax.axis("off")
    fig.patch.set_facecolor(C["white"])

    ax.text(6, 7.65, "Figure 2 — Layered System Architecture",
            ha="center", va="center", fontsize=13, fontweight="bold", color=C["text"])

    layers = [
        # (y_center, height, label, colour, components)
        (6.8, 0.9, "PRESENTATION LAYER", C["indigo"],
         ["React + Vite SPA", "Tailwind CSS", "Recharts / Lucide"]),
        (5.5, 0.9, "API GATEWAY", C["blue"],
         ["FastAPI", "CORS Middleware", "JWT Auth"]),
        (4.2, 0.9, "ROUTER LAYER", C["violet"],
         ["chat.py", "analytics.py", "auth_router.py", "model.py"]),
        (2.9, 0.9, "AI PIPELINE LAYER", C["teal"],
         ["pipeline.py", "RoBERTa 7D", "TEDA", "XAI", "Recommendations"]),
        (1.6, 0.9, "PERSISTENCE LAYER", C["green"],
         ["Supabase (PostgreSQL)", "Local JSON Store", "kural_store.json"]),
    ]

    for yc, h, label, col, comps in layers:
        rect = FancyBboxPatch((0.3, yc - h / 2), 11.4, h,
                              boxstyle="round,pad=0.02,rounding_size=0.07",
                              fc=col + "22", ec=col, lw=1.5, zorder=1)
        ax.add_patch(rect)
        ax.text(0.75, yc, label, ha="center", va="center",
                fontsize=7.5, color=col, fontweight="bold", rotation=90, zorder=2)

        n = len(comps)
        xs = np.linspace(1.8, 11.0, n)
        for x, comp in zip(xs, comps):
            _box(ax, x, yc, 2.0, 0.55, comp, fc=col, fontsize=8.5)

    # Vertical arrows between layers
    for y_top, y_bot in [(6.35, 5.95), (5.05, 4.65), (3.75, 3.35), (2.45, 2.05)]:
        _arrow(ax, 6, y_top, 6, y_bot)

    save(fig, "figure_2_layered_architecture.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Figure 3 — TEDA Pipeline
# ═══════════════════════════════════════════════════════════════════════════════
def fig3():
    fig, ax = plt.subplots(figsize=(13, 6))
    ax.set_xlim(0, 13); ax.set_ylim(0, 6)
    ax.axis("off")
    fig.patch.set_facecolor(C["white"])

    ax.text(6.5, 5.65, "Figure 3 — TEDA Pipeline (Temporal Emotion Drift Analysis)",
            ha="center", va="center", fontsize=13, fontweight="bold", color=C["text"])

    # Main pipeline steps
    steps = [
        (1.2, 3.5, "Interaction\nHistory", "EmotionalState[]", C["slate"]),
        (3.4, 3.5, "Window\nSlicing", "last N interactions", C["blue"]),
        (5.6, 3.5, "Linear\nRegression", "slope per dimension", C["indigo"]),
        (7.8, 3.5, "DriftPoint\nGeneration", "timeline[]", C["teal"]),
        (10.0, 3.5, "Slope\nSummary", "Dict[dim, slope]", C["violet"]),
        (12.0, 3.5, "Burnout\nInput", "→ Stage 5", C["amber"]),
    ]
    for x, y, label, sub, col in steps:
        _box(ax, x, y, 1.9, 0.85, label, sub, col)

    for i in range(len(steps) - 1):
        _arrow(ax, steps[i][0] + 0.95, steps[i][1],
               steps[i + 1][0] - 0.95, steps[i + 1][1])

    # Per-message drift branch
    _box(ax, 5.6, 1.8, 2.2, 0.75, "Per-Message Δ",
         "compute_per_message_drift()", C["teal"])
    _arrow(ax, 3.4, 3.08, 5.6, 2.18)
    ax.text(4.2, 2.55, "current vs\nprevious", ha="center", va="center",
            fontsize=7.5, color=C["muted"])

    # 7D dimension labels
    dims = ["Stress", "Anxiety", "Depressive\nAffect", "Positive\nAffect",
            "Cognitive\nClarity", "Social\nConnect.", "Motivation"]
    xs = np.linspace(0.7, 12.3, 7)
    for x, d in zip(xs, dims):
        _box(ax, x, 0.65, 1.6, 0.55, d, fc=C["slate"] + "cc", fontsize=7.5)
    ax.text(6.5, 1.15, "7 Dimensions tracked per interaction",
            ha="center", va="center", fontsize=8, color=C["muted"])

    save(fig, "figure_3_teda_pipeline.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Figure 4 — Academic Burnout Risk Estimation Pipeline
# ═══════════════════════════════════════════════════════════════════════════════
def fig4():
    fig, ax = plt.subplots(figsize=(12, 7))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor(C["white"])

    ax.text(6, 6.65, "Figure 4 — Academic Burnout Risk Estimation Pipeline",
            ha="center", va="center", fontsize=13, fontweight="bold", color=C["text"])

    # Inputs
    inputs = [
        (1.5, 5.5, "7D Emotional\nState Vector", C["indigo"]),
        (4.5, 5.5, "Drift Slopes\n(per dimension)", C["teal"]),
        (7.5, 5.5, "Emotion\nConfidence", C["blue"]),
    ]
    for x, y, label, col in inputs:
        _box(ax, x, y, 2.2, 0.75, label, fc=col)

    # Ensemble components
    comps = [
        (1.5, 3.9, "Negative\nSeverity", "Stress×0.35\nAnxiety×0.30\nDepressive×0.35", C["red"]),
        (4.5, 3.9, "Protective\nDeficit", "(1−Positive)×0.25\n(1−Motivation)×0.25\n(1−Social)×0.20\n(1−Clarity)×0.15", C["amber"]),
        (7.5, 3.9, "Drift\nMagnitude", "|Δ Stress|+|Δ Anxiety|\n× 3.0 × 0.15", C["violet"]),
    ]
    for x, y, label, sub, col in comps:
        _box(ax, x, y, 2.2, 1.0, label, sub, col, fontsize=8)

    for inp, comp in zip(inputs, comps):
        _arrow(ax, inp[0], inp[1] - 0.38, comp[0], comp[1] + 0.5)

    # Ensemble box
    _box(ax, 4.5, 2.3, 5.5, 0.75,
         "Ensemble Score  =  Negative×0.45 + Protective×0.30 + Drift + 0.05",
         fc=C["blue"], fontsize=8.5)
    for comp in comps:
        _arrow(ax, comp[0], comp[1] - 0.5, 4.5, 2.68)

    # Thresholds
    thresholds = [
        (1.2, 1.0, "Low\n< 0.30", C["green"]),
        (3.5, 1.0, "Mild\n0.30–0.50", C["amber"] + "cc"),
        (6.0, 1.0, "Moderate\n0.50–0.70", C["amber"]),
        (8.8, 1.0, "High\n≥ 0.70", C["red"]),
    ]
    for x, y, label, col in thresholds:
        _box(ax, x, y, 2.0, 0.65, label, fc=col, fontsize=9)

    _arrow(ax, 4.5, 1.93, 4.5, 1.33)
    ax.text(5.0, 1.6, "score → level", fontsize=7.5, color=C["muted"])

    # 7-day forecast
    _box(ax, 10.5, 1.0, 2.2, 0.65, "7-Day Forecast",
         "score + slope×7×0.5", C["slate"])
    _arrow(ax, 5.5, 2.3, 10.5, 1.33)

    save(fig, "figure_4_burnout_estimation.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Figure 5 — Explainable Recommendation Workflow
# ═══════════════════════════════════════════════════════════════════════════════
def fig5():
    fig, ax = plt.subplots(figsize=(13, 7))
    ax.set_xlim(0, 13); ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor(C["white"])

    ax.text(6.5, 6.65, "Figure 5 — Explainable Recommendation Workflow",
            ha="center", va="center", fontsize=13, fontweight="bold", color=C["text"])

    # XAI branch (left)
    ax.text(2.5, 5.9, "XAI Explanation Engine", ha="center", va="center",
            fontsize=10, fontweight="bold", color=C["violet"])
    xai_items = [
        (2.5, 5.2, "Why this prediction?",   "Stress/Anxiety/Depressive levels"),
        (2.5, 4.4, "Drift Explanation",       "Slope direction per dimension"),
        (2.5, 3.6, "Risk Explanation",        "Score + 7-day forecast"),
        (2.5, 2.8, "Confidence Explanation",  "RoBERTa conf + ensemble conf"),
        (2.5, 2.0, "Baseline (1st msg)",      "Establishes emotional baseline"),
    ]
    for x, y, title, body in xai_items:
        _box(ax, x, y, 4.2, 0.6, title, body, C["violet"], fontsize=8.5)

    # Recommendation branch (right)
    ax.text(10.0, 5.9, "Recommendation Engine", ha="center", va="center",
            fontsize=10, fontweight="bold", color=C["green"])

    _box(ax, 10.0, 5.2, 4.2, 0.6, "Catalog (8 items)",
         "Stress / Anxiety / Clarity / Social / Motivation", C["slate"])
    _box(ax, 10.0, 4.4, 4.2, 0.6, "Relevance Scoring",
         "avg(7D[targets]) + priority_boost + burnout_boost", C["teal"])
    _box(ax, 10.0, 3.6, 4.2, 0.6, "Top-K Selection",
         "top_k=5 sorted by relevance", C["green"])

    recs = [
        (8.0, 2.5, "Guided Breathing", "Stress/Anxiety", C["red"] + "cc"),
        (10.0, 2.5, "Pomodoro Block", "Clarity/Motivation", C["blue"] + "cc"),
        (12.0, 2.5, "Peer Check-in", "Social/Depressive", C["teal"] + "cc"),
    ]
    for x, y, title, target, col in recs:
        _box(ax, x, y, 1.8, 0.6, title, target, col, fontsize=8)

    _arrow(ax, 10.0, 4.84, 10.0, 4.7)
    _arrow(ax, 10.0, 4.09, 10.0, 3.9)
    _arrow(ax, 10.0, 3.29, 10.0, 2.8)

    # Shared inputs
    _box(ax, 6.5, 1.1, 3.5, 0.65, "BurnoutPrediction + EmotionalState",
         "Shared inputs to both engines", C["blue"])
    _arrow(ax, 5.0, 1.1, 2.5, 1.7)
    _arrow(ax, 8.0, 1.1, 10.0, 2.2)

    save(fig, "figure_5_xai_recommendation.png")


# ═══════════════════════════════════════════════════════════════════════════════
# Figure 6 — End-to-End Algorithmic Workflow
# ═══════════════════════════════════════════════════════════════════════════════
def fig6():
    fig, ax = plt.subplots(figsize=(10, 14))
    ax.set_xlim(0, 10); ax.set_ylim(0, 14)
    ax.axis("off")
    fig.patch.set_facecolor(C["white"])

    ax.text(5, 13.65, "Figure 6 — End-to-End Algorithmic Workflow",
            ha="center", va="center", fontsize=13, fontweight="bold", color=C["text"])

    steps = [
        # (y, label, sublabel, colour, shape)
        (12.8, "START",                    "User sends message",                    C["green"],   "oval"),
        (11.8, "Stage 1 — Text Cleaning",  "clean_text(): strip, normalise, redact",C["slate"],   "rect"),
        (10.8, "Stage 2 — RoBERTa 7D",     "classify_roberta() → 7D sigmoid scores",C["blue"],    "rect"),
        (9.8,  "Stage 3 — 7D Mapping",     "vector_from_probs() → EmotionalState",  C["indigo"],  "rect"),
        (8.8,  "Stage 4 — TEDA",           "compute_drift() → timeline + slopes",   C["teal"],    "rect"),
        (7.8,  "Stage 5 — Burnout Score",  "predict_burnout() → score + level",     C["amber"],   "rect"),
        (6.8,  "Stage 6 — XAI",            "generate_explanations() → List[XAI]",   C["violet"],  "rect"),
        (5.8,  "Stage 7 — Recommendations","generate_recommendations() → top-5",    C["green"],   "rect"),
        (4.8,  "Assistant Reply",          "generate_assistant_reply()",            C["slate"],   "rect"),
        (3.8,  "Assemble ChatResponse",    "emotion + burnout + drift + recs + XAI",C["blue"],    "rect"),
        (2.8,  "Persist to Store",         "Supabase / local JSON",                 C["teal"],    "rect"),
        (1.8,  "Return to Frontend",       "ChatResponse JSON",                     C["indigo"],  "rect"),
        (0.8,  "END",                      "Dashboard updated",                     C["green"],   "oval"),
    ]

    for y, label, sub, col, shape in steps:
        if shape == "oval":
            ellipse = mpatches.Ellipse((5, y), 5.5, 0.65, fc=col, ec=C["border"],
                                       lw=1.3, zorder=3)
            ax.add_patch(ellipse)
            ax.text(5, y, label, ha="center", va="center",
                    fontsize=9.5, fontweight="bold", color=C["white"], zorder=4)
        else:
            _box(ax, 5, y, 7.5, 0.72, label, sub, col, fontsize=9)

    # Arrows
    for i in range(len(steps) - 1):
        y0 = steps[i][0] - 0.36
        y1 = steps[i + 1][0] + 0.36
        _arrow(ax, 5, y0, 5, y1)

    # Decision diamond: model loaded?
    diamond_y = 10.3
    d = 0.38
    diamond = plt.Polygon(
        [(5, diamond_y + d), (5 + d * 1.8, diamond_y),
         (5, diamond_y - d), (5 - d * 1.8, diamond_y)],
        fc=C["amber"] + "dd", ec=C["amber"], lw=1.5, zorder=5)
    ax.add_patch(diamond)
    ax.text(5, diamond_y, "Model\nloaded?", ha="center", va="center",
            fontsize=7.5, fontweight="bold", color=C["white"], zorder=6)
    ax.text(5.85, diamond_y + 0.15, "Yes", fontsize=7.5, color=C["green"])
    ax.text(6.5, diamond_y, "No → HTTP 503", fontsize=7.5, color=C["red"])
    ax.annotate("", xy=(5, diamond_y - d), xytext=(5, diamond_y + d),
                arrowprops=dict(arrowstyle="-", color=C["amber"], lw=1.2))

    save(fig, "figure_6_end_to_end_workflow.png")


if __name__ == "__main__":
    print("Generating KURAL architecture figures …")
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("Done. All figures saved to docs/figures/")
