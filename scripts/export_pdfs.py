"""Export publication-quality KURAL_Final_Report.pdf and Testing_Summary.pdf (reportlab)."""
from __future__ import annotations

from pathlib import Path
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(r"D:\KURAL-OpenVerse-26")
OUT = ROOT / "OpenVerse_26_Final_Submission"
SHOTS = OUT / "Project_Screenshots"
ARCH = OUT / "System_Architecture.png"

NAVY = colors.HexColor("#13314f")
TEAL = colors.HexColor("#0f766e")
TEAL_BG = colors.HexColor("#e6f4f1")
SLATE = colors.HexColor("#475569")
LINE = colors.HexColor("#cbd5e1")
AMBER_BG = colors.HexColor("#fffbeb")
AMBER_TXT = colors.HexColor("#92400e")
LIGHT_ROW = colors.HexColor("#f4f7f8")


def build_styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("CoverTitle", fontName="Helvetica-Bold", fontSize=30, leading=36, textColor=NAVY, alignment=TA_LEFT))
    s.add(ParagraphStyle("CoverSub", fontName="Helvetica", fontSize=14, leading=20, textColor=TEAL, spaceBefore=6))
    s.add(ParagraphStyle("CoverTag", fontName="Helvetica-Oblique", fontSize=11, leading=16, textColor=SLATE, spaceBefore=10))
    s.add(ParagraphStyle("H1K", fontName="Helvetica-Bold", fontSize=13.5, leading=18, textColor=NAVY, spaceBefore=14, spaceAfter=5))
    s.add(ParagraphStyle("H2K", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=TEAL, spaceBefore=8, spaceAfter=3))
    s.add(ParagraphStyle("BodyK", fontName="Helvetica", fontSize=9.3, leading=13.8, textColor=colors.HexColor("#1e293b"), alignment=TA_JUSTIFY, spaceAfter=5))
    s.add(ParagraphStyle("BulletK", fontName="Helvetica", fontSize=9.1, leading=13, textColor=colors.HexColor("#1e293b"), leftIndent=14, spaceAfter=3))
    s.add(ParagraphStyle("Caption", fontName="Helvetica-Oblique", fontSize=8, leading=10.5, textColor=SLATE, alignment=TA_CENTER, spaceBefore=3, spaceAfter=8))
    s.add(ParagraphStyle("CellHdr", fontName="Helvetica-Bold", fontSize=8.3, leading=10.5, textColor=colors.white))
    s.add(ParagraphStyle("CellTxt", fontName="Helvetica", fontSize=8.1, leading=10.8, textColor=colors.HexColor("#1e293b")))
    s.add(ParagraphStyle("Callout", fontName="Helvetica", fontSize=8.8, leading=12.8, textColor=AMBER_TXT))
    return s


def add_img(story, path: Path, max_w: float = 6.7 * inch, max_h: float = 3.9 * inch, caption: str = "", s=None):
    if not path.is_file():
        return
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    items = [Image(str(path), width=w, height=h)]
    if caption and s:
        items.append(Paragraph(caption, s["Caption"]))
    else:
        items.append(Spacer(1, 6))
    story.append(KeepTogether(items))


def styled_table(rows, col_widths, header_color=NAVY, s=None):
    formatted = []
    for r_idx, row in enumerate(rows):
        formatted.append([
            Paragraph(str(c), s["CellHdr"] if r_idx == 0 else s["CellTxt"]) for c in row
        ])
    t = Table(formatted, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), header_color),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    for r in range(1, len(rows)):
        if r % 2 == 0:
            style.append(("BACKGROUND", (0, r), (-1, r), LIGHT_ROW))
    t.setStyle(TableStyle(style))
    return t


