"""Export KURAL final report and testing summary to PDF (reportlab)."""
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle, ListFlowable, ListItem
)
from reportlab.lib import colors

ROOT = Path(r"D:\KURAL-OpenVerse-26")
OUT = ROOT / "OpenVerse_26_Final_Submission"
SHOTS = OUT / "Project_Screenshots"
ARCH = OUT / "System_Architecture.png"


def styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name="TitleK", parent=s["Title"], fontSize=20, textColor=colors.HexColor("#1e3a5f")))
    s.add(ParagraphStyle(name="H1K", parent=s["Heading1"], fontSize=14, textColor=colors.HexColor("#1e3a5f"), spaceBefore=12))
    s.add(ParagraphStyle(name="BodyK", parent=s["BodyText"], fontSize=10, leading=14, alignment=TA_JUSTIFY))
    s.add(ParagraphStyle(name="Small", parent=s["BodyText"], fontSize=8, textColor=colors.HexColor("#5b6b7c")))
    return s


def add_img(story, path, w=6.2 * inch):
    if path.exists():
        img = Image(str(path), width=w, height=w * 0.55)
        story.append(img)
        story.append(Spacer(1, 8))


def build_report():
    s = styles()
    story = []
    story.append(Paragraph("KURAL — Final Hackathon Report", s["TitleK"]))
    story.append(Paragraph("OpenVerse '26 · Team ThinkInnov", s["BodyK"]))
    story.append(Paragraph(
        "Neela Rathnam K U · Nashifa N · Tharunmithran S K<br/>"
        "Tagline: Protecting mental wellbeing before distress becomes a crisis.",
        s["Small"],
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph("1. Executive Summary", s["H1K"]))
    story.append(Paragraph(
        "KURAL is an emotionally intelligent academic wellbeing companion that converts "
        "natural-language student conversations into multidimensional emotional indicators, "
        "tracks change over time (TEDA, ESI, ABRE), and provides explainable, non-clinical support. "
        "This OpenVerse edition productizes existing KURAL research without retraining models.",
        s["BodyK"],
    ))
    story.append(Paragraph("2. Problem and Existing Solutions", s["H1K"]))
    story.append(Paragraph(
        "Students face examination stress, exhaustion, anxiety, confusion, and reduced motivation. "
        "Existing tools often rely on generic chatbots, static questionnaires, or single-label sentiment, "
        "missing longitudinal multidimensional change.",
        s["BodyK"],
    ))
    story.append(Paragraph("3. Innovation", s["H1K"]))
    story.append(Paragraph(
        "RoBERTa-large 7-class emotion recognition; seven-dimensional emotional profiling; "
        "TEDA drift analysis; ESI stability; ABRE burnout risk estimation; "
        "rule-based “Why this insight?” explainability (not SHAP/LIME); judge demo with labeled synthetic history.",
        s["BodyK"],
    ))
    story.append(Paragraph("4. Architecture", s["H1K"]))
    add_img(story, ARCH, 6.3 * inch)
    story.append(Paragraph(
        "Conversation → Safety → RoBERTa-large → 7D mapping → TEDA/ESI/ABRE → Explainable support → UI/Demo.",
        s["Small"],
    ))
    story.append(Paragraph("5. Verified / Previously Reported Metrics", s["H1K"]))
    data = [
        ["Metric", "Value", "Note"],
        ["Emotion accuracy", "65.13%", "Previously reported"],
        ["Macro F1", "60.78%", "Previously reported"],
        ["Weighted F1", "65.31%", "Previously reported"],
        ["7D tolerance (±0.15)", "89.18%", "Regression agreement, not classification accuracy"],
        ["RMSE", "0.0944", "Previously reported"],
        ["R²", "0.5098", "Previously reported"],
    ]
    t = Table(data, colWidths=[2.1 * inch, 1.2 * inch, 3.0 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t)
    story.append(Paragraph("6. Functional Testing (actual local runs)", s["H1K"]))
    tests = [
        ["Scenario", "Result"],
        ["exam_stress", "anxiety 0.6023 · live RoBERTa · ~33s"],
        ["progressive_exhaustion", "sadness 0.9029 · synthetic=True · TEDA ok · ESI Low · ABRE VERY HIGH"],
        ["recovery", "optimism 0.4986 · synthetic=True · TEDA ok · ABRE LOW"],
        ["academic_confusion", "confusion 0.8194 · live"],
        ["unknown scenario", "HTTP 404"],
    ]
    t2 = Table(tests, colWidths=[2.2 * inch, 4.1 * inch])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
    ]))
    story.append(t2)
    story.append(Paragraph("7. Implementation Challenges and Solutions", s["H1K"]))
    story.append(Paragraph(
        "TEDA/ESI/ABRE existed but were unwired — integrated into pipeline. "
        "Landing previously claimed SHAP — corrected to honest rule-based attribution. "
        "RoBERTa-large CPU latency (~10–35s) limits free hosting — local full demo retained; public deploy labeled if constrained.",
        s["BodyK"],
    ))
    story.append(Paragraph("8. Application Screenshots", s["H1K"]))
    for name in sorted(SHOTS.glob("*.png")):
        story.append(Paragraph(name.name, s["Small"]))
        add_img(story, name, 5.8 * inch)
    story.append(Paragraph("9. Responsible AI", s["H1K"]))
    story.append(Paragraph(
        "Non-clinical disclaimers; crisis safety pathway independent of emotion scores; "
        "uncertainty communication; synthetic demo history clearly labeled; no real student chats in public materials.",
        s["BodyK"],
    ))
    story.append(Paragraph("10. Team Contributions", s["H1K"]))
    story.append(Paragraph(
        "Neelarathnam — AI/backend, repository ownership, model verification. "
        "Mohammadnashifa — frontend/UI and screenshots (feature/frontend-ui PR). "
        "tharunmithran — testing/deployment docs (feature/testing-deployment PR). "
        "Contributor history requires each member’s own commits/PRs; do not fabricate authorship.",
        s["BodyK"],
    ))
    story.append(Paragraph("11. Limitations and Closing", s["H1K"]))
    story.append(Paragraph(
        "Not a diagnostic system. Free hosting may not load RoBERTa-large. "
        "Because academic success should never come at the cost of mental wellbeing.",
        s["BodyK"],
    ))
    out = OUT / "KURAL_Final_Report.pdf"
    SimpleDocTemplate(str(out), pagesize=A4, title="KURAL Final Report").build(story)
    print("report", out, out.stat().st_size)


