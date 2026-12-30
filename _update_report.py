# -*- coding: utf-8 -*-
"""
Update the Phase-I Word report:
- Insert Chapter 6 Hardware/Software Requirements
- Renumber subsequent chapters/figures/tables/equations/cross-refs
- Expand Literature Review comparison table
- Add dataset details, intermediate results, and project modules
"""

from __future__ import annotations

import copy
import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Twips, Cm, Inches
from docx.text.paragraph import Paragraph
from docx.table import Table

SRC = Path(r"C:\Users\ADMIN\Downloads\A_Multimodal_Report_with_Sir_Appendix_Changes (1).docx")
OUT_DOWNLOADS = Path(r"C:\Users\ADMIN\Downloads\A_Multimodal_Emotion_Aware_Conversational_Agent_UPDATED.docx")
OUT_WORKSPACE = Path(r"E:\CapeStone\A_Multimodal_Emotion_Aware_Conversational_Agent_UPDATED.docx")

PLACEHOLDER_MARK = "[TO BE CONFIRMED BY AUTHOR]"


def set_run_font(run, size=14, bold=False, italic=False, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def set_paragraph_format(paragraph, space_after=6, line_spacing=1.5, align=None):
    pf = paragraph.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(0)
    pf.line_spacing = line_spacing
    if align is not None:
        paragraph.alignment = align


def clear_paragraph(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag.endswith("}r") or child.tag.endswith("}hyperlink"):
            p.remove(child)


def set_paragraph_text(paragraph, text, size=14, bold=False, italic=False, align=None):
    clear_paragraph(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    set_paragraph_format(paragraph, align=align)
    return paragraph


def insert_paragraph_before(paragraph, text="", size=14, bold=False, italic=False, align=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addprevious(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        run = new_para.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic)
    set_paragraph_format(new_para, align=align)
    return new_para


def insert_paragraph_after(paragraph, text="", size=14, bold=False, italic=False, align=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        run = new_para.add_run(text)
        set_run_font(run, size=size, bold=bold, italic=italic)
    set_paragraph_format(new_para, align=align)
    return new_para


def insert_table_after(paragraph, rows, cols):
    """Insert a table immediately after the given paragraph; return Table."""
    tbl = paragraph._parent.add_table(rows, cols, width=Inches(6.5))
    # Move the newly appended table to sit after paragraph
    tbl._tbl.getparent().remove(tbl._tbl)
    paragraph._p.addnext(tbl._tbl)
    return tbl


def set_cell_text(cell, text, size=10, bold=False):
    # Clear existing paragraphs
    for p in cell.paragraphs:
        clear_paragraph(p)
    p = cell.paragraphs[0]
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    set_paragraph_format(p, space_after=2, line_spacing=1.15)
    # Prefer tighter cell margins
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), "40")
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    # replace existing tcMar if present
    for old in tcPr.xpath("./w:tcMar"):
        tcPr.remove(old)
    tcPr.append(tcMar)


def shade_cell(cell, fill="D9E2F3"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    for old in tcPr.xpath("./w:shd"):
        tcPr.remove(old)
    tcPr.append(shd)


def replace_in_text(text: str) -> str:
    """
    Renumber chapters/figures/tables/equations after inserting new Chapter 6.
    Apply from highest numbers downward via temporary tokens.
    """
    if not text:
        return text
    original = text

    # Temporary tokens to avoid cascading replacements
    reps = [
        # Chapters (word form)
        (r"\bChapter 11\b", "§CH12§"),
        (r"\bChapter 10\b", "§CH11§"),
        (r"\bChapter 9\b", "§CH10§"),
        (r"\bChapter 8\b", "§CH9§"),
        (r"\bChapter 7\b", "§CH8§"),
        (r"\bChapter 6\b", "§CH7§"),
        # CHAPTER headings (keep CHAPTER - N form)
        (r"\bCHAPTER\s*-\s*11\b", "§CHAPTER-12§"),
        (r"\bCHAPTER\s*-\s*10\b", "§CHAPTER-11§"),
        (r"\bCHAPTER\s*-\s*9\b", "§CHAPTER-10§"),
        (r"\bCHAPTER\s*-\s*8\b", "§CHAPTER-9§"),
        (r"\bCHAPTER\s*-\s*7\b", "§CHAPTER-8§"),
        (r"\bCHAPTER\s*-\s*6\b", "§CHAPTER-7§"),
        (r"\bCHAPTER\s+11\b", "§CHAPTER-12§"),
        (r"\bCHAPTER\s+10\b", "§CHAPTER-11§"),
        (r"\bCHAPTER\s+9\b", "§CHAPTER-10§"),
        (r"\bCHAPTER\s+8\b", "§CHAPTER-9§"),
        (r"\bCHAPTER\s+7\b", "§CHAPTER-8§"),
        (r"\bCHAPTER\s+6\b", "§CHAPTER-7§"),
        # TOC-style "11 REFERENCES" etc. handled separately for TOC block
        # Figures
        (r"\bFigure 7\.(\d+)\b", r"§FIG8.\1§"),
        (r"\bFigure 6\.(\d+)\b", r"§FIG7.\1§"),
        # Tables
        (r"\bTable 7\.(\d+)\b", r"§TAB8.\1§"),
        (r"\bTable 6\.(\d+)\b", r"§TAB7.\1§"),
        # Equations
        (r"\bEquation 7\.(\d+)\b", r"§EQ8.\1§"),
        (r"\bEquations 7\.(\d+)\b", r"§EQS8.\1§"),
        # Numbered equation suffixes like (7.1)
        (r"\((7)\.(\d+)\)", r"(§E8§.\2)"),
        # Subsection numbers at start of heading lines: 7.x -> 8.x, 6.x -> 7.x
        # Do NOT touch 1.x-5.x
    ]

    for pat, repl in reps:
        text = re.sub(pat, repl, text)

    # Heading-like subsection numbering: leading 7. / 6. (with optional tab)
    # Only when it looks like a section number (digit after the first dot)
    text = re.sub(r"(^|\n)(7)(\.\d+)", r"\1§S8§\3", text)
    text = re.sub(r"(^|\n)(6)(\.\d+)", r"\1§S7§\3", text)
    # Also match mid-string patterns with tab after number used in this report: "6.1\t"
    text = re.sub(r"(?<!\d)7(\.\d[\d\.]*)(\t)", r"§S8§\1\2", text)
    text = re.sub(r"(?<!\d)6(\.\d[\d\.]*)(\t)", r"§S7§\1\2", text)
    # Patterns like "6.3.1\tText Input" already covered by above if tab present
    # Bare "6.3.1    Text" with spaces:
    text = re.sub(r"(?<!\d)7(\.\d[\d\.]*)(\s{2,})", r"§S8§\1\2", text)
    text = re.sub(r"(?<!\d)6(\.\d[\d\.]*)(\s{2,})", r"§S7§\1\2", text)

    # Un-tokenise
    token_map = {
        "§CH12§": "Chapter 12",
        "§CH11§": "Chapter 11",
        "§CH10§": "Chapter 10",
        "§CH9§": "Chapter 9",
        "§CH8§": "Chapter 8",
        "§CH7§": "Chapter 7",
        "§CHAPTER-12§": "CHAPTER - 12",
        "§CHAPTER-11§": "CHAPTER - 11",
        "§CHAPTER-10§": "CHAPTER - 10",
        "§CHAPTER-9§": "CHAPTER - 9",
        "§CHAPTER-8§": "CHAPTER - 8",
        "§CHAPTER-7§": "CHAPTER - 7",
        "§S8§": "8",
        "§S7§": "7",
        "§E8§": "8",
    }
    for k, v in token_map.items():
        text = text.replace(k, v)

    text = re.sub(r"§FIG8\.(\d+)§", r"Figure 8.\1", text)
    text = re.sub(r"§FIG7\.(\d+)§", r"Figure 7.\1", text)
    text = re.sub(r"§TAB8\.(\d+)§", r"Table 8.\1", text)
    text = re.sub(r"§TAB7\.(\d+)§", r"Table 7.\1", text)
    text = re.sub(r"§EQ8\.(\d+)§", r"Equation 8.\1", text)
    text = re.sub(r"§EQS8\.(\d+)§", r"Equations 8.\1", text)

    return text


def replace_paragraph_preserving_style(paragraph, new_text):
    """Replace all text in a paragraph while keeping first-run formatting if possible."""
    if paragraph.text == new_text:
        return
    # If no runs, just set
    if not paragraph.runs:
        set_paragraph_text(paragraph, new_text)
        return
    # Put all new text in first run; clear others
    first = paragraph.runs[0]
    first.text = new_text
    for run in paragraph.runs[1:]:
        run.text = ""


def apply_replacements_to_document(doc: Document):
    for p in doc.paragraphs:
        new = replace_in_text(p.text)
        if new != p.text:
            replace_paragraph_preserving_style(p, new)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    new = replace_in_text(p.text)
                    if new != p.text:
                        replace_paragraph_preserving_style(p, new)


def find_paragraph(doc, predicate):
    for i, p in enumerate(doc.paragraphs):
        if predicate(p.text.strip()):
            return i, p
    return None, None


def rebuild_literature_table(doc: Document):
    """Replace Table 2.1 with a richer comparison table."""
    # Locate by caption paragraph
    idx, caption = find_paragraph(
        doc, lambda t: t.startswith("Table 2.1") and "Foundational" in t
    )
    if caption is None:
        # fallback: find table whose header looks like Work | Contribution
        target = None
        for table in doc.tables:
            if not table.rows:
                continue
            hdr = " | ".join(c.text.strip() for c in table.rows[0].cells)
            if "Work" in hdr and "Contribution" in hdr:
                target = table
                break
        if target is None:
            raise RuntimeError("Could not find literature Table 2.1")
        # Insert new caption before table by finding first cell's parent — harder.
        # Instead mutate in place.
        table = target
    else:
        # The next table after caption should be the literature table.
        # Find table by matching old header content.
        table = None
        for t in doc.tables:
            hdr = " | ".join(c.text.strip() for c in t.rows[0].cells)
            if "Work" in hdr and ("Contribution" in hdr or "Relevance" in hdr):
                table = t
                break
        if table is None:
            raise RuntimeError("Literature table not found after caption")
        set_paragraph_text(
            caption,
            "Table 2.1 Comparative summary of the foundational works reviewed for the project",
            size=12,
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
        )

    rows_data = [
        [
            "Ref.",
            "Paper title and authors",
            "Methodology / model used",
            "Dataset used",
            "Key findings",
            "Limitations / research gap relevant to this project",
        ],
        [
            "[1]",
            "Maslach and Jackson (1981), Maslach Burnout Inventory",
            "Psychometric inventory defining burnout components",
            "Not specified in the source",
            "Burnout described as emotional exhaustion, depersonalisation and reduced personal accomplishment",
            "Provides a conceptual basis but does not analyse emotion trajectories from student text",
        ],
        [
            "[2]",
            "Schaufeli et al. (2002), burnout and engagement among university students",
            "Cross-national student burnout and engagement study",
            "Not specified in the source",
            "Establishes a student-specific framing of burnout and engagement",
            "Snapshot questionnaire measures; does not model temporal emotional drift from written text",
        ],
        [
            "[3]",
            "Kroenke et al. (2001), Patient Health Questionnaire (PHQ-9)",
            "Brief depression severity questionnaire validation",
            "Not specified in the source",
            "PHQ-9 is a validated brief measure of depression severity",
            "Useful as a possible reference instrument, but not an automated text-based risk estimator",
        ],
        [
            "[4]",
            "Ekman (1992), An Argument for Basic Emotions",
            "Categorical theory of basic emotions",
            "Not specified in the source",
            "Argues for a set of distinct basic emotions",
            "Categorical labels alone do not map directly to academic wellbeing dimensions used in this project",
        ],
        [
            "[5]",
            "Russell (1980), A Circumplex Model of Affect",
            "Dimensional circumplex model of affect",
            "Not specified in the source",
            "Describes emotion along continuous affective dimensions",
            "Does not provide a seven-dimensional academic-wellbeing representation or burnout-risk pipeline",
        ],
        [
            "[6]",
            "Vaswani et al. (2017), Attention Is All You Need",
            "Transformer architecture based on attention mechanisms",
            "Not specified in the source",
            "Introduced the Transformer architecture underlying modern language models",
            "Architectural foundation only; no emotion recognition or burnout application",
        ],
        [
            "[7]",
            "Devlin et al. (2019), BERT",
            "Bidirectional Transformer pre-training and fine-tuning",
            "Not specified in the source",
            "Established the pre-train and fine-tune paradigm for NLP tasks",
            "General language model method; not specialised for temporal academic burnout estimation",
        ],
        [
            "[8]",
            "Liu et al. (2019), RoBERTa: A Robustly Optimized BERT Pretraining Approach",
            "Optimised BERT-style pre-training (RoBERTa)",
            "Not specified in the source",
            "Presented RoBERTa as a robustly optimised pre-training approach",
            "Provides the model family used in the project, but not a complete wellness or drift framework",
        ],
        [
            "[9]",
            "Demszky et al. (2020), GoEmotions: A Dataset of Fine-Grained Emotions",
            "Fine-grained emotion annotation and classification resource",
            "GoEmotions: approximately 58,000 Reddit comments with 27 emotion categories and a neutral category",
            "Shows that fine-grained emotion classification is challenging because emotions are often subtle and overlapping",
            "Classifies individual texts; does not model longitudinal emotion drift or academic burnout risk",
        ],
        [
            "[10]",
            "Ribeiro et al. (2016), LIME",
            "Local Interpretable Model-agnostic Explanations",
            "Not specified in the source",
            "Explains individual classifier predictions using a local interpretable surrogate",
            "Explanation method only; does not estimate burnout risk or temporal emotional change",
        ],
        [
            "[11]",
            "Lundberg and Lee (2017), SHAP",
            "SHapley Additive exPlanations for feature attribution",
            "Not specified in the source",
            "Provides additive feature attributions for model predictions",
            "Supports explainability design, but is not itself a multimodal conversational wellness system",
        ],
    ]

    # Resize table to needed dimensions
    # Easiest: clear all rows and rebuild via XML by creating a fresh table after caption
    # and removing the old one.
    if caption is not None:
        # Build new table after caption
        new_tbl = insert_table_after(caption, len(rows_data), 6)
        # Remove old table
        table._tbl.getparent().remove(table._tbl)
        table = new_tbl
    else:
        # Mutate existing: ensure row/col count
        while len(table.rows) < len(rows_data):
            table.add_row()
        # Can't easily add columns; if wrong shape, rebuild after first body paragraph near table
        if len(table.columns) != 6:
            # Insert after paragraph containing "Table 2.1"
            idx2, cap2 = find_paragraph(doc, lambda t: "Table 2.1" in t)
            if cap2 is None:
                raise RuntimeError("Cannot rebuild literature table")
            new_tbl = insert_table_after(cap2, len(rows_data), 6)
            table._tbl.getparent().remove(table._tbl)
            table = new_tbl

    # Fill cells
    # Prefer preferred widths roughly: Ref 0.7", Title 1.8", Method 1.4", Dataset 1.3", Findings 1.4", Gap 1.6"
    widths = [Cm(1.4), Cm(3.2), Cm(2.8), Cm(2.6), Cm(2.8), Cm(3.2)]
    for r_i, row_vals in enumerate(rows_data):
        row = table.rows[r_i]
        for c_i, val in enumerate(row_vals):
            cell = row.cells[c_i]
            set_cell_text(cell, val, size=9, bold=(r_i == 0))
            if r_i == 0:
                shade_cell(cell, "D9E2F3")
            try:
                cell.width = widths[c_i]
            except Exception:
                pass

    # Remove extra rows if any
    while len(table.rows) > len(rows_data):
        tr = table.rows[-1]._tr
        tr.getparent().remove(tr)

    return table


def update_toc(doc: Document):
    """Rewrite TOC chapter lines for chapters 6+ and insert HW/SW entry."""
    # Find TOC region between "TABLE OF CONTENTS" and "LIST OF TABLES" or CHAPTER - 1 body
    start = None
    end = None
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip().upper()
        if t == "TABLE OF CONTENTS" or t.startswith("TABLE OF CONTENTS"):
            start = i
        if start is not None and i > start and (
            t.startswith("LIST OF TABLES") or t == "CHAPTER - 1" or t.startswith("CHAPTER - 1")
        ):
            end = i
            break
    if start is None or end is None:
        print("WARN: TOC region not found; skipping TOC rewrite")
        return

    # Build new TOC chapter block (page numbers left as placeholders where unknown)
    new_toc_lines = [
        "1 INTRODUCTION\t1",
        "1.1 General\t1",
        "1.2 Background and Motivation\t2",
        "1.3 Scope of the Project\t2",
        "1.4 Implementation Status\t3",
        "1.5 Organisation of the Report\t4",
        "2 LITERATURE REVIEW\t4",
        "2.1 General\t4",
        "2.2 Academic Burnout and its Measurement\t5",
        "2.3 Categorical and Dimensional Views of Emotion\t5",
        "2.4 Transformer-Based Emotion Recognition\t6",
        "2.5 Explainable Artificial Intelligence\t7",
        "2.6 Summary of the Foundational Works\t7",
        "2.7 Research Gap\t8",
        "3 PROBLEM IDENTIFICATION\t9",
        "3.1 General\t9",
        "3.2 Problem Statement\t9",
        "3.3 Limitations of Current Practice\t9",
        "3.4 Challenges\t10",
        "4 OBJECTIVE\t10",
        "4.1 General\t10",
        "4.2 Main Objective\t10",
        "4.3 Specific Objectives\t11",
        "4.4 Scope and Boundaries\t11",
        "5 PROBLEM SOLUTION\t12",
        "5.1 General\t12",
        "5.2 Overview of the Proposed Solution\t12",
        "5.3 Seven-Dimensional Emotional Representation\t12",
        "5.4 Temporal Emotion Drift Analysis\t14",
        "5.5 Academic Burnout-Risk Estimation\t15",
        "5.6 Explainability\t16",
        "5.7 Wellness Recommendations\t16",
        "5.8 Ethical and Privacy Considerations\t16",
        "6 HARDWARE / SOFTWARE REQUIREMENTS\t17",
        "6.1 Hardware Requirements\t17",
        "6.2 Software Requirements\t17",
        "6.3 Programming Language\t18",
        "6.4 Tools and Libraries Used\t18",
        "7 BLOCK DIAGRAM\t19",
        "7.1 General\t19",
        "7.2 Overall Block Diagram\t19",
        "7.3 Description of the Blocks\t20",
        "7.4 Explanation and Recommendation Flow\t22",
        "7.5 Project Modules\t22",
        "8 METHODOLOGY\t23",
        "8.1 General\t23",
        "8.2 Overall Methodology\t23",
        "8.3 Data Collection, Datasets and Pre-processing\t24",
        "8.4 Emotion Classification Using RoBERTa-Large\t25",
        "8.5 Evaluation Metrics\t26",
        "8.6 Intermediate Results\t27",
        "8.7 Previously Reported Results\t27",
        "8.8 Seven-Dimensional Vector Model, Drift and Risk Estimation\t29",
        "8.9 Validation Plan (Proposed)\t29",
        "8.10 Pending Work and Items Requiring Verification\t30",
        "9 CONCLUSION\t31",
        "9.1 General\t31",
        "9.2 Summary\t31",
        "9.3 Limitations\t31",
        "9.4 Future Work\t32",
        "10 APPENDICES\t32",
        "11 SDG MAPPING\t34",
        "12 REFERENCES\t35",
    ]

    # Identify existing TOC numbered chapter lines to replace
    toc_paras = []
    for i in range(start + 1, end):
        t = doc.paragraphs[i].text.strip()
        if re.match(r"^\d+(\.\d+)*\s+\S+", t) or re.match(r"^\d+\t", t) or re.match(r"^\d+\s+[A-Z]", t):
            toc_paras.append(doc.paragraphs[i])

    # Also keep ACKNOWLEDGEMENT / ABSTRACT lines — do not touch those
    chapter_toc = []
    for p in toc_paras:
        t = p.text.strip()
        if re.match(r"^(ACKNOWLEDGEMENT|ABSTRACT|LIST OF)", t, re.I):
            continue
        if re.match(r"^\d+", t):
            chapter_toc.append(p)

    if not chapter_toc:
        print("WARN: no chapter TOC paras found")
        return

    # Replace existing chapter TOC paras with new lines; add/remove as needed
    first = chapter_toc[0]
    # Clear all chapter_toc texts first
    for p in chapter_toc:
        clear_paragraph(p)

    # Fill min(len) 
    for i, line in enumerate(new_toc_lines):
        if i < len(chapter_toc):
            set_paragraph_text(chapter_toc[i], line, size=14)
        else:
            # insert after last filled
            last = chapter_toc[-1] if i == len(chapter_toc) else None
            # Always insert after the previous paragraph we set
            if i == len(chapter_toc):
                prev = chapter_toc[-1]
            else:
                # find the paragraph we just created — track via chain
                prev = chapter_toc[-1]
            # Better: insert sequentially after the last chapter_toc para, extending list
            prev = chapter_toc[-1]
            np = insert_paragraph_after(prev, line, size=14)
            chapter_toc.append(np)

    # If extra old paras remain beyond new length, blank them
    if len(chapter_toc) > len(new_toc_lines):
        for p in chapter_toc[len(new_toc_lines):]:
            clear_paragraph(p)


def update_list_of_tables(doc: Document):
    idx, _ = find_paragraph(doc, lambda t: t.upper().startswith("LIST OF TABLES"))
    if idx is None:
        return
    # Find the list table (table with Table No. header)
    for table in doc.tables:
        hdr = " | ".join(c.text.strip() for c in table.rows[0].cells)
        if "Table No" in hdr or "Table No." in hdr:
            rows = [
                ("Table No.", "Title", "Page No."),
                ("1.1", "Implementation status of the project components", "3"),
                ("2.1", "Comparative summary of the foundational works reviewed for the project", "7"),
                ("5.1", "Dimensions of the emotional representation", "13"),
                ("6.1", "Hardware requirements (to be confirmed)", "17"),
                ("6.2", "Software requirements and tools used in the project", "18"),
                ("7.1", "Inputs and outputs of the blocks of the project", "20"),
                ("8.1", "Training configuration of the emotion classifier", "26"),
                ("8.2", "Intermediate emotion-classification results previously reported", "27"),
                ("8.3", "Intermediate results of the 7D Emotional Vector model previously reported", "28"),
                ("8.4", "Pending work and items requiring verification", "30"),
                ("A1.1", "Proposed data record schema for temporal analysis", "32"),
            ]
            # rebuild
            while len(table.rows) > 1:
                table.rows[-1]._tr.getparent().remove(table.rows[-1]._tr)
            # ensure header
            for c_i, val in enumerate(rows[0]):
                set_cell_text(table.rows[0].cells[c_i], val, size=11, bold=True)
                shade_cell(table.rows[0].cells[c_i], "D9E2F3")
            for r in rows[1:]:
                row = table.add_row()
                for c_i, val in enumerate(r):
                    set_cell_text(row.cells[c_i], val, size=11)
            return


def update_list_of_figures(doc: Document):
    for table in doc.tables:
        hdr = " | ".join(c.text.strip() for c in table.rows[0].cells)
        if "Figure No" in hdr or "Figure No." in hdr:
            rows = [
                ("Figure No.", "Title", "Page No."),
                ("5.1", "Seven-dimensional emotional representation of the project", "13"),
                ("5.2", "Schematic of temporal emotion drift computation for one dimension", "15"),
                ("7.1", "Overall block diagram of the project", "19"),
                ("7.2", "Explanation and recommendation flow of the project", "22"),
                ("8.1", "Overall methodology of the project", "23"),
                ("8.2", "Emotion classification pipeline using RoBERTa-Large", "25"),
            ]
            while len(table.rows) > 1:
                table.rows[-1]._tr.getparent().remove(table.rows[-1]._tr)
            for c_i, val in enumerate(rows[0]):
                set_cell_text(table.rows[0].cells[c_i], val, size=11, bold=True)
                shade_cell(table.rows[0].cells[c_i], "D9E2F3")
            for r in rows[1:]:
                row = table.add_row()
                for c_i, val in enumerate(r):
                    set_cell_text(row.cells[c_i], val, size=11)
            return


def insert_hardware_software_chapter(doc: Document):
    """Insert Chapter 6 HW/SW immediately before CHAPTER - 7 BLOCK DIAGRAM."""
    # After renumbering, block diagram chapter is CHAPTER - 7
    idx, ch = find_paragraph(doc, lambda t: t.replace(" ", "") in ("CHAPTER-7", "CHAPTER–7") or t.strip() == "CHAPTER - 7")
    if ch is None:
        # Maybe still CHAPTER - 6 if renumber not applied yet — caller should renumber first
        idx, ch = find_paragraph(doc, lambda t: t.strip() == "CHAPTER - 6")
        # But if CHAPTER - 6 is HW we already inserted, look for BLOCK DIAGRAM title
    # Prefer: paragraph whose text is BLOCK DIAGRAM and previous is CHAPTER - 7
    idx_bd, bd = find_paragraph(doc, lambda t: t.strip().upper() == "BLOCK DIAGRAM")
    if bd is None:
        raise RuntimeError("BLOCK DIAGRAM heading not found")

    # Find CHAPTER heading immediately before BLOCK DIAGRAM
    ch_para = None
    for j in range(idx_bd - 1, max(-1, idx_bd - 5), -1):
        if "CHAPTER" in doc.paragraphs[j].text.upper():
            ch_para = doc.paragraphs[j]
            break
    if ch_para is None:
        ch_para = bd

    # Insert HW chapter before ch_para
    anchor = ch_para
    blocks = [
        ("CHAPTER - 6", True, WD_ALIGN_PARAGRAPH.CENTER),
        ("HARDWARE / SOFTWARE REQUIREMENTS", True, WD_ALIGN_PARAGRAPH.CENTER),
        ("6.1\tHARDWARE REQUIREMENTS", True, None),
        (
            "The emotion-aware conversational agent is developed and evaluated on a general-purpose computing environment capable of running Python-based natural language processing and machine-learning workflows. Large transformer fine-tuning experiments described in this report were additionally supported through a hosted notebook environment when local compute resources were insufficient. The exact processor model, system memory, storage capacity and graphics configuration of the machine used for the final implementation were not fixed in the editable report source and are therefore marked for author confirmation rather than invented.",
            False,
            None,
        ),
        ("Table 6.1 Hardware requirements (to be confirmed)", True, WD_ALIGN_PARAGRAPH.CENTER),
    ]

    # Insert in reverse order before anchor so final order is correct
    # Actually insert_paragraph_before repeatedly with reverse content
    # Better: insert sequentially using addprevious in reverse
    created = []
    for text, bold, align in reversed(blocks):
        p = insert_paragraph_before(anchor, text, size=14, bold=bold, align=align)
        created.append(p)
    created.reverse()

    # Insert hardware table after the Table 6.1 caption (last of created)
    caption = created[-1]
    hw_table = insert_table_after(caption, 5, 3)
    hw_rows = [
        ("S. No.", "Component", "Specification"),
        ("1", "Processor", f"{PLACEHOLDER_MARK} (multi-core CPU suitable for Python ML workloads)"),
        ("2", "Memory (RAM)", f"{PLACEHOLDER_MARK}"),
        ("3", "Storage", f"{PLACEHOLDER_MARK}"),
        ("4", "Accelerator / hosted compute", "Hosted notebook GPU used when local resources were insufficient for large transformer training; exact GPU type not specified in the report source"),
    ]
    for r_i, vals in enumerate(hw_rows):
        for c_i, val in enumerate(vals):
            set_cell_text(hw_table.rows[r_i].cells[c_i], val, size=10, bold=(r_i == 0))
            if r_i == 0:
                shade_cell(hw_table.rows[r_i].cells[c_i], "D9E2F3")

    # Continue inserting remaining sections after hw_table by finding caption's next and inserting after table
    # Get a paragraph after table: create one after table XML
    after_tbl = OxmlElement("w:p")
    hw_table._tbl.addnext(after_tbl)
    cursor = Paragraph(after_tbl, caption._parent)
    set_paragraph_text(
        cursor,
        "6.2\tSOFTWARE REQUIREMENTS",
        size=14,
        bold=True,
    )

    soft_paras = [
        (
            "The software environment required by the project comprises an operating system with Python support, a hosted notebook environment for GPU-enabled experiments where needed, and machine-learning libraries for dataset handling, transformer fine-tuning, evaluation and the proposed drift and risk components. Exact installed package versions should be captured from the final runtime environment for reproducibility and are marked for confirmation where not already stated in the project records.",
            False,
        ),
        ("Table 6.2 Software requirements and tools used in the project", True),
    ]
    for text, bold in soft_paras:
        cursor = insert_paragraph_after(cursor, text, size=14 if not bold else 12, bold=bold,
                                        align=WD_ALIGN_PARAGRAPH.CENTER if bold and text.startswith("Table") else None)
        if bold and text.startswith("Table"):
            # keep heading size 12 bold centered already
            pass

    # Find the table caption we just made
    # cursor currently on Table 6.2 caption
    sw_table = insert_table_after(cursor, 8, 3)
    sw_rows = [
        ("S. No.", "Software / component", "Purpose in the project"),
        ("1", "Python", "Dataset preparation, text preprocessing, model fine-tuning, evaluation and implementation of proposed analytical components"),
        ("2", "Google Colab (hosted notebook)", "GPU-enabled experiments when local compute is insufficient for large transformer training"),
        ("3", "Hugging Face Transformers", "Loading, fine-tuning and inference with the RoBERTa-based emotion model"),
        ("4", "Hugging Face Datasets", "Dataset handling for model training workflows"),
        ("5", "PyTorch", "Neural network training and inference backend"),
        ("6", "pandas and NumPy", "Data processing and numerical operations"),
        ("7", "scikit-learn", "Data splitting and calculation of evaluation metrics such as accuracy and F1-score"),
    ]
    for r_i, vals in enumerate(sw_rows):
        for c_i, val in enumerate(vals):
            set_cell_text(sw_table.rows[r_i].cells[c_i], val, size=10, bold=(r_i == 0))
            if r_i == 0:
                shade_cell(sw_table.rows[r_i].cells[c_i], "D9E2F3")

    after_sw = OxmlElement("w:p")
    sw_table._tbl.addnext(after_sw)
    cursor = Paragraph(after_sw, caption._parent)
    set_paragraph_text(cursor, "6.3\tPROGRAMMING LANGUAGE", size=14, bold=True)
    cursor = insert_paragraph_after(
        cursor,
        "Python is used as the principal programming language for the project. It supports dataset preparation, text preprocessing, fine-tuning of the RoBERTa-based emotion model, computation of evaluation metrics, and the implementation of the proposed seven-dimensional representation, temporal emotion-drift analysis, burnout-risk estimation, explainability and wellness-recommendation components described in this report. The exact Python minor version used in the final deployment environment is "
        + PLACEHOLDER_MARK
        + ".",
        size=14,
    )
    cursor = insert_paragraph_after(cursor, "6.4\tTOOLS AND LIBRARIES USED", size=14, bold=True)
    cursor = insert_paragraph_after(
        cursor,
        "The tools and libraries used in the reported workflow are those required to prepare text data, fine-tune and evaluate the transformer-based emotion models, and organise experimental runs. Hugging Face Transformers and Datasets are used for model and dataset handling; PyTorch provides the training backend; pandas and NumPy support data processing; and scikit-learn supports splitting and metric computation. Google Colab is used as a hosted computation environment for demanding training runs. Any additional application frameworks, databases or front-end libraries used in a deployed conversational interface should be listed only after confirmation from the final implementation records and are not invented here.",
        size=14,
    )
    # blank spacer
    insert_paragraph_after(cursor, "", size=14)


def insert_project_modules_section(doc: Document):
    """Add 7.5 Project Modules after explanation/recommendation flow section."""
    idx, fig = find_paragraph(
        doc, lambda t: t.startswith("Figure 7.2") and "Explanation" in t
    )
    if fig is None:
        idx, fig = find_paragraph(
            doc, lambda t: "Explanation and recommendation flow of the project" in t
        )
    if fig is None:
        raise RuntimeError("Could not locate end of block-diagram chapter for modules section")

    cursor = fig
    cursor = insert_paragraph_after(cursor, "7.5\tPROJECT MODULES", size=14, bold=True)
    modules_text = [
        "The project is organised into coherent modules that correspond to the blocks described in this chapter. Each module has a defined purpose, input and output, and a role in the overall emotion-aware conversational pipeline. Only modules supported by the present report are described; no additional features are introduced.",
        "The text input module receives student-written text together with a timestamp. Its purpose is to provide the raw observational unit for analysis. The pre-processing module converts raw text into cleaned and tokenised sequences suitable for the language model. The emotion classification module applies the fine-tuned RoBERTa-Large classifier and outputs class probabilities for each text entry; this module belongs to the previously reported part of the system.",
        "The seven-dimensional emotional vector module converts each analysed entry into scores on stress, anxiety, depressive affect, positive affect, cognitive clarity, social connectedness and motivation. The temporal drift analyser then consumes the sequence of dimension scores and computes window means and drifts, thereby capturing change over time rather than a single snapshot. The burnout-risk estimator combines those levels and drifts into a risk estimate and risk level according to the proposed formulation in Chapter 5.",
        "The explainability module produces token-level attributions for classifier decisions and factor-level contributions for the risk estimate, so that students and counsellors can inspect the evidence behind an output. Finally, the wellness recommendation engine links the risk level and contributing dimensions to supportive suggestions and, when risk is high, to a counselling referral prompt. Together, these modules implement the progression from text observation to explainable wellness support that defines the project.",
    ]
    for t in modules_text:
        cursor = insert_paragraph_after(cursor, t, size=14)


def update_dataset_section(doc: Document):
    """Replace placeholder dataset paragraph(s) under methodology data-collection section."""
    idx, head = find_paragraph(
        doc,
        lambda t: "DATA COLLECTION" in t.upper()
        and ("PRE-PROCESSING" in t.upper() or "PREPROCESSING" in t.upper()),
    )
    if head is None:
        raise RuntimeError("Dataset section heading not found")

    # Rename heading
    set_paragraph_text(
        head,
        "8.3\tDATA COLLECTION, DATASETS AND PRE-PROCESSING",
        size=14,
        bold=True,
    )

    # The next non-empty paragraphs are the placeholders to replace.
    # Find following content until next 8.4 heading.
    # Replace first placeholder paragraph; keep longitudinal paragraph but refine.
    paras_after = []
    for j in range(idx + 1, min(idx + 8, len(doc.paragraphs))):
        t = doc.paragraphs[j].text.strip()
        if re.match(r"^8\.4\b", t) or t.upper().startswith("8.4"):
            break
        paras_after.append(doc.paragraphs[j])

    dataset_paras = [
        "The text-based emotion modelling work of this project is grounded in publicly documented emotion resources and in the seven-class emotion classification setting reported for the RoBERTa-Large classifier. In the literature reviewed in Chapter 2, Demszky et al. (2020) describe GoEmotions as a dataset of approximately 58,000 Reddit comments annotated with 27 emotion categories and a neutral category. That resource is the principal reference corpus cited in this report for fine-grained emotion recognition and for understanding why emotion labels can be subtle and overlapping.",
        "Within the project pipeline, categorical emotion recognition and the seven-dimensional emotional representation are linked to the conversational agent as successive analytical stages. Emotion-class probabilities obtained from the classifier provide an interpretable categorical view of each student text entry, while the 7D Emotional Vector model produces continuous scores on stress, anxiety, depressive affect, positive affect, cognitive clarity, social connectedness and motivation. Those scores become the inputs to the proposed temporal drift analysis and burnout-risk estimation stages. In this way, dataset-supported emotion modelling is not an isolated classification exercise; it supplies the measurements from which longitudinal academic-wellness indicators are derived.",
        "Pre-processing for classification prepares student-written or corpus text for the language model and includes cleaning and tokenisation, as stated in the block-diagram description. The detailed list of cleaning operations used in the previously reported training run, the final class names of the seven emotion classes, the class distribution, and the exact train, validation and test split ratios were not fully fixed in the editable report source at the time of this revision. These items remain marked for confirmation from the project evaluation records rather than being invented.",
        "Table 8.1 summarises the training configuration fields. Confirmed values from the report are retained; unconfirmed fields continue to show the need for author verification.",
        "For the proposed temporal analysis, a longitudinal collection of text entries from consenting students, each with a timestamp, is additionally required. Whether such data will be collected, its institutional source, and the ethical approval obtained must be confirmed before that stage is treated as implemented.",
    ]

    # Overwrite existing following paragraphs where possible; insert extras if needed
    # Skip empty paragraphs
    content_paras = [p for p in paras_after if p.text.strip()]
    # Avoid overwriting "Table 8.1..." captions later — stop before emotion classification heading already handled

    # Replace up to available content paras; insert remaining before 8.4
    # Find 8.4 heading
    idx4, h4 = find_paragraph(
        doc, lambda t: t.startswith("8.4") and "EMOTION" in t.upper()
    )
    if h4 is None:
        idx4, h4 = find_paragraph(
            doc, lambda t: "EMOTION CLASSIFICATION USING" in t.upper()
        )

    # Clear/replace the old insert-placeholder and longitudinal paragraphs
    for p in content_paras:
        # Don't wipe table captions
        if p.text.strip().startswith("Table"):
            continue
        clear_paragraph(p)

    # Fill first N content paras
    fillable = [p for p in content_paras if not p.text.strip().startswith("Table")]
    cursor = head
    for i, text in enumerate(dataset_paras):
        if i < len(fillable):
            set_paragraph_text(fillable[i], text, size=14)
            cursor = fillable[i]
        else:
            # insert before 8.4
            if h4 is not None:
                cursor = insert_paragraph_before(h4, text, size=14)
            else:
                cursor = insert_paragraph_after(cursor, text, size=14)


def insert_intermediate_results(doc: Document):
    """Insert Intermediate Results subsection before Previously Reported Results."""
    idx, head = find_paragraph(
        doc, lambda t: "PREVIOUSLY REPORTED RESULTS" in t.upper()
    )
    if head is None:
        raise RuntimeError("Previously reported results heading not found")

    # Ensure heading number is 8.7 after renumber+manual adjust
    # After automatic renumber, old 7.6 becomes 8.6. We want Intermediate as 8.6 and Previously as 8.7.
    insert_paragraph_before(head, "8.6\tINTERMEDIATE RESULTS", size=14, bold=True)
    # Now shift the previously-reported heading number if needed
    ht = head.text.strip()
    if ht.startswith("8.6"):
        set_paragraph_text(head, "8.7\tPREVIOUSLY REPORTED RESULTS", size=14, bold=True)
    elif not ht.startswith("8.7"):
        # keep whatever number but ensure title
        set_paragraph_text(head, re.sub(r"^\d+(\.\d+)*", "8.7", ht) if re.match(r"^\d", ht) else "8.7\tPREVIOUSLY REPORTED RESULTS", size=14, bold=True)

    intro = (
        "Intermediate results in this project refer to the outcomes of the completed modelling stages that precede the proposed longitudinal drift analysis, calibrated burnout-risk estimation, explainability review and counsellor-facing recommendation evaluation. They are distinct from final system-level evaluation of the complete conversational agent. The intermediate evidence currently available in this report consists of the previously reported seven-class emotion-classification metrics and the previously reported regression-style metrics of the 7D Emotional Vector model."
    )
    p1 = insert_paragraph_before(head, intro, size=14)
    p2 = insert_paragraph_before(
        head,
        "For emotion classification, the intermediate results previously reported in this document are an accuracy of 65.13%, a macro F1-score of 60.78% and a weighted F1-score of 65.31%. These figures characterise categorical recognition performance at the text-entry level. They should be read together with the later discussion that the macro F1-score being lower than the weighted F1-score is consistent with weaker performance on less frequent classes, pending a full per-class confusion-matrix analysis.",
        size=14,
    )
    p3 = insert_paragraph_before(
        head,
        "For the seven-dimensional emotional representation, the intermediate results previously reported are a tolerance accuracy of 89.18% at a threshold of ±0.15, an RMSE of 0.0944 and an R² score of 0.5098. Tolerance accuracy here is a regression agreement measure and must not be interpreted as classification accuracy or compared directly with the 65.13% emotion-classification accuracy. The R² value indicates that a substantial fraction of target variance remains unexplained and therefore motivates further model improvement and verification against evaluation logs.",
        size=14,
    )
    insert_paragraph_before(
        head,
        "No additional experimental graphs, screenshots or metric values beyond those already recorded in this report are introduced in this subsection. Final evaluation of the end-to-end agent, including longitudinal risk estimation and counsellor review, remains part of the proposed validation plan.",
        size=14,
    )


def renumber_remaining_methodology_subsections(doc: Document):
    """After inserting 8.6 Intermediate Results, bump old 8.7+ if collision occurred."""
    # Expected mapping after auto renumber of old 7.x -> 8.x:
    # 8.1 General ... 8.5 Metrics, (new 8.6 Intermediate), old 8.6 Prev -> 8.7,
    # old 8.7 vector -> 8.8, old 8.8 validation -> 8.9, old 8.9 pending -> 8.10
    mapping = [
        ("8.7\tSEVEN-DIMENSIONAL", "8.8\tSEVEN-DIMENSIONAL"),
        ("8.7 SEVEN-DIMENSIONAL", "8.8 SEVEN-DIMENSIONAL"),
        ("8.7.1", "8.8.1"),
        ("8.7.2", "8.8.2"),
        ("8.7.3", "8.8.3"),
        ("8.8\tVALIDATION", "8.9\tVALIDATION"),
        ("8.8 VALIDATION", "8.9 VALIDATION"),
        ("8.9\tPENDING", "8.10\tPENDING"),
        ("8.9 PENDING", "8.10 PENDING"),
        ("Table 8.4", "Table 8.4"),  # pending table stays 8.4 if previously 7.4 -> 8.4
    ]
    # Careful: if previously reported was renamed to 8.7, then former 8.7 vector may still be 8.7
    # Find headings
    for p in doc.paragraphs:
        t = p.text.strip()
        if "SEVEN-DIMENSIONAL VECTOR MODEL" in t.upper() and t.startswith("8.7"):
            replace_paragraph_preserving_style(p, t.replace("8.7", "8.8", 1))
        elif t.startswith("8.7.1") or t.startswith("8.7.2") or t.startswith("8.7.3"):
            replace_paragraph_preserving_style(p, t.replace("8.7.", "8.8.", 1))
        elif "VALIDATION PLAN" in t.upper() and t.startswith("8.8"):
            replace_paragraph_preserving_style(p, t.replace("8.8", "8.9", 1))
        elif "PENDING WORK" in t.upper() and t.startswith("8.9"):
            replace_paragraph_preserving_style(p, t.replace("8.9", "8.10", 1))
        elif t.startswith("Table 8.4") and "Pending" in t:
            pass


def update_organisation_and_status_paragraphs(doc: Document):
    idx, p = find_paragraph(doc, lambda t: t.startswith("The remaining chapters are organised"))
    if p:
        set_paragraph_text(
            p,
            "The remaining chapters are organised as follows. Chapter 2 reviews the literature on burnout, emotion representation, transformer-based emotion recognition and explainability. Chapter 3 identifies the problem addressed by the project, and Chapter 4 states the objectives. Chapter 5 presents the proposed solution. Chapter 6 states the hardware and software requirements of the project. Chapter 7 presents the block diagram and project modules. Chapter 8 describes the methodology, datasets, intermediate results, previously reported evaluation figures and the pending work. Chapter 9 concludes the report and outlines future work. The appendices, the mapping of the project to the Sustainable Development Goals (SDG) and the list of references follow the last chapter.",
            size=14,
        )
    idx, p = find_paragraph(doc, lambda t: "presented in Chapter" in t and "previously reported" in t)
    if p:
        new = replace_in_text(p.text)
        # After global replace Chapter 7->8 already; ensure wording
        if "Chapter 8" not in new and "Chapter 7" in p.text:
            new = p.text.replace("Chapter 7", "Chapter 8")
        replace_paragraph_preserving_style(p, new if new != p.text else p.text.replace("Chapter 7", "Chapter 8"))


def update_appendices_sdg_refs_headings(doc: Document):
    # Ensure APPENDICES / SDG / REFERENCES carry chapter numbers consistent with TOC
    for p in doc.paragraphs:
        t = p.text.strip()
        up = t.upper()
        if up == "APPENDICES" or up.startswith("APPENDICES"):
            # May already be under CHAPTER - 10
            pass
        if up == "SUSTAINABLE DEVELOPMENT GOALS MAPPING":
            pass
        if up == "REFERENCES":
            pass

    # If there is a bare APPENDICES without CHAPTER heading nearby, leave content
    # Ensure CHAPTER - 10/11/12 titles exist
    idx, ap = find_paragraph(doc, lambda t: t.strip().upper() == "APPENDICES")
    if ap is not None:
        # Look back for CHAPTER
        has_ch = False
        for j in range(idx - 1, max(-1, idx - 4), -1):
            if "CHAPTER" in doc.paragraphs[j].text.upper():
                has_ch = True
                set_paragraph_text(doc.paragraphs[j], "CHAPTER - 10", size=14, bold=True,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
                break
        if not has_ch:
            insert_paragraph_before(ap, "CHAPTER - 10", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    idx, sdg = find_paragraph(doc, lambda t: "SUSTAINABLE DEVELOPMENT GOALS MAPPING" in t.upper())
    if sdg is not None:
        has_ch = False
        for j in range(idx - 1, max(-1, idx - 4), -1):
            if "CHAPTER" in doc.paragraphs[j].text.upper():
                has_ch = True
                set_paragraph_text(doc.paragraphs[j], "CHAPTER - 11", size=14, bold=True,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
                break
        if not has_ch:
            insert_paragraph_before(sdg, "CHAPTER - 11", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    idx, refs = find_paragraph(doc, lambda t: t.strip().upper() == "REFERENCES")
    if refs is not None:
        has_ch = False
        for j in range(idx - 1, max(-1, idx - 4), -1):
            if "CHAPTER" in doc.paragraphs[j].text.upper():
                has_ch = True
                set_paragraph_text(doc.paragraphs[j], "CHAPTER - 12", size=14, bold=True,
                                   align=WD_ALIGN_PARAGRAPH.CENTER)
                break
        if not has_ch:
            insert_paragraph_before(refs, "CHAPTER - 12", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)


def fix_toc_leading_chapter_lines(doc: Document):
    """Fix simple TOC lines that still say '6 BLOCK DIAGRAM' etc. after partial updates."""
    replacements = {
        r"^6\s+BLOCK DIAGRAM": "7 BLOCK DIAGRAM",
        r"^7\s+METHODOLOGY": "8 METHODOLOGY",
        r"^8\s+CONCLUSION": "9 CONCLUSION",
        r"^9\s+APPENDICES": "10 APPENDICES",
        r"^10\s+SDG": "11 SDG",
        r"^11\s+REFERENCES": "12 REFERENCES",
    }
    for p in doc.paragraphs:
        t = p.text.strip()
        for pat, repl in replacements.items():
            if re.match(pat, t, re.I):
                # Only touch early TOC area-ish short lines
                if len(t) < 80:
                    replace_paragraph_preserving_style(p, re.sub(pat, repl, t, flags=re.I))


def add_review_checklist(doc: Document):
    """Append a short author checklist at the very end."""
    last = doc.paragraphs[-1]
    cursor = insert_paragraph_after(last, "", size=14)
    cursor = insert_paragraph_after(
        cursor,
        "AUTHOR CONFIRMATION CHECKLIST (remove before final print)",
        size=12,
        bold=True,
    )
    items = [
        f"1. Confirm exact hardware specifications in Table 6.1 ({PLACEHOLDER_MARK} fields).",
        "2. Confirm Python minor version and exact library versions for reproducibility.",
        "3. Confirm emotion-class names, class distribution, and train/validation/test split for Table 8.1.",
        "4. Re-verify the intermediate metrics (65.13% accuracy; 60.78% macro F1; 65.31% weighted F1; 89.18% 7D tolerance accuracy; RMSE 0.0944; R² 0.5098) against evaluation logs.",
        "5. Insert base-paper / certificate appendix materials only when authentic supporting files are available.",
        "6. Update page numbers in the Table of Contents after final pagination in Microsoft Word (Select TOC → Update Field).",
    ]
    for it in items:
        cursor = insert_paragraph_after(cursor, it, size=12)


def main():
    if not SRC.exists():
        raise SystemExit(f"Source not found: {SRC}")

    shutil.copy2(SRC, OUT_WORKSPACE)
    doc = Document(str(OUT_WORKSPACE))

    print("1) Renumbering chapters 6+ to 7+ ...")
    apply_replacements_to_document(doc)

    print("2) Inserting Hardware/Software chapter ...")
    insert_hardware_software_chapter(doc)

    print("3) Rebuilding literature comparison table ...")
    rebuild_literature_table(doc)

    print("4) Updating dataset section ...")
    update_dataset_section(doc)

    print("5) Inserting intermediate results ...")
    insert_intermediate_results(doc)
    renumber_remaining_methodology_subsections(doc)

    print("6) Inserting project modules ...")
    insert_project_modules_section(doc)

    print("7) Updating organisation paragraphs, TOC and lists ...")
    update_organisation_and_status_paragraphs(doc)
    update_appendices_sdg_refs_headings(doc)
    update_toc(doc)
    update_list_of_tables(doc)
    update_list_of_figures(doc)
    fix_toc_leading_chapter_lines(doc)

    print("8) Adding author confirmation checklist ...")
    add_review_checklist(doc)

    doc.save(str(OUT_WORKSPACE))
    shutil.copy2(OUT_WORKSPACE, OUT_DOWNLOADS)
    print("Saved:", OUT_WORKSPACE)
    print("Saved:", OUT_DOWNLOADS)


if __name__ == "__main__":
    main()
