# -*- coding: utf-8 -*-
"""
Careful rebuild of the updated Phase-I report from the original editable Word file.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt
from docx.text.paragraph import Paragraph

SRC = Path(r"C:\Users\ADMIN\Downloads\A_Multimodal_Report_with_Sir_Appendix_Changes (1).docx")
OUT_WORKSPACE = Path(r"E:\CapeStone\A_Multimodal_Emotion_Aware_Conversational_Agent_UPDATED.docx")
OUT_DOWNLOADS = Path(r"C:\Users\ADMIN\Downloads\A_Multimodal_Emotion_Aware_Conversational_Agent_UPDATED.docx")
PLACEHOLDER = "[TO BE CONFIRMED BY AUTHOR]"


def set_run_font(run, size=14, bold=False, italic=False, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def clear_paragraph(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag.endswith("}r") or child.tag.endswith("}hyperlink"):
            p.remove(child)


def set_paragraph_text(paragraph, text, size=14, bold=False, italic=False, align=None, line_spacing=1.5):
    clear_paragraph(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    pf = paragraph.paragraph_format
    pf.space_after = Pt(6)
    pf.space_before = Pt(0)
    pf.line_spacing = line_spacing
    if align is not None:
        paragraph.alignment = align


def insert_paragraph_before(paragraph, text="", size=14, bold=False, italic=False, align=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addprevious(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        set_paragraph_text(new_para, text, size=size, bold=bold, italic=italic, align=align)
    else:
        set_paragraph_text(new_para, "", size=size)
    return new_para


def insert_paragraph_after(paragraph, text="", size=14, bold=False, italic=False, align=None):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        set_paragraph_text(new_para, text, size=size, bold=bold, italic=italic, align=align)
    else:
        set_paragraph_text(new_para, "", size=size)
    return new_para


def insert_table_after(paragraph, rows, cols):
    tbl = paragraph._parent.add_table(rows, cols, width=Inches(6.5))
    tbl._tbl.getparent().remove(tbl._tbl)
    paragraph._p.addnext(tbl._tbl)
    return tbl


def set_cell_text(cell, text, size=9, bold=False):
    for p in cell.paragraphs:
        clear_paragraph(p)
    p = cell.paragraphs[0]
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), "40")
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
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


def body_start_index(doc):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip() == "CHAPTER - 1":
            return i
    return 0


def find_in_body(doc, predicate):
    start = body_start_index(doc)
    for i in range(start, len(doc.paragraphs)):
        if predicate(doc.paragraphs[i].text.strip()):
            return i, doc.paragraphs[i]
    return None, None


def replace_paragraph_preserving_style(paragraph, new_text):
    if paragraph.text == new_text:
        return
    if not paragraph.runs:
        set_paragraph_text(paragraph, new_text)
        return
    paragraph.runs[0].text = new_text
    for run in paragraph.runs[1:]:
        run.text = ""


def replace_in_text(text: str) -> str:
    if not text:
        return text

    # Protect already-correct new Chapter 6 HW content if re-run (not expected)
    reps = [
        (r"\bChapter 11\b", "§CH12§"),
        (r"\bChapter 10\b", "§CH11§"),
        (r"\bChapter 9\b", "§CH10§"),
        (r"\bChapter 8\b", "§CH9§"),
        (r"\bChapter 7\b", "§CH8§"),
        (r"\bChapter 6\b", "§CH7§"),
        (r"\bCHAPTER\s*-\s*11\b", "§CHAPTER-12§"),
        (r"\bCHAPTER\s*-\s*10\b", "§CHAPTER-11§"),
        (r"\bCHAPTER\s*-\s*9\b", "§CHAPTER-10§"),
        (r"\bCHAPTER\s*-\s*8\b", "§CHAPTER-9§"),
        (r"\bCHAPTER\s*-\s*7\b", "§CHAPTER-8§"),
        (r"\bCHAPTER\s*-\s*6\b", "§CHAPTER-7§"),
        (r"\bFigure 7\.(\d+)\b", r"§FIG8.\1§"),
        (r"\bFigure 6\.(\d+)\b", r"§FIG7.\1§"),
        (r"\bTable 7\.(\d+)\b", r"§TAB8.\1§"),
        (r"\bTable 6\.(\d+)\b", r"§TAB7.\1§"),
        (r"\bEquation 7\.(\d+)\b", r"§EQ8.\1§"),
        (r"\bEquations 7\.(\d+)\b", r"§EQS8.\1§"),
        (r"\((7)\.(\d+)\)", r"(§E8§.\2)"),
    ]
    for pat, repl in reps:
        text = re.sub(pat, repl, text)

    # Subsection numbering with tab or multi-space (report style)
    text = re.sub(r"(?<!\d)7(\.\d[\d\.]*)(\t)", r"§S8§\1\2", text)
    text = re.sub(r"(?<!\d)6(\.\d[\d\.]*)(\t)", r"§S7§\1\2", text)
    text = re.sub(r"(?<!\d)7(\.\d[\d\.]*)(\s{2,})", r"§S8§\1\2", text)
    text = re.sub(r"(?<!\d)6(\.\d[\d\.]*)(\s{2,})", r"§S7§\1\2", text)

    # Conclusion chapter old 8.x headings will be retargeted later to 9.x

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


def apply_replacements(doc):
    start = body_start_index(doc)
    # Body only for subsection renumbering; but Chapter N prose refs in body matter.
    # Also update front-matter organisation/status paragraphs and lists.
    for i, p in enumerate(doc.paragraphs):
        t = p.text
        if not t.strip():
            continue
        # Skip TOC numeric lines before body except organisation-related prose elsewhere
        if i < start:
            # Only rewrite known prose paragraphs in front matter that mention Chapter 6/7/8
            if "Chapter 6" in t or "Chapter 7" in t or "Chapter 8" in t or "Figure 6" in t or "Figure 7" in t or "Table 6" in t or "Table 7" in t:
                new = replace_in_text(t)
                if new != t:
                    replace_paragraph_preserving_style(p, new)
            continue
        new = replace_in_text(t)
        if new != t:
            replace_paragraph_preserving_style(p, new)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    new = replace_in_text(p.text)
                    if new != p.text:
                        replace_paragraph_preserving_style(p, new)


def fill_table(table, rows):
    while len(table.rows) > len(rows):
        table.rows[-1]._tr.getparent().remove(table.rows[-1]._tr)
    while len(table.rows) < len(rows):
        table.add_row()
    for r_i, vals in enumerate(rows):
        # Ensure enough cells
        while len(table.rows[r_i].cells) < len(vals):
            # cannot easily add cell; assume correct cols at creation
            break
        for c_i, val in enumerate(vals):
            set_cell_text(table.rows[r_i].cells[c_i], val, size=9, bold=(r_i == 0))
            if r_i == 0:
                shade_cell(table.rows[r_i].cells[c_i], "D9E2F3")


def insert_hw_sw_chapter(doc):
    idx, bd = find_in_body(doc, lambda t: t.upper() == "BLOCK DIAGRAM")
    if bd is None:
        raise RuntimeError("BLOCK DIAGRAM not found in body")
    # CHAPTER heading just before it
    ch = None
    for j in range(idx - 1, max(body_start_index(doc) - 1, idx - 6), -1):
        if "CHAPTER" in doc.paragraphs[j].text.upper():
            ch = doc.paragraphs[j]
            break
    if ch is None:
        ch = bd

    # Insert chapter content in forward order using a growing cursor before `ch`
    # Technique: insert_before(ch) repeatedly in reverse content order
    pieces = []

    def add(text, bold=False, align=None, size=14):
        pieces.append((text, bold, align, size))

    add("CHAPTER - 6", True, WD_ALIGN_PARAGRAPH.CENTER)
    add("HARDWARE / SOFTWARE REQUIREMENTS", True, WD_ALIGN_PARAGRAPH.CENTER)
    add("6.1\tHARDWARE REQUIREMENTS", True)
    add(
        "The emotion-aware conversational agent is developed and evaluated on a general-purpose computing environment capable of running Python-based natural language processing and machine-learning workflows. Large transformer fine-tuning experiments described in this report were additionally supported through a hosted notebook environment when local compute resources were insufficient. The exact processor model, system memory, storage capacity and graphics configuration of the machine used for the final implementation were not fixed in the editable report source and are therefore marked for author confirmation rather than invented."
    )
    add("Table 6.1 Hardware requirements (to be confirmed)", True, WD_ALIGN_PARAGRAPH.CENTER, 12)

    # Insert text pieces in reverse so final order is correct
    first_inserted = None
    for text, bold, align, size in reversed(pieces):
        p = insert_paragraph_before(ch, text, size=size, bold=bold, align=align)
        first_inserted = p

    # Find Table 6.1 caption (immediately before CHAPTER - 7 / old ch)
    caption = None
    for j in range(idx + 20):  # search near ch
        # After inserts, re-find caption
        pass
    # Re-locate caption by scanning near ch
    ch_idx = None
    for i, p in enumerate(doc.paragraphs):
        if p._p is ch._p:
            ch_idx = i
            break
    for i in range(ch_idx - 1, max(0, ch_idx - 15), -1):
        if doc.paragraphs[i].text.strip().startswith("Table 6.1"):
            caption = doc.paragraphs[i]
            break
    if caption is None:
        raise RuntimeError("Table 6.1 caption missing")

    hw = insert_table_after(caption, 5, 3)
    fill_table(
        hw,
        [
            ("S. No.", "Component", "Specification"),
            ("1", "Processor", f"{PLACEHOLDER} (multi-core CPU suitable for Python ML workloads)"),
            ("2", "Memory (RAM)", PLACEHOLDER),
            ("3", "Storage", PLACEHOLDER),
            (
                "4",
                "Accelerator / hosted compute",
                "Hosted notebook GPU used when local resources were insufficient for large transformer training; exact GPU type not specified in the report source",
            ),
        ],
    )

    # Insert remaining sections after hardware table (before CHAPTER - 7)
    after = OxmlElement("w:p")
    hw._tbl.addnext(after)
    cursor = Paragraph(after, caption._parent)
    set_paragraph_text(cursor, "6.2\tSOFTWARE REQUIREMENTS", size=14, bold=True)
    cursor = insert_paragraph_after(
        cursor,
        "The software environment required by the project comprises an operating system with Python support, a hosted notebook environment for GPU-enabled experiments where needed, and machine-learning libraries for dataset handling, transformer fine-tuning, evaluation and the proposed drift and risk components. Exact installed package versions should be captured from the final runtime environment for reproducibility and are marked for confirmation where not already stated in the project records.",
    )
    cursor = insert_paragraph_after(
        cursor,
        "Table 6.2 Software requirements and tools used in the project",
        size=12,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )
    sw = insert_table_after(cursor, 8, 3)
    fill_table(
        sw,
        [
            ("S. No.", "Software / component", "Purpose in the project"),
            ("1", "Python", "Dataset preparation, text preprocessing, model fine-tuning, evaluation and implementation of proposed analytical components"),
            ("2", "Google Colab (hosted notebook)", "GPU-enabled experiments when local compute is insufficient for large transformer training"),
            ("3", "Hugging Face Transformers", "Loading, fine-tuning and inference with the RoBERTa-based emotion model"),
            ("4", "Hugging Face Datasets", "Dataset handling for model training workflows"),
            ("5", "PyTorch", "Neural network training and inference backend"),
            ("6", "pandas and NumPy", "Data processing and numerical operations"),
            ("7", "scikit-learn", "Data splitting and calculation of evaluation metrics such as accuracy and F1-score"),
        ],
    )
    after2 = OxmlElement("w:p")
    sw._tbl.addnext(after2)
    cursor = Paragraph(after2, caption._parent)
    set_paragraph_text(cursor, "6.3\tPROGRAMMING LANGUAGE", size=14, bold=True)
    cursor = insert_paragraph_after(
        cursor,
        "Python is used as the principal programming language for the project. It supports dataset preparation, text preprocessing, fine-tuning of the RoBERTa-based emotion model, computation of evaluation metrics, and the implementation of the proposed seven-dimensional representation, temporal emotion-drift analysis, burnout-risk estimation, explainability and wellness-recommendation components described in this report. The exact Python minor version used in the final deployment environment is "
        + PLACEHOLDER
        + ".",
    )
    cursor = insert_paragraph_after(cursor, "6.4\tTOOLS AND LIBRARIES USED", size=14, bold=True)
    insert_paragraph_after(
        cursor,
        "The tools and libraries used in the reported workflow are those required to prepare text data, fine-tune and evaluate the transformer-based emotion models, and organise experimental runs. Hugging Face Transformers and Datasets are used for model and dataset handling; PyTorch provides the training backend; pandas and NumPy support data processing; and scikit-learn supports splitting and metric computation. Google Colab is used as a hosted computation environment for demanding training runs. Any additional application frameworks, databases or front-end libraries used in a deployed conversational interface should be listed only after confirmation from the final implementation records and are not invented here.",
    )


def rebuild_literature_table(doc):
    idx, caption = find_in_body(doc, lambda t: t.startswith("Table 2.1"))
    if caption is None:
        raise RuntimeError("Table 2.1 caption not found")
    set_paragraph_text(
        caption,
        "Table 2.1 Comparative summary of the foundational works reviewed for the project",
        size=12,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )

    # Find old literature table
    old = None
    for t in doc.tables:
        hdr = " | ".join(c.text.strip() for c in t.rows[0].cells)
        if "Work" in hdr and ("Contribution" in hdr or "Relevance" in hdr):
            old = t
            break
    if old is None:
        raise RuntimeError("Old literature table not found")

    rows = [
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

    new_tbl = insert_table_after(caption, len(rows), 6)
    old._tbl.getparent().remove(old._tbl)
    fill_table(new_tbl, rows)

    # Intro sentence before caption
    # Update preceding summary sentence if present
    if idx and idx > 0:
        prev = doc.paragraphs[idx - 1]
        if "Table 2.1 summarises" in prev.text:
            set_paragraph_text(
                prev,
                "Table 2.1 presents a comparative summary of the foundational works reviewed above, including methodology, dataset information where available, key findings and the research gap relevant to this project.",
            )


def update_dataset_section(doc):
    idx, head = find_in_body(
        doc,
        lambda t: "DATA COLLECTION" in t.upper() and "PRE-PROCESSING" in t.upper(),
    )
    if head is None:
        raise RuntimeError("Dataset heading not found in body")
    set_paragraph_text(head, "8.3\tDATA COLLECTION, DATASETS AND PRE-PROCESSING", size=14, bold=True)

    # Collect following content paragraphs until next numbered heading 8.4
    following = []
    for j in range(idx + 1, len(doc.paragraphs)):
        t = doc.paragraphs[j].text.strip()
        if re.match(r"^8\.4\b", t) or (t.startswith("8.4") and "EMOTION" in t.upper()):
            break
        if t.startswith("CHAPTER"):
            break
        following.append(doc.paragraphs[j])

    texts = [
        "The text-based emotion modelling work of this project is grounded in publicly documented emotion resources and in the seven-class emotion classification setting reported for the RoBERTa-Large classifier. In the literature reviewed in Chapter 2, Demszky et al. (2020) describe GoEmotions as a dataset of approximately 58,000 Reddit comments annotated with 27 emotion categories and a neutral category. That resource is the principal reference corpus cited in this report for fine-grained emotion recognition and for understanding why emotion labels can be subtle and overlapping.",
        "Within the project pipeline, categorical emotion recognition and the seven-dimensional emotional representation are linked to the conversational agent as successive analytical stages. Emotion-class probabilities obtained from the classifier provide an interpretable categorical view of each student text entry, while the 7D Emotional Vector model produces continuous scores on stress, anxiety, depressive affect, positive affect, cognitive clarity, social connectedness and motivation. Those scores become the inputs to the proposed temporal drift analysis and burnout-risk estimation stages. In this way, dataset-supported emotion modelling is not an isolated classification exercise; it supplies the measurements from which longitudinal academic-wellness indicators are derived.",
        "Pre-processing for classification prepares student-written or corpus text for the language model and includes cleaning and tokenisation, as stated in the block-diagram description. The detailed list of cleaning operations used in the previously reported training run, the final names of the seven emotion classes, the class distribution, and the exact train, validation and test split ratios were not fully fixed in the editable report source at the time of this revision. These items remain marked for confirmation from the project evaluation records rather than being invented.",
        "Table 8.1 summarises the training configuration fields. Confirmed values from the report are retained; unconfirmed fields continue to show the need for author verification.",
        "For the proposed temporal analysis, a longitudinal collection of text entries from consenting students, each with a timestamp, is additionally required. Whether such data will be collected, its institutional source, and the ethical approval obtained must be confirmed before that stage is treated as implemented.",
    ]

    content = [p for p in following if p.text.strip() and not p.text.strip().startswith("Table 8.1 Training")]
    # Keep table caption if present
    for i, text in enumerate(texts):
        if i < len(content):
            set_paragraph_text(content[i], text)
        else:
            # insert before 8.4
            _, h4 = find_in_body(doc, lambda t: t.startswith("8.4") and "EMOTION" in t.upper())
            if h4 is None:
                raise RuntimeError("8.4 heading missing")
            insert_paragraph_before(h4, text)


def insert_intermediate_results(doc):
    idx, head = find_in_body(doc, lambda t: "PREVIOUSLY REPORTED RESULTS" in t.upper())
    if head is None:
        raise RuntimeError("Previously reported results heading not found")

    # Current number after renumber should be 8.6
    set_paragraph_text(head, "8.7\tPREVIOUSLY REPORTED RESULTS", size=14, bold=True)

    paras = [
        "8.6\tINTERMEDIATE RESULTS",
        "Intermediate results in this project refer to the outcomes of the completed modelling stages that precede the proposed longitudinal drift analysis, calibrated burnout-risk estimation, explainability review and counsellor-facing recommendation evaluation. They are distinct from final system-level evaluation of the complete conversational agent. The intermediate evidence currently available in this report consists of the previously reported seven-class emotion-classification metrics and the previously reported regression-style metrics of the 7D Emotional Vector model.",
        "For emotion classification, the intermediate results previously reported in this document are an accuracy of 65.13%, a macro F1-score of 60.78% and a weighted F1-score of 65.31%. These figures characterise categorical recognition performance at the text-entry level. They should be read together with the later discussion that the macro F1-score being lower than the weighted F1-score is consistent with weaker performance on less frequent classes, pending a full per-class confusion-matrix analysis.",
        "For the seven-dimensional emotional representation, the intermediate results previously reported are a tolerance accuracy of 89.18% at a threshold of ±0.15, an RMSE of 0.0944 and an R² score of 0.5098. Tolerance accuracy here is a regression agreement measure and must not be interpreted as classification accuracy or compared directly with the 65.13% emotion-classification accuracy. The R² value indicates that a substantial fraction of target variance remains unexplained and therefore motivates further model improvement and verification against evaluation logs.",
        "No additional experimental graphs, screenshots or metric values beyond those already recorded in this report are introduced in this subsection. Final evaluation of the end-to-end agent, including longitudinal risk estimation and counsellor review, remains part of the proposed validation plan.",
    ]
    # Insert in reverse before head
    for i, text in enumerate(reversed(paras)):
        bold = text.startswith("8.6")
        insert_paragraph_before(head, text, size=14, bold=bold)

    # Bump later methodology headings 8.7->8.8 etc. if still at old numbers
    for p in doc.paragraphs[body_start_index(doc):]:
        t = p.text.strip()
        if "SEVEN-DIMENSIONAL VECTOR MODEL" in t.upper() and t.startswith("8.7"):
            replace_paragraph_preserving_style(p, t.replace("8.7", "8.8", 1))
        elif t.startswith("8.7.1") or t.startswith("8.7.2") or t.startswith("8.7.3"):
            replace_paragraph_preserving_style(p, t.replace("8.7.", "8.8.", 1))
        elif "VALIDATION PLAN" in t.upper() and t.startswith("8.8"):
            replace_paragraph_preserving_style(p, t.replace("8.8", "8.9", 1))
        elif "PENDING WORK" in t.upper() and t.startswith("8.9"):
            replace_paragraph_preserving_style(p, t.replace("8.9", "8.10", 1))


def insert_modules(doc):
    idx, fig = find_in_body(
        doc, lambda t: t.startswith("Figure 7.2") and "Explanation" in t
    )
    if fig is None:
        raise RuntimeError("Figure 7.2 caption not found")
    texts = [
        ("7.5\tPROJECT MODULES", True),
        (
            "The project is organised into coherent modules that correspond to the blocks described in this chapter. Each module has a defined purpose, input and output, and a role in the overall emotion-aware conversational pipeline. Only modules supported by the present report are described; no additional features are introduced.",
            False,
        ),
        (
            "The text input module receives student-written text together with a timestamp. Its purpose is to provide the raw observational unit for analysis. The pre-processing module converts raw text into cleaned and tokenised sequences suitable for the language model. The emotion classification module applies the fine-tuned RoBERTa-Large classifier and outputs class probabilities for each text entry; this module belongs to the previously reported part of the system.",
            False,
        ),
        (
            "The seven-dimensional emotional vector module converts each analysed entry into scores on stress, anxiety, depressive affect, positive affect, cognitive clarity, social connectedness and motivation. The temporal drift analyser then consumes the sequence of dimension scores and computes window means and drifts, thereby capturing change over time rather than a single snapshot. The burnout-risk estimator combines those levels and drifts into a risk estimate and risk level according to the proposed formulation in Chapter 5.",
            False,
        ),
        (
            "The explainability module produces token-level attributions for classifier decisions and factor-level contributions for the risk estimate, so that students and counsellors can inspect the evidence behind an output. Finally, the wellness recommendation engine links the risk level and contributing dimensions to supportive suggestions and, when risk is high, to a counselling referral prompt. Together, these modules implement the progression from text observation to explainable wellness support that defines the project.",
            False,
        ),
    ]
    cursor = fig
    for text, bold in texts:
        cursor = insert_paragraph_after(cursor, text, size=14, bold=bold)


def fix_conclusion_numbering(doc):
    idx, ch = find_in_body(doc, lambda t: t.strip() == "CHAPTER - 9")
    if ch is None:
        return
    # From CHAPTER - 9 until CHAPTER - 10, change leading 8.x headings to 9.x
    for j in range(idx + 1, len(doc.paragraphs)):
        t = doc.paragraphs[j].text.strip()
        if t.startswith("CHAPTER"):
            break
        if re.match(r"^8\.\d+", t):
            replace_paragraph_preserving_style(doc.paragraphs[j], re.sub(r"^8\.", "9.", t, count=1))


def fix_appendices_chapters(doc):
    idx, ap = find_in_body(doc, lambda t: t.strip().upper() == "APPENDICES")
    if ap:
        # ensure previous is CHAPTER - 10
        found = False
        for j in range(idx - 1, max(body_start_index(doc) - 1, idx - 4), -1):
            if "CHAPTER" in doc.paragraphs[j].text.upper():
                set_paragraph_text(doc.paragraphs[j], "CHAPTER - 10", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
                found = True
                break
        if not found:
            insert_paragraph_before(ap, "CHAPTER - 10", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    idx, sdg = find_in_body(doc, lambda t: "SUSTAINABLE DEVELOPMENT GOALS MAPPING" in t.upper())
    if sdg:
        found = False
        for j in range(idx - 1, max(body_start_index(doc) - 1, idx - 4), -1):
            if "CHAPTER" in doc.paragraphs[j].text.upper():
                set_paragraph_text(doc.paragraphs[j], "CHAPTER - 11", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
                found = True
                break
        if not found:
            insert_paragraph_before(sdg, "CHAPTER - 11", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    idx, refs = find_in_body(doc, lambda t: t.strip().upper() == "REFERENCES")
    if refs:
        found = False
        for j in range(idx - 1, max(body_start_index(doc) - 1, idx - 4), -1):
            if "CHAPTER" in doc.paragraphs[j].text.upper():
                set_paragraph_text(doc.paragraphs[j], "CHAPTER - 12", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
                found = True
                break
        if not found:
            insert_paragraph_before(refs, "CHAPTER - 12", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)


def update_organisation(doc):
    for p in doc.paragraphs:
        if p.text.startswith("The remaining chapters are organised"):
            set_paragraph_text(
                p,
                "The remaining chapters are organised as follows. Chapter 2 reviews the literature on burnout, emotion representation, transformer-based emotion recognition and explainability. Chapter 3 identifies the problem addressed by the project, and Chapter 4 states the objectives. Chapter 5 presents the proposed solution. Chapter 6 states the hardware and software requirements of the project. Chapter 7 presents the block diagram and project modules. Chapter 8 describes the methodology, datasets, intermediate results, previously reported evaluation figures and the pending work. Chapter 9 concludes the report and outlines future work. The appendices, the mapping of the project to the Sustainable Development Goals (SDG) and the list of references follow the last chapter.",
            )
        if "Their results are presented in Chapter" in p.text:
            set_paragraph_text(
                p,
                p.text.replace("Chapter 7", "Chapter 8").replace("Chapter 8 as previously", "Chapter 8 as previously")
                if "Chapter 8" in replace_in_text(p.text) or "Chapter 7" in p.text
                else p.text,
            )
            # Force correct chapter reference
            txt = p.text
            txt = re.sub(r"presented in Chapter \d+", "presented in Chapter 8", txt)
            set_paragraph_text(p, txt)


def rewrite_toc(doc):
    """Replace TOC chapter lines between ABSTRACT block and LIST OF TABLES / body."""
    toc_start = None
    toc_end = None
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().upper().startswith("TABLE OF CONTENTS"):
            toc_start = i
        if toc_start is not None and i > toc_start:
            t = p.text.strip().upper()
            if t.startswith("LIST OF TABLES") or t == "CHAPTER - 1":
                toc_end = i
                break
    if toc_start is None or toc_end is None:
        print("WARN: TOC bounds not found")
        return

    new_lines = [
        "ACKNOWLEDGEMENT\tiv",
        "ABSTRACT\tv",
        "LIST OF TABLES\tx",
        "LIST OF FIGURES\txi",
        "LIST OF SYMBOLS AND ABBREVIATIONS\txii",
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

    # Existing TOC content paragraphs
    existing = [doc.paragraphs[i] for i in range(toc_start + 1, toc_end) if doc.paragraphs[i].text.strip()]
    # Clear all between toc_start+1 and toc_end
    region = [doc.paragraphs[i] for i in range(toc_start + 1, toc_end)]
    for p in region:
        clear_paragraph(p)

    # Use first N non-empty slots; insert more if needed before toc_end paragraph
    # Prefer writing into existing paras in order
    writable = region[:]
    anchor_end = doc.paragraphs[toc_end]
    for i, line in enumerate(new_lines):
        if i < len(writable):
            set_paragraph_text(writable[i], line)
            last = writable[i]
        else:
            last = insert_paragraph_before(anchor_end, line)


def update_lists(doc):
    for table in doc.tables:
        hdr = " | ".join(c.text.strip() for c in table.rows[0].cells)
        if "Table No" in hdr:
            rows = [
                ("Table No.", "Title", "Page No."),
                ("1.1", "Implementation status of the project components", "3"),
                ("2.1", "Comparative summary of the foundational works reviewed for the project", "7"),
                ("5.1", "Dimensions of the emotional representation", "13"),
                ("6.1", "Hardware requirements (to be confirmed)", "17"),
                ("6.2", "Software requirements and tools used in the project", "18"),
                ("7.1", "Inputs and outputs of the blocks of the project", "20"),
                ("8.1", "Training configuration of the emotion classifier", "26"),
                ("8.2", "Intermediate / previously reported emotion-classification results", "27"),
                ("8.3", "Intermediate / previously reported 7D Emotional Vector model results", "28"),
                ("8.4", "Pending work and items requiring verification", "30"),
                ("A1.1", "Proposed data record schema for temporal analysis", "32"),
            ]
            # recreate rows
            while len(table.rows) > 1:
                table.rows[-1]._tr.getparent().remove(table.rows[-1]._tr)
            for c_i, val in enumerate(rows[0]):
                set_cell_text(table.rows[0].cells[c_i], val, size=11, bold=True)
                shade_cell(table.rows[0].cells[c_i])
            for r in rows[1:]:
                row = table.add_row()
                for c_i, val in enumerate(r):
                    set_cell_text(row.cells[c_i], val, size=11)
        if "Figure No" in hdr:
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
                shade_cell(table.rows[0].cells[c_i])
            for r in rows[1:]:
                row = table.add_row()
                for c_i, val in enumerate(r):
                    set_cell_text(row.cells[c_i], val, size=11)


def add_checklist(doc):
    last = doc.paragraphs[-1]
    cursor = insert_paragraph_after(last, "")
    cursor = insert_paragraph_after(
        cursor,
        "AUTHOR CONFIRMATION CHECKLIST (remove before final print)",
        size=12,
        bold=True,
    )
    items = [
        f"1. Confirm exact hardware specifications in Table 6.1 ({PLACEHOLDER} fields).",
        "2. Confirm Python minor version and exact library versions for reproducibility.",
        "3. Confirm emotion-class names, class distribution, and train/validation/test split for Table 8.1.",
        "4. Re-verify the intermediate metrics (65.13% accuracy; 60.78% macro F1; 65.31% weighted F1; 89.18% 7D tolerance accuracy; RMSE 0.0944; R2 0.5098) against evaluation logs.",
        "5. Insert base-paper / certificate appendix materials only when authentic supporting files are available.",
        "6. In Microsoft Word, update the Table of Contents field after final pagination (right-click TOC -> Update Field).",
    ]
    for it in items:
        cursor = insert_paragraph_after(cursor, it, size=12)


def main():
    shutil.copy2(SRC, OUT_WORKSPACE)
    doc = Document(str(OUT_WORKSPACE))
    print("body starts at", body_start_index(doc))

    print("renumber...")
    apply_replacements(doc)
    print("hw/sw...")
    insert_hw_sw_chapter(doc)
    print("literature table...")
    rebuild_literature_table(doc)
    print("datasets...")
    update_dataset_section(doc)
    print("intermediate...")
    insert_intermediate_results(doc)
    print("modules...")
    insert_modules(doc)
    print("conclusion nums...")
    fix_conclusion_numbering(doc)
    print("appendix chapters...")
    fix_appendices_chapters(doc)
    print("organisation...")
    update_organisation(doc)
    print("toc...")
    rewrite_toc(doc)
    print("lists...")
    update_lists(doc)
    print("checklist...")
    add_checklist(doc)

    doc.save(str(OUT_WORKSPACE))
    shutil.copy2(OUT_WORKSPACE, OUT_DOWNLOADS)
    print("OK", OUT_WORKSPACE)
    print("OK", OUT_DOWNLOADS)


if __name__ == "__main__":
    main()
