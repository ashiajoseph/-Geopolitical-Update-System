import logging
from datetime import date
from pathlib import Path
from typing import List, Dict, Optional

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

logger = logging.getLogger(__name__)


NAVY      = RGBColor(0x1F, 0x39, 0x64)   # headings / accent
STEEL     = RGBColor(0x2E, 0x75, 0xB6)   # sub-headings
DARK_GRAY = RGBColor(0x40, 0x40, 0x40)   # body text
MID_GRAY  = RGBColor(0x80, 0x80, 0x80)   # meta / footer
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
HEADER_BG = "1F3964"                      # hex string for XML shading


def _set_cell_shading(cell, fill_hex: str) -> None:
    """Fill a table cell with a solid background colour."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def _set_paragraph_border_bottom(paragraph, color_hex: str = "2E75B6", size: int = 12) -> None:
    """Draw a coloured rule beneath a paragraph (used as a visual section divider)."""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def _add_page_number_footer(document: Document) -> None:
    """Insert 'Page X of Y' centred in the document footer."""
    section = document.sections[0]
    footer  = section.footer
    para    = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = para.add_run("Page ")
    run.font.color.rgb = MID_GRAY
    run.font.size = Pt(9)

    # PAGE field
    fldChar1 = OxmlElement("w:fldChar"); fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText"); instrText.text = "PAGE"
    fldChar2  = OxmlElement("w:fldChar"); fldChar2.set(qn("w:fldCharType"), "end")
    for el in (fldChar1, instrText, fldChar2):
        run._r.append(el)

    run2 = para.add_run(" of ")
    run2.font.color.rgb = MID_GRAY
    run2.font.size = Pt(9)

    # NUMPAGES field
    run3 = para.add_run()
    run3.font.color.rgb = MID_GRAY
    run3.font.size = Pt(9)
    fldChar3  = OxmlElement("w:fldChar"); fldChar3.set(qn("w:fldCharType"), "begin")
    instrText2 = OxmlElement("w:instrText"); instrText2.text = "NUMPAGES"
    fldChar4   = OxmlElement("w:fldChar"); fldChar4.set(qn("w:fldCharType"), "end")
    for el in (fldChar3, instrText2, fldChar4):
        run3._r.append(el)


def _heading1(document: Document, text: str) -> None:
    """Level-1 heading: large, navy, bold, with a steel rule beneath."""
    para = document.add_paragraph()
    para.paragraph_format.space_before = Pt(18)
    para.paragraph_format.space_after  = Pt(2)
    run = para.add_run(text.upper())
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = NAVY
    _set_paragraph_border_bottom(para, "1F3964", size=18)


def _heading2(document: Document, text: str) -> None:
    """Level-2 heading: medium, steel-blue, bold."""
    para = document.add_paragraph()
    para.paragraph_format.space_before = Pt(12)
    para.paragraph_format.space_after  = Pt(2)
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = STEEL
    _set_paragraph_border_bottom(para, "2E75B6", size=6)


def _heading3(document: Document, text: str) -> None:
    """Level-3 heading: small, navy, bold — used for country names."""
    para = document.add_paragraph()
    para.paragraph_format.space_before = Pt(8)
    para.paragraph_format.space_after  = Pt(2)
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = NAVY


def _body(document: Document, text: str, italic: bool = False) -> None:
    """Standard body paragraph."""
    para = document.add_paragraph()
    para.paragraph_format.space_before = Pt(2)
    para.paragraph_format.space_after  = Pt(6)
    run = para.add_run(text or "No information available.")
    run.font.size = Pt(10.5)
    run.font.color.rgb = DARK_GRAY
    run.italic = italic


def _spacer(document: Document, lines: int = 1) -> None:
    for _ in range(lines):
        p = document.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after  = Pt(0)


# ── Cover-page banner table ──────────────────────────────────────────────────

def _add_cover_banner(document: Document, report_date: date) -> None:
    """A full-width dark-navy banner that acts as the cover title block."""
    table = document.add_table(rows=2, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Row 0 — title
    cell0 = table.cell(0, 0)
    _set_cell_shading(cell0, HEADER_BG)
    cell0.width = Inches(6.5)
    p0 = cell0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(16)
    p0.paragraph_format.space_after  = Pt(4)
    run0 = p0.add_run("DAILY GEOPOLITICAL UPDATE")
    run0.bold = True
    run0.font.size = Pt(20)
    run0.font.color.rgb = WHITE

    # Row 1 — date
    cell1 = table.cell(1, 0)
    _set_cell_shading(cell1, HEADER_BG)
    p1 = cell1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after  = Pt(16)
    run1 = p1.add_run(report_date.strftime("%A, %d %B %Y"))
    run1.font.size = Pt(11)
    run1.font.color.rgb = RGBColor(0xBD, 0xD7, 0xEE)


# ── Metadata / key-facts summary table ──────────────────────────────────────

def _add_metadata_table(
    document: Document,
    report_date: date,
    num_countries: int,
    extra_notes: str,
) -> None:
    """A small two-column key-facts table beneath the banner."""
    rows = [
        ("Report Date",    report_date.strftime("%d %B %Y")),
        ("Countries",      str(num_countries)),
        ("Notes",          extra_notes or "—"),
    ]
    table = document.add_table(rows=len(rows), cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    col_widths = [Inches(1.8), Inches(4.7)]

    for i, (label, value) in enumerate(rows):
        row = table.rows[i]
        # Label cell
        lc = row.cells[0]
        lc.width = col_widths[0]
        _set_cell_shading(lc, "D5E8F0")
        lp = lc.paragraphs[0]
        lp.paragraph_format.space_before = Pt(3)
        lp.paragraph_format.space_after  = Pt(3)
        lr = lp.add_run(label)
        lr.bold = True
        lr.font.size = Pt(9.5)
        lr.font.color.rgb = NAVY
        # Value cell
        vc = row.cells[1]
        vc.width = col_widths[1]
        vp = vc.paragraphs[0]
        vp.paragraph_format.space_before = Pt(3)
        vp.paragraph_format.space_after  = Pt(3)
        vr = vp.add_run(value)
        vr.font.size = Pt(9.5)
        vr.font.color.rgb = DARK_GRAY

class ReportGenerator:
    def __init__(self, report_dir: Path):
        self.report_dir = report_dir
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def _get_report_path(self, report_date: date) -> Path:
        base_name = report_date.strftime("%Y-%m-%d")
        candidate = self.report_dir / f"{base_name}.docx"
        version = 1
        while candidate.exists():
            candidate = self.report_dir / f"{base_name}_v{version}.docx"
            version += 1
        return candidate


    def generate_report(
        self,
        latest_report: Dict[str, str],
        perspectives: List[Dict[str, str]],
        impact: Dict[str, str],
        trends: Optional[Dict[str, str]] = None,
        extra_notes: str = "",
    ) -> Path:
        """
        Build and save a professionally formatted geopolitical update report.
        """
        today       = date.today()
        report_path = self._get_report_path(today)
        document    = Document()

        # Page layout
        section = document.sections[0]
        section.page_height   = Inches(11)
        section.page_width    = Inches(8.5)
        section.top_margin    = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin   = Inches(1.0)
        section.right_margin  = Inches(1.0)

        # Default body font
        style = document.styles["Normal"]
        style.font.name = "Calibri"
        style.font.size = Pt(10.5)
        style.font.color.rgb = DARK_GRAY

        _add_page_number_footer(document)

        # 1. COVER BANNER
        _add_cover_banner(document, today)
        _spacer(document)

        # 2. METADATA BLOCK
        _add_metadata_table(document, today, len(perspectives), extra_notes)
        _spacer(document)
        document.add_page_break()

        # 3. EXECUTIVE SUMMARY
        _heading1(document, "Executive Summary")
        _body(
            document,
            "This report summarises key developments, country positions, "
            "cross-border impacts, and emerging risks for the selected countries. "
            "It is intended to provide decision-makers with a concise overview of "
            "the current geopolitical landscape.",
        )
        _spacer(document)

        # 4. TODAY'S UPDATES
        _heading1(document, "Today's Updates")
        _body(document, latest_report.get("report", "No report available."))
        _spacer(document)

        # 5. COUNTRY PERSPECTIVES
        _heading1(document, "Country Perspectives")
        _body(
            document,
            "The following section outlines the policy stances and situational "
            "assessments for each monitored country.",
            italic=True,
        )
        _spacer(document)

        for perspective in perspectives:
            country = perspective.get("country", "Unknown Country")
            summary = perspective.get("policy_summary", "No summary available.")
            _heading2(document, country)
            _body(document, summary)

        _spacer(document)
        document.add_page_break()

        # 6. IMPACT ANALYSIS
        _heading1(document, "Impact Analysis")
        _body(document, impact.get("impact_summary", "No impact summary available."))
        _spacer(document)

        # # 7. TREND & RISK ANALYSIS  (optional)
        # if trends:
        #     _heading1(document, "Trend & Risk Analysis")
        #     _body(document, trends.get("trend_analysis", "No trend analysis available."))
        #     _spacer(document)

        # 8. APPENDIX
        document.add_page_break()
        _heading1(document, "Appendix")
        _body(
            document,
            "This report was generated by the Geopolitical Update System using "
            "free open-source tools and Hugging Face inference. Source material is "
            "aggregated from publicly available news feeds, government statements, "
            "and open-source intelligence repositories.",
        )

        document.save(report_path)
        logger.info("Saved report to %s", report_path)
        return report_path