def make_hf(title_text: str):
    def _draw(canvas, doc):
        canvas.saveState()
        w, h = A4
        if doc.page > 1:
            canvas.setStrokeColor(LINE)
            canvas.setLineWidth(0.5)
            canvas.line(0.65 * inch, h - 0.55 * inch, w - 0.65 * inch, h - 0.55 * inch)
            canvas.setFont("Helvetica", 7.5)
            canvas.setFillColor(SLATE)
            canvas.drawString(0.65 * inch, h - 0.48 * inch, title_text)
            canvas.drawRightString(w - 0.65 * inch, h - 0.48 * inch, "Team ThinkInnov  ·  OpenVerse '26")
        canvas.setStrokeColor(LINE)
        canvas.line(0.65 * inch, 0.52 * inch, w - 0.65 * inch, 0.52 * inch)
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(SLATE)
        canvas.drawString(0.65 * inch, 0.38 * inch, "KURAL — Non-clinical academic wellbeing companion")
        canvas.drawRightString(w - 0.65 * inch, 0.38 * inch, f"Page {doc.page}")
        canvas.restoreState()
    return _draw


def build_report():
    s = build_styles()
    story = []

    # Cover Page
    story.append(Spacer(1, 0.9 * inch))
    story.append(Table(
        [[Paragraph("OPENVERSE '26  ·  ROUND 3 FINAL SUBMISSION", s["CellHdr"])]],
        colWidths=[3.8 * inch],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), TEAL),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]),
    ))
    story.append(Spacer(1, 18))
    story.append(Paragraph("KURAL", s["CoverTitle"]))
    story.append(Paragraph("Emotionally Intelligent Academic Wellbeing Companion", s["CoverSub"]))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=2, color=TEAL, spaceAfter=14))
    story.append(Paragraph(
        "“Protecting mental wellbeing before distress becomes a crisis — "
        "because academic success should never come at the cost of mental wellbeing.”",
        s["CoverTag"],
    ))
    story.append(Spacer(1, 28))

    meta_rows = [
        ["Field", "Details"],
        ["Team Name", "ThinkInnov"],
        ["Team Members", "Neela Rathnam K U (@Neelarathnam) · Nashifa N (@Mohammadnashifa) · Tharunmithran S K (@tharunmithran)"],
        ["Repository", "https://github.com/Neelarathnam/KURAL-OpenVerse-26"],
        ["Edition", "KURAL-OpenVerse-26 (derived from preserved KURAL research codebase; no model retraining)"],
        ["Core Stack", "React (Vite) · Tailwind CSS · Recharts · FastAPI · RoBERTa-large (7-class)"],
        ["Analytics Modules", "7D Emotional Profiling · TEDA · ESI · ABRE · Rule-based XRE · Crisis Safety Pathway"],
        ["Scope Boundary", "Non-clinical academic wellbeing companion — not a medical diagnostic system"],
    ]
    story.append(styled_table(meta_rows, [1.85 * inch, 4.95 * inch], header_color=NAVY, s=s))
    story.append(Spacer(1, 30))

    story.append(Table(
        [[Paragraph(
            "<b>Transparency &amp; Attribution Notice:</b> Existing research assets (RoBERTa-large model weights, "
            "7D mapping logic, TEDA/ESI/ABRE formulations, and previously reported evaluation metrics) are preserved "
            "and explicitly labeled. OpenVerse '26 multi-session demo scenarios use clearly badged synthetic historical "
            "data paired with live model inference on the current message. AI-assisted coding tools (including NexusCode "
            "as required by competition rules) were used transparently.",
            s["Callout"],
        )]],
        colWidths=[6.8 * inch],
        style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), AMBER_BG),
            ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#d97706")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]),
    ))
    story.append(PageBreak())

    # 1. Abstract & Problem Statement
    story.append(Paragraph("1. Abstract &amp; Problem Statement", s["H1K"]))
    story.append(Paragraph(
        "Academic pressure routinely manifests as examination stress, exhaustion, confusion, anxiety, reduced motivation, "
        "and social withdrawal — often escalating quietly before a student seeks help. KURAL transforms natural-language "
        "student conversations into interpretable multidimensional emotional indicators, tracks longitudinal trajectory "
        "changes, and returns explainable, non-clinical academic recovery actions. Rather than wrapping a generic LLM "
        "chatbot, KURAL integrates a fine-tuned RoBERTa-large seven-class emotion classifier, a seven-dimensional "
        "wellbeing projection, Temporal Emotion Drift Analysis (TEDA), the Emotional Stability Index (ESI), Academic "
        "Burnout Risk Estimation (ABRE), a dedicated crisis safety screen, and rule-based “Why this insight?” explanations.",
        s["BodyK"],
    ))

    # 2. Existing Solutions & Research Gap
    story.append(Paragraph("2. Existing Solutions &amp; Research Gap", s["H1K"]))
    gap_rows = [
        ["Approach", "Common Strength", "Key Gap Addressed by KURAL"],
        ["Generic wellbeing chatbots", "Conversational warmth", "No longitudinal emotion vector, drift slope, or calibrated uncertainty."],
        ["Static self-report surveys", "Standardized scoring", "Periodic snapshot only; high friction; misses day-to-day academic strain."],
        ["Single-label sentiment APIs", "Fast polarity output", "Collapses complex states (e.g., anxious confusion) into positive/negative."],
        ["Black-box risk scores", "Compact numeric alert", "Fails to explain contributing dimensions or non-clinical boundaries."],
    ]
    story.append(styled_table(gap_rows, [1.85 * inch, 1.7 * inch, 3.25 * inch], header_color=TEAL, s=s))

    # 3. Proposed Solution & Unique Innovation
    story.append(Paragraph("3. Proposed Solution &amp; Unique Innovation", s["H1K"]))
    for bullet in [
        "<b>Genuine Transformer Inference:</b> Fine-tuned RoBERTa-large outputs a calibrated probability distribution across 7 emotions (joy, neutral, anger, optimism, confusion, sadness, anxiety).",
        "<b>Seven-Dimensional Wellbeing Profile:</b> Emotion probabilities map onto Stress, Anxiety, Depressive Affect, Positive Affect, Cognitive Clarity, Social Connectedness, and Motivation.",
        "<b>Longitudinal Intelligence (TEDA · ESI · ABRE):</b> Measures directional drift (≥3 sessions), volatility/spike stability, and non-clinical academic burnout risk factors.",
        "<b>Honest Explainability:</b> “Why this insight?” exposes detected emotion, confidence, top contributing dimensions, history summary, rationale, uncertainty, and limits — explicitly stating it is rule-based attribution (not SHAP/LIME).",
        "<b>Judge-Ready Transparency:</b> One-click Demo Mode distinguishes <i>LIVE INFERENCE</i> from <i>SYNTHETIC HISTORY + LIVE CURRENT MESSAGE</i> with zero hidden fake fallbacks.",
    ]:
        story.append(Paragraph(f"•  {bullet}", s["BulletK"]))

    # 4. System Architecture & Technical Implementation
    story.append(Paragraph("4. System Architecture &amp; Technical Implementation", s["H1K"]))
    story.append(Paragraph(
        "The presentation tier is a React (Vite) single-page application styled with Tailwind CSS and Recharts, "
        "configured for Vercel hosting (SPA rewrite in <code>kural/vercel.json</code>, API origin supplied through "
        "<code>VITE_API_URL</code> with zero hardcoded localhost values in production bundles). The backend tier is a "
        "FastAPI service running synchronous RoBERTa inference in worker threads so <code>/health</code> stays responsive. "
        "A Docker deployment bundle (<code>hf_space/</code>) targets free Hugging Face Spaces CPU Basic (16 GB RAM), "
        "while local development runs identically via Uvicorn.",
        s["BodyK"],
    ))
    add_img(story, ARCH, max_w=6.8 * inch, max_h=4.0 * inch,
            caption="Figure 1: KURAL OpenVerse '26 end-to-end architecture — presentation layer, FastAPI AI pipeline, and responsible AI boundaries.", s=s)

    # 5. Dataset & Model Details
    story.append(Paragraph("5. Dataset &amp; Model Details", s["H1K"]))
    story.append(Paragraph(
        "KURAL preserves the research-phase fine-tuned RoBERTa-large sequence classification checkpoint "
        "(<code>model/kural-roberta/model.safetensors</code>, ~1.42 GB; optimizer checkpoint excluded from deployment "
        "and Git). Input preprocessing applies Unicode NFC normalization, URL removal, placeholder substitution, "
        "punctuation collapsing, and case preservation so emotionally salient cues remain intact for RoBERTa's tokenizer. "
        "No retraining was performed during the OpenVerse '26 edition.",
        s["BodyK"],
    ))

    # 6. Verified / Previously Reported Performance Metrics
    story.append(Paragraph("6. Performance Metrics (Previously Reported Research Results)", s["H1K"]))
    m_rows = [
        ["Category", "Metric", "Value", "Interpretation / Disclosure"],
        ["7-Class Emotion", "Test Accuracy", "65.13%", "Previously reported research result"],
        ["7-Class Emotion", "Macro F1", "60.78%", "Previously reported; reflects minority-class variance"],
        ["7-Class Emotion", "Weighted F1", "65.31%", "Previously reported research result"],
        ["7D Regression", "Tolerance Accuracy (±0.15)", "89.18%", "Regression agreement — NOT classification accuracy"],
        ["7D Regression", "RMSE", "0.0944", "Previously reported research result"],
        ["7D Regression", "R²", "0.5098", "Substantial unexplained variance; directional signal only"],
    ]
    story.append(styled_table(m_rows, [1.2 * inch, 1.75 * inch, 0.85 * inch, 3.0 * inch], header_color=NAVY, s=s))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        "<b>Per-class F1 (previously reported):</b> Joy 0.8265 · Sadness 0.7885 · Anxiety 0.6417 · Anger 0.6349 · "
        "Confusion 0.5094 · Neutral 0.4630 · Optimism 0.3908. Optimism and Neutral remain weaker classes and are "
        "documented openly in the AI Transparency page.",
        s["BodyK"],
    ))
    cm = ROOT / "confusion_matrix.png"
    tl = ROOT / "training_loss.png"
    if cm.is_file() or tl.is_file():
        imgs = []
        if cm.is_file():
            imgs.append(cm)
        if tl.is_file():
            imgs.append(tl)
        for p in imgs:
            add_img(story, p, max_w=5.2 * inch, max_h=2.7 * inch,
                    caption=f"Preserved research artifact: {p.name} (not retrained in OpenVerse '26).", s=s)

    # 7. Seven-Dimensional Emotional Intelligence Framework
    story.append(Paragraph("7. Seven-Dimensional Emotional Intelligence Framework", s["H1K"]))
    dims_rows = [
        ["Dimension", "Polarity", "Role in TEDA / ESI / ABRE"],
        ["Stress", "Strain indicator", "Weighted strongly in ABRE risk estimation and worsening drift alerts."],
        ["Anxiety", "Strain indicator", "Captures exam/deadline tension; primary trigger for grounding actions."],
        ["Depressive Affect", "Strain indicator", "Monitors sustained low mood / exhaustion across sessions."],
        ["Positive Affect", "Protective factor", "Buffers burnout risk and highlights recovery trajectories."],
        ["Cognitive Clarity", "Protective factor", "Drops sharply during academic confusion; drives task decomposition."],
        ["Social Connectedness", "Protective factor", "Low values prompt peer/mentor outreach suggestions."],
        ["Motivation", "Protective factor", "Declining slope signals emerging disengagement or fatigue."],
    ]
    story.append(styled_table(dims_rows, [1.65 * inch, 1.3 * inch, 3.85 * inch], header_color=TEAL, s=s))

    # 8. Implementation Challenges & Solutions
    story.append(Paragraph("8. Implementation Challenges &amp; Solutions", s["H1K"]))
    ch_rows = [
        ["Challenge", "Root Cause", "Solution Implemented"],
        ["Disconnected research modules", "TEDA/ESI/ABRE/XRE existed outside chat responses", "Wired all five modules into pipeline.py and demo.py payloads."],
        ["Inaccurate legacy UI copy", "Old About/Landing pages claimed SHAP, LSTM, and placeholder team", "Rewrote About.jsx, Footer.jsx, and AI Transparency with honest attributions and ThinkInnov members."],
        ["Event-loop blocking on CPU", "async def handlers ran synchronous RoBERTa inference", "Converted /api/demo/run and /api/chat to sync def so FastAPI uses worker threads; /health stays responsive."],
        ["Heavy model weights (1.42 GB)", "RoBERTa-large exceeds tiny free PaaS RAM (512 MB)", "Packaged Docker HF Spaces deployment (16 GB RAM free) excluding 2.84 GB optimizer.pt; added production CORS regex for Vercel."],
        ["Encoding &amp; branding hygiene", "Mojibake in README.md and optional tool mentions", "Rewrote README.md in clean UTF-8 and cleaned optional promotional tool references while preserving disclosures."],
    ]
    story.append(styled_table(ch_rows, [1.75 * inch, 2.15 * inch, 2.9 * inch], header_color=NAVY, s=s))

    # 9. Actual Testing Results
    story.append(Paragraph("9. Actual Testing Results (Local Live Verification)", s["H1K"]))
    t_rows = [
        ["Test Case", "Expected", "Observed (Live RoBERTa-large)", "Status"],
        ["GET /health", "ok + roberta-large", "status=ok · inference_mode=roberta-large-7class · modules=5", "PASS"],
        ["exam_stress", "Live anxiety + 7D", "anxiety (conf=0.6023) · synthetic=False · abre=LOW · 33.5s", "PASS"],
        ["progressive_exhaustion", "Synthetic + TEDA/ESI/ABRE", "sadness (conf=0.9029) · synthetic=True · TEDA ok · ABRE VERY HIGH · 16.9s", "PASS"],
        ["recovery", "Improving trajectory", "optimism (conf=0.4986) · synthetic=True · TEDA ok · ABRE LOW · 14.7s", "PASS"],
        ["academic_confusion", "Confusion + actions", "confusion (conf=0.8194) · synthetic=False · abre=MODERATE · 10.0s", "PASS"],
        ["unknown scenario", "HTTP 404", "HTTP 404 returned cleanly", "PASS"],
        ["Safety unit check", "Crisis pathway", "Crisis phrasing triggers is_crisis=True override", "PASS"],
        ["Frontend production build", "Clean dist/ without localhost", "vite build succeeded in 8.79s · zero localhost/placeholder leaks", "PASS"],
    ]
    story.append(styled_table(t_rows, [1.55 * inch, 1.4 * inch, 3.15 * inch, 0.7 * inch], header_color=TEAL, s=s))

    # 10. Screenshots
    story.append(PageBreak())
    story.append(Paragraph("10. Working Application Screenshots (1440×900 Desktop)", s["H1K"]))
    shot_captions = [
        ("01_landing.png", "Landing Page — KURAL brand, mission statement, and OpenVerse '26 entry actions."),
        ("02_demo_home.png", "Judge Demo Mode — four one-click scenarios with LIVE vs SYNTHETIC labels and live /health bar."),
        ("03_exam_stress_results.png", "Scenario 1: Examination Stress — live RoBERTa-large inference and supportive response."),
        ("04_7d_radar_probs.png", "Seven-dimensional radar profile and sorted 7-class emotion probability distribution."),
        ("05_explainability_recommendations.png", "Rule-based “Why this insight?” explainability, contributing dimensions, and personalized actions."),
        ("06_exhaustion_burnout_teda_esi_abre.png", "Scenario 2: Progressive Academic Exhaustion — ABRE risk, ESI stability, and TEDA drift indicators."),
        ("07_emotional_journey_exhaustion.png", "Emotional journey chart (synthetic historical trajectory + live current point) for worsening strain."),
        ("08_emotional_recovery.png", "Scenario 3: Emotional Recovery — improving message evaluated with labeled synthetic history."),
        ("09_emotional_journey_recovery.png", "Emotional journey chart demonstrating recovery trajectory across sessions."),
        ("10_ai_transparency.png", "AI Transparency page — previously reported metrics, per-class F1, limitations, and boundaries."),
        ("11_about_team.png", "About page — Team ThinkInnov (three official members) and accurate technical stack."),
        ("12_chat_interface.png", "Student Chat Interface — authenticated full conversational wellbeing companion."),
        ("12_login_page.png", "Authentication screen protecting personal student conversations."),
    ]
    for fname, cap in shot_captions:
        p = SHOTS / fname
        if p.is_file():
            add_img(story, p, max_w=6.6 * inch, max_h=3.65 * inch, caption=cap, s=s)

    # 11. Responsible AI, Limitations, Social Impact, Future Scope
    story.append(Paragraph("11. Responsible AI &amp; Limitations", s["H1K"]))
    for bullet in [
        "<b>Non-Clinical Boundary:</b> KURAL supports academic wellbeing awareness; it does not diagnose depression, anxiety disorders, or burnout syndromes.",
        "<b>Dedicated Crisis Safety Pathway:</b> Acute self-harm language overrides emotion scoring and surfaces support helplines (e.g., iCall, Vandrevala Foundation, IASP directory).",
        "<b>Honest Limitations:</b> RoBERTa-large CPU inference takes ~10–35s; Optimism and Neutral have weaker previously reported F1; 7D R²=0.5098 implies substantial unexplained variance; TEDA/ESI require ≥3 interactions.",
        "<b>Privacy:</b> Local JSON persistence is enabled by default for demos; zero authentic student conversations appear in public repository artifacts.",
    ]:
        story.append(Paragraph(f"•  {bullet}", s["BulletK"]))

    story.append(Paragraph("12. Social Impact &amp; Future Scope", s["H1K"]))
    story.append(Paragraph(
        "By making subtle shifts in academic stress, motivation, and cognitive clarity visible early, KURAL empowers "
        "students to take manageable recovery steps before burnout peaks. Planned next steps include distilled lightweight "
        "inference models for lower latency, optional voice prosody cues, multilingual regional support, calibrated "
        "uncertainty displays, and privacy-preserving institutional counselor dashboards built on explicit student consent.",
        s["BodyK"],
    ))

    # 13. Team ThinkInnov
    story.append(Paragraph("13. Team ThinkInnov &amp; Verified Contribution Status", s["H1K"]))
    team_rows = [
        ["Member", "GitHub Handle", "Assigned Focus &amp; Branch", "GitHub Status (31 Dec 2026)"],
        ["Neela Rathnam K U", "@Neelarathnam", "AI/ML backend, pipeline wiring, HF Docker prep, report &amp; packaging (main / feature/ai-backend)", "Verified commits on main"],
        ["Nashifa N", "@Mohammadnashifa", "Frontend UI polish, demo labels, screenshot review (feature/frontend-ui)", "Invite pending acceptance / PR pending"],
        ["Tharunmithran S K", "@tharunmithran", "Testing summary &amp; deployment documentation (feature/testing-deployment)", "Invite pending acceptance / PR pending"],
    ]
    story.append(styled_table(team_rows, [1.45 * inch, 1.25 * inch, 2.55 * inch, 1.55 * inch], header_color=NAVY, s=s))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Individual commit authorship is strictly preserved. No collaborator commits were fabricated or impersonated.",
        s["Caption"],
    ))

    out = OUT / "KURAL_Final_Report.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=0.65 * inch, rightMargin=0.65 * inch,
        topMargin=0.72 * inch, bottomMargin=0.68 * inch,
        title="KURAL — Final Report (OpenVerse '26)",
        author="Team ThinkInnov",
    )
    hf = make_hf("KURAL — OpenVerse '26 Final Report")
    doc.build(story, onFirstPage=hf, onLaterPages=hf)
    print(f"Generated: {out} ({out.stat().st_size} bytes)")


