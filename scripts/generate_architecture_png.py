"""Generate a crisp, publication-quality System Architecture diagram for KURAL OpenVerse '26."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_PATH = Path(r"D:\KURAL-OpenVerse-26\OpenVerse_26_Final_Submission\System_Architecture.png")
DOCS_OUT = Path(r"D:\KURAL-OpenVerse-26\docs\figures\System_Architecture.png")


def box(ax, x, y, w, h, title, subtitle="", fc="#ffffff", ec="#0f766e", title_color="#0f2942",
        sub_color="#475569", lw=1.8, title_size=10.5, sub_size=7.8, radius=0.015):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.004,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(patch)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=sub_size, color=sub_color, zorder=4, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)


def arrow(ax, x1, y1, x2, y2, color="#1e3a5f", lw=1.7, style="-|>", rad=0.0):
    a = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=f"{style},head_length=7,head_width=4.5",
        color=color, linewidth=lw,
        connectionstyle=f"arc3,rad={rad}", zorder=2
    )
    ax.add_patch(a)


def badge(ax, x, y, text, fc="#e6f4f1", ec="#0f766e", tc="#0f766e"):
    w = 0.0082 * len(text) + 0.032
    ax.add_patch(FancyBboxPatch(
        (x, y), w, 0.034,
        boxstyle="round,pad=0.002,rounding_size=0.012",
        facecolor=fc, edgecolor=ec, linewidth=1.0, zorder=5
    ))
    ax.text(x + w / 2, y + 0.017, text, ha="center", va="center",
            fontsize=7.6, fontweight="bold", color=tc, zorder=6)


def main():
    fig = plt.figure(figsize=(14, 8.2), dpi=200, facecolor="#f4f7f8")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header band
    ax.add_patch(FancyBboxPatch((0.025, 0.885), 0.95, 0.09,
                                boxstyle="round,pad=0.002,rounding_size=0.015",
                                facecolor="#13314f", edgecolor="none", zorder=2))
    ax.text(0.05, 0.942, "KURAL — System Architecture (OpenVerse '26)",
            fontsize=19, fontweight="bold", color="white", va="center", zorder=4)
    ax.text(0.05, 0.908,
            "Emotionally Intelligent Academic Wellbeing Companion  ·  Team ThinkInnov  ·  Non-Clinical Support Pipeline",
            fontsize=9.5, color="#cbd5e1", va="center", zorder=4)
    badge(ax, 0.748, 0.914, "RoBERTa-large 7-Class", fc="#0f766e", ec="#2dd4bf", tc="white")

    # Layer backgrounds
    layers = [
        (0.025, 0.700, 0.95, 0.160, "#edf4f6", "#b6cbd4", "PRESENTATION LAYER  ·  React (Vite) + Tailwind + Recharts  (Vercel-Ready SPA)"),
        (0.025, 0.250, 0.95, 0.414, "#f0f5f9", "#b8c7d9", "FASTAPI AI PIPELINE  ·  HF Spaces Docker (16 GB RAM Free CPU) / Local Uvicorn"),
        (0.025, 0.070, 0.95, 0.155, "#edf6f4", "#a9d2cb", "DATA, PERSISTENCE & RESPONSIBLE AI BOUNDARIES"),
    ]
    for x, y, w, h, fc, ec, lbl in layers:
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.002,rounding_size=0.015",
                                    facecolor=fc, edgecolor=ec, linewidth=1.2, linestyle="--", zorder=1))
        ax.text(x + 0.018, y + h - 0.021, lbl, fontsize=7.6, fontweight="bold",
                color="#334155", va="center", zorder=4)

    # Layer 1: Frontend
    box(ax, 0.055, 0.722, 0.20, 0.092, "Landing & About", "Problem · Innovation\nTeam ThinkInnov", ec="#1e3a5f")
    box(ax, 0.285, 0.722, 0.22, 0.092, "Judge Demo Mode (/demo)", "4 One-Click Scenarios\nLive vs Synthetic Badges", fc="#e6f4f1", ec="#0f766e", lw=2.2)
    box(ax, 0.535, 0.722, 0.20, 0.092, "Chat & Dashboard", "Student Wellbeing Companion\n7D Radar · Journey Charts", ec="#1e3a5f")
    box(ax, 0.765, 0.722, 0.18, 0.092, "AI Transparency", "Metrics · Method\nLimits & Disclaimers", ec="#1e3a5f")

    # API connection arrows (FE <-> BE)
    arrow(ax, 0.395, 0.720, 0.395, 0.656, color="#0f766e", lw=2.0)
    arrow(ax, 0.635, 0.720, 0.635, 0.656, color="#1e3a5f", lw=1.7)
    ax.text(0.515, 0.678, "HTTPS REST  ·  CORS Enabled  ·  VITE_API_URL  ·  /health  ·  /api/demo/run  ·  /api/chat",
            ha="center", va="center", fontsize=7.0, fontweight="bold", color="#0f2942",
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#94a3b8", lw=0.8), zorder=5)

    # Layer 2 Top Row: Pipeline core
    box(ax, 0.055, 0.505, 0.175, 0.12, "1. Safety Screen", "Crisis keyword check\nDedicated helpline path\n(overrides scores)", fc="#fff7ed", ec="#c2410c", title_color="#9a3412")
    box(ax, 0.265, 0.505, 0.215, 0.12, "2. RoBERTa-large", "Fine-tuned 7-class NLP\njoy · neutral · anger · optimism\nconfusion · sadness · anxiety", fc="#0f766e", ec="#0d5f59", title_color="white", sub_color="#dcfce7", lw=2.2)
    box(ax, 0.515, 0.505, 0.205, 0.12, "3. 7D Projection", "Stress · Anxiety · Depressive\nPositive · Cognitive Clarity\nSocial · Motivation", fc="#ffffff", ec="#1e3a5f", lw=2.0)
    box(ax, 0.755, 0.505, 0.19, 0.12, "4. Reply & Guard", "Supportive templates\nOptional Ollama LLM\nNon-clinical framing", fc="#ffffff", ec="#1e3a5f")

    arrow(ax, 0.232, 0.565, 0.263, 0.565, color="#0f2942")
    arrow(ax, 0.482, 0.565, 0.513, 0.565, color="#0f2942")
    arrow(ax, 0.722, 0.565, 0.753, 0.565, color="#0f2942")

    # Arrows down to Analytics row
    arrow(ax, 0.617, 0.503, 0.165, 0.415, color="#0f766e", lw=1.6, rad=0.06)
    arrow(ax, 0.617, 0.503, 0.395, 0.415, color="#0f766e", lw=1.6, rad=0.03)
    arrow(ax, 0.617, 0.503, 0.625, 0.415, color="#0f766e", lw=1.6, rad=-0.03)
    arrow(ax, 0.850, 0.503, 0.850, 0.415, color="#1e3a5f", lw=1.6)

    # Layer 2 Bottom Row: Longitudinal & Explainability
    box(ax, 0.055, 0.290, 0.205, 0.122, "5a. TEDA", "Temporal Emotion Drift\nLinear regression slopes\nRequires ≥3 sessions", fc="#e6f4f1", ec="#0f766e", lw=1.8)
    box(ax, 0.285, 0.290, 0.205, 0.122, "5b. ESI", "Emotional Stability Index\nVariance + spike penalty\nInterpretable stability tier", fc="#e6f4f1", ec="#0f766e", lw=1.8)
    box(ax, 0.515, 0.290, 0.210, 0.122, "5c. ABRE", "Academic Burnout Risk\n7D + drift + stability factors\nRisk estimate (not diagnosis)", fc="#fefce8", ec="#a16207", title_color="#854d0e", lw=1.8)
    box(ax, 0.750, 0.290, 0.195, 0.122, "6. XRE & Recs", "“Why this insight?”\nRule-based attribution\n(NOT SHAP/LIME) + actions", fc="#13314f", ec="#0f2942", title_color="white", sub_color="#dbeafe", lw=1.8)

    arrow(ax, 0.262, 0.351, 0.283, 0.351, color="#0f766e", lw=1.2)
    arrow(ax, 0.492, 0.351, 0.513, 0.351, color="#0f766e", lw=1.2)
    arrow(ax, 0.727, 0.351, 0.748, 0.351, color="#13314f", lw=1.5)

    # Layer 3: Persistence, Weights, Safety
    box(ax, 0.055, 0.092, 0.215, 0.095, "Model Weights Store", "model.safetensors (1.42 GB)\nLocal / Hugging Face Hub\nGenuine inference only", ec="#0f766e")
    box(ax, 0.295, 0.092, 0.205, 0.095, "Persistence Layer", "Local JSON store (default)\nOptional Supabase Postgres\nZero real student data in demo", ec="#1e3a5f")
    box(ax, 0.525, 0.092, 0.205, 0.095, "Demo History Policy", "Scenario 1 & 4: LIVE only\nScenario 2 & 3: SYNTHETIC\nhistory explicitly labeled", fc="#fffbeb", ec="#d97706", title_color="#92400e")
    box(ax, 0.755, 0.092, 0.190, 0.095, "Safety & Privacy", "Crisis resources (iCall, etc.)\nUncertainty notes\nJWT auth for /chat", fc="#fef2f2", ec="#b91c1c", title_color="#991b1b")

    # Clean dashed upward connector from Model Weights Store along left gutter
    ax.plot([0.162, 0.162, 0.039, 0.039, 0.265], [0.189, 0.236, 0.236, 0.460, 0.460],
            color="#0f766e", lw=1.1, linestyle=":", zorder=2)
    arrow(ax, 0.265, 0.460, 0.335, 0.503, color="#0f766e", lw=1.1, style="-|>")

    # Footer
    ax.text(0.5, 0.032,
            "GitHub: github.com/Neelarathnam/KURAL-OpenVerse-26   ·   OpenVerse '26 Final Round   ·   Non-Clinical Academic Wellbeing Companion",
            ha="center", va="center", fontsize=8.2, color="#475569")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    DOCS_OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH, dpi=200, facecolor="#f4f7f8")
    fig.savefig(DOCS_OUT, dpi=200, facecolor="#f4f7f8")
    plt.close(fig)
    print(f"Saved: {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