def build_testing():
    s = styles()
    story = []
    story.append(Paragraph("KURAL — Testing Summary", s["TitleK"]))
    story.append(Paragraph("OpenVerse '26 · ThinkInnov · Actual executed results", s["Small"]))
    data = [
        ["Test", "Expected", "Observed", "Status"],
        ["/health", "ok + roberta", "ok · roberta-large-7class", "PASS"],
        ["exam_stress", "live emotion", "anxiety 0.6023 · 33490ms", "PASS"],
        ["exhaustion", "TEDA/ESI/ABRE", "sadness 0.9029 · TEDA ok · ABRE VERY HIGH", "PASS"],
        ["recovery", "improving pattern", "optimism 0.4986 · ABRE LOW", "PASS"],
        ["confusion", "confusion", "confusion 0.8194", "PASS"],
        ["unknown", "404", "404", "PASS"],
    ]
    t = Table(data, colWidths=[1.3*inch, 1.5*inch, 2.5*inch, 0.7*inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "Limitations: CPU latency 10–35s; public full-model hosting may be infeasible; "
        "authenticated chat path not re-benched in final timed retest (demo endpoints cover judges).",
        s["BodyK"],
    ))
    out = OUT / "Testing_Summary.pdf"
    SimpleDocTemplate(str(out), pagesize=A4, title="KURAL Testing Summary").build(story)
    print("testing", out, out.stat().st_size)


if __name__ == "__main__":
    build_report()
    build_testing()