def build_testing():
    s = build_styles()
    story = []
    story.append(Paragraph("KURAL — Testing &amp; Verification Summary", s["CoverTitle"]))
    story.append(Paragraph("OpenVerse '26 · Team ThinkInnov · Actual Executed Results", s["CoverSub"]))
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=12))

    story.append(Paragraph("Environment", s["H1K"]))
    story.append(Paragraph(
        "Backend: FastAPI + Uvicorn (<code>http://127.0.0.1:8000</code>) · "
        "Frontend: React + Vite (<code>http://127.0.0.1:5173</code>) · "
        "Model: Fine-tuned RoBERTa-large (<code>model.safetensors</code>, 1.42 GB) · "
        "Hardware: CPU inference · Production build verified with <code>vite build</code>.",
        s["BodyK"],
    ))

    story.append(Paragraph("Functional &amp; Integration Test Matrix", s["H1K"]))
    data = [
        ["Test ID", "Test Case", "Expected", "Observed", "Status"],
        ["T-01", "GET /health", "ok + roberta-large", "status=ok · roberta-large-7class · modules=5", "PASS"],
        ["T-02", "exam_stress", "Live anxiety inference", "anxiety conf=0.6023 · synthetic=False · abre=LOW · 33.5s", "PASS"],
        ["T-03", "progressive_exhaustion", "Synthetic + TEDA/ESI/ABRE", "sadness conf=0.9029 · synthetic=True · TEDA ok · ABRE VERY HIGH · 16.9s", "PASS"],
        ["T-04", "recovery", "Improving synthetic trajectory", "optimism conf=0.4986 · synthetic=True · TEDA ok · ABRE LOW · 14.7s", "PASS"],
        ["T-05", "academic_confusion", "Confusion + decomposition", "confusion conf=0.8194 · synthetic=False · abre=MODERATE · 10.0s", "PASS"],
        ["T-06", "Unknown scenario", "HTTP 404", "HTTP 404 returned cleanly", "PASS"],
        ["T-07", "Crisis safety unit", "is_crisis=True override", "Crisis phrasing triggers dedicated helpline path", "PASS"],
        ["T-08", "Frontend prod build", "Zero build errors", "vite build passed (8.79s); no localhost leaks in dist/", "PASS"],
        ["T-09", "CORS regex readiness", "Allow Vercel origins", "allow_origin_regex=^https://.*\\.vercel\\.app$ configured", "PASS"],
        ["T-10", "Public cloud deployment", "Live HF Space + Vercel URLs", "Pending HF + Vercel user authentication", "BLOCKED"],
    ]
    story.append(styled_table(data, [0.55 * inch, 1.35 * inch, 1.45 * inch, 2.75 * inch, 0.7 * inch], header_color=NAVY, s=s))

    story.append(Paragraph("Known Limitations &amp; Notes", s["H1K"]))
    for bullet in [
        "RoBERTa-large CPU inference latency is 10–35 seconds per scenario; UI displays an explicit loading notice.",
        "Sync route handlers (<code>def run_demo</code>, <code>def chat</code>) keep <code>/health</code> responsive during model inference.",
        "Scenarios 2 and 3 intentionally pair synthetic multi-session histories with live inference on the final message.",
        "Public hosting requires Hugging Face authentication (for the 16 GB RAM free Docker Space) and Vercel GitHub authorization.",
    ]:
        story.append(Paragraph(f"•  {bullet}", s["BulletK"]))

    out = OUT / "Testing_Summary.pdf"
    doc = SimpleDocTemplate(
        str(out), pagesize=A4,
        leftMargin=0.65 * inch, rightMargin=0.65 * inch,
        topMargin=0.72 * inch, bottomMargin=0.68 * inch,
        title="KURAL — Testing Summary (OpenVerse '26)",
        author="Team ThinkInnov",
    )
    hf = make_hf("KURAL — Testing & Verification Summary")
    doc.build(story, onFirstPage=hf, onLaterPages=hf)
    print(f"Generated: {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    build_report()
    build_testing()
