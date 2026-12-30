"""Extract structure from PDF template and Word report."""
from pathlib import Path
import re
from pypdf import PdfReader
from docx import Document

OUT = Path(r"E:\CapeStone\_report_extract")
OUT.mkdir(exist_ok=True)

# ---- PDF ----
pdf_path = Path(r"C:\Users\ADMIN\Downloads\Sem_7_Final_Report.pdf")
reader = PdfReader(str(pdf_path))
pdf_lines = []
pdf_lines.append(f"Pages: {len(reader.pages)}")

if reader.outline:
    def walk(outline, depth=0):
        for item in outline:
            if isinstance(item, list):
                walk(item, depth + 1)
            else:
                title = getattr(item, "title", str(item))
                pdf_lines.append("  " * depth + title)
    pdf_lines.append("=== OUTLINE ===")
    walk(reader.outline)

heading_pat = re.compile(
    r"^(CHAPTER|Chapter)\s+\d+|"
    r"^CHAPTER\s+[IVXLC]+|"
    r"^\d+\.\d*\s+[A-Z]|"
    r"^(ABSTRACT|CONTENTS|REFERENCES|APPENDIX|ACKNOWLEDGEMENT)",
    re.I,
)
kw = re.compile(
    r"(Hardware|Software|Literature|Dataset|Module|Intermediate|Requirement|"
    r"Methodology|Implementation|Result|Conclusion|Introduction|Objective)",
    re.I,
)
pdf_lines.append("\n=== HEADING-LIKE ===")
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for line in text.splitlines():
        s = line.strip()
        if not s or len(s) > 140:
            continue
        if heading_pat.search(s) or (kw.search(s) and len(s) < 90):
            pdf_lines.append(f"p{i+1}: {s}")

# Full text dump for TOC / chapter structure pages (first 15 + sample middle)
full_text = []
for i, page in enumerate(reader.pages):
    t = page.extract_text() or ""
    full_text.append(f"\n\n===== PAGE {i+1} =====\n{t}")

(OUT / "pdf_headings.txt").write_text("\n".join(pdf_lines), encoding="utf-8")
(OUT / "pdf_full.txt").write_text("".join(full_text), encoding="utf-8")
print("PDF done:", len(reader.pages), "pages")

# ---- Word report (user's editable) ----
docx_path = Path(
    r"C:\Users\ADMIN\Downloads\A_Multimodal_Report_with_Sir_Appendix_Changes (1).docx"
)
# Also peek at final team n00.5
alt = Path(r"C:\Users\ADMIN\Downloads\final team n00.5.docx")

for label, path in [("main", docx_path), ("alt_n00", alt)]:
    if not path.exists():
        print(label, "missing")
        continue
    doc = Document(str(path))
    lines = [
        f"file={path.name}",
        f"paragraphs={len(doc.paragraphs)}",
        f"tables={len(doc.tables)}",
        f"sections={len(doc.sections)}",
        "",
        "=== HEADINGS / STRUCTURE ===",
    ]
    for i, para in enumerate(doc.paragraphs):
        style = para.style.name if para.style else ""
        text = para.text.strip()
        if not text:
            continue
        is_h = "Heading" in style or bool(
            re.match(r"^(CHAPTER|Chapter)\s+\d+", text)
        ) or bool(re.match(r"^\d+(\.\d+){0,3}\s+[A-Za-z]", text))
        if is_h or "Heading" in style:
            lines.append(f"{i}|{style}|{text[:200]}")

    lines.append("\n=== ALL NON-EMPTY PARAS (truncated 250) ===")
    for i, para in enumerate(doc.paragraphs):
        style = para.style.name if para.style else ""
        text = para.text.strip()
        if text:
            lines.append(f"{i}|{style}|{text[:250]}")

    lines.append("\n=== TABLES SUMMARY ===")
    for ti, table in enumerate(doc.tables):
        rows = len(table.rows)
        cols = len(table.columns) if table.rows else 0
        preview = []
        for r in table.rows[:3]:
            preview.append(" | ".join(c.text.strip()[:40] for c in r.cells))
        lines.append(f"T{ti}: {rows}x{cols}")
        lines.extend(f"  {p}" for p in preview)

    (OUT / f"docx_{label}_structure.txt").write_text("\n".join(lines), encoding="utf-8")
    print(label, "done", path.name)

print("Wrote to", OUT)
