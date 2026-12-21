"""
GCOEK College Chatbot - Project Report PDF Generator
Generates a comprehensive ~40-page project report using ReportLab.
Run: python generate_report.py
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, Image, KeepTogether, ListFlowable, ListItem, Preformatted
)
from reportlab.platypus.flowables import Flowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ─────────────────────────────────────────────
#  OUTPUT FILE
# ─────────────────────────────────────────────
OUTPUT = "mini_project_report_HireMind.pdf"

# ─────────────────────────────────────────────
#  COLOURS
# ─────────────────────────────────────────────
NAVY       = colors.HexColor("#003366")
STEEL      = colors.HexColor("#1a4f8a")
LIGHT_BLUE = colors.HexColor("#d0e4f7")
VERY_LIGHT = colors.HexColor("#f0f6fc")
GREY_BG    = colors.HexColor("#f5f5f5")
BORDER     = colors.HexColor("#aaaaaa")
WHITE      = colors.white
BLACK      = colors.black
GREEN_OK   = colors.HexColor("#27ae60")
ORANGE     = colors.HexColor("#e67e22")
RED        = colors.HexColor("#e74c3c")
INFO_BG    = colors.HexColor("#eaf2fb")
INFO_BORDER= colors.HexColor("#2980b9")

# ─────────────────────────────────────────────
#  PAGE GEOMETRY
# ─────────────────────────────────────────────
PAGE_W, PAGE_H = A4            # 210 × 297 mm
L_MARGIN = 30*mm
R_MARGIN = 20*mm
T_MARGIN = 25*mm
B_MARGIN = 20*mm

# ─────────────────────────────────────────────
#  STYLES
# ─────────────────────────────────────────────
base_styles = getSampleStyleSheet()

def S(name, **kwargs):
    """Build a ParagraphStyle."""
    return ParagraphStyle(name, **kwargs)

# Base body
Body = S("Body",
    fontName="Times-Roman", fontSize=12,
    leading=18, spaceAfter=8,
    alignment=TA_JUSTIFY, textColor=BLACK)

# Chapter title (centred, underlined feel via HRFlowable)
ChTitle = S("ChTitle",
    fontName="Times-Bold", fontSize=16,
    leading=24, spaceAfter=4, spaceBefore=6,
    alignment=TA_CENTER, textColor=NAVY)

# Section heading  (1.1 …)
SHead = S("SHead",
    fontName="Times-Bold", fontSize=14,
    leading=21, spaceAfter=6, spaceBefore=14,
    textColor=NAVY)

# Sub-section  (4.1.1 …)
SubHead = S("SubHead",
    fontName="Times-Bold", fontSize=14,
    leading=21, spaceAfter=5, spaceBefore=10,
    textColor=BLACK)

# Table header cell
ThCell = S("ThCell",
    fontName="Times-Bold", fontSize=10,
    leading=13, alignment=TA_CENTER, textColor=WHITE)

# Table body cell
TdCell = S("TdCell",
    fontName="Times-Roman", fontSize=10,
    leading=13, alignment=TA_LEFT, textColor=BLACK)

# Code block
Code = S("Code",
    fontName="Courier", fontSize=8.5,
    leading=13, spaceAfter=6,
    backColor=GREY_BG, borderPadding=(6,8,6,8),
    textColor=BLACK)

# Caption
Caption = S("Caption",
    fontName="Times-Italic", fontSize=9,
    leading=13, alignment=TA_CENTER,
    spaceAfter=10, textColor=colors.HexColor("#555555"))

# Cover title
CovTitle = S("CovTitle",
    fontName="Times-Bold", fontSize=17,
    leading=24, alignment=TA_CENTER,
    textColor=NAVY, spaceAfter=8)

CovSub = S("CovSub",
    fontName="Times-Roman", fontSize=11,
    leading=16, alignment=TA_CENTER,
    textColor=BLACK, spaceAfter=6)

CovInfo = S("CovInfo",
    fontName="Times-Roman", fontSize=10.5,
    leading=16, alignment=TA_LEFT,
    textColor=BLACK)

CovInfoB = S("CovInfoB",
    fontName="Times-Bold", fontSize=10.5,
    leading=16, alignment=TA_LEFT,
    textColor=BLACK)

BulletBody = S("BulletBody",
    fontName="Times-Roman", fontSize=10.5,
    leading=17, alignment=TA_JUSTIFY,
    textColor=BLACK, leftIndent=14, spaceAfter=4)

NumberedBody = S("NumberedBody",
    fontName="Times-Roman", fontSize=10.5,
    leading=17, alignment=TA_JUSTIFY,
    textColor=BLACK, leftIndent=14, spaceAfter=4)

PageNumStyle = S("PageNum",
    fontName="Times-Roman", fontSize=9,
    alignment=TA_RIGHT, textColor=colors.grey)

RefStyle = S("RefStyle",
    fontName="Times-Roman", fontSize=10,
    leading=16, alignment=TA_JUSTIFY,
    textColor=BLACK, leftIndent=20, firstLineIndent=-20, spaceAfter=6)


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def HR(width="100%", color=NAVY, thickness=1.5):
    return HRFlowable(width=width, thickness=thickness, color=color, spaceAfter=4, spaceBefore=2)

def sp(h=6):
    return Spacer(1, h)

def bold(text):
    return f"<b>{text}</b>"

def P(text, style=None):
    return Paragraph(text, style or Body)

def SectionTitle(text):
    return [sp(8), Paragraph(text, SHead), HR(color=STEEL, thickness=0.8)]

def SubSectionTitle(text):
    return [sp(4), Paragraph(text, SubHead)]

def InfoBox(text, bg=INFO_BG, border=INFO_BORDER):
    tbl = Table([[Paragraph(text, BulletBody)]],
                colWidths=[PAGE_W - L_MARGIN - R_MARGIN - 2])
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('LEFTPADDING',  (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING',   (0,0), (-1,-1), 8),
        ('BOTTOMPADDING',(0,0), (-1,-1), 8),
        ('BOX',          (0,0), (-1,-1), 1.5, border),
        ('LINEBEFORE',   (0,0), (0,-1), 4, border),
    ]))
    return [sp(6), tbl, sp(6)]

def code_block(code_text):
    lines = code_text.strip().split('\n')
    rows = [[Paragraph(line.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;'), Code)]
            for line in lines]
    tbl = Table(rows, colWidths=[PAGE_W - L_MARGIN - R_MARGIN - 2])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,-1), GREY_BG),
        ('LEFTPADDING',  (0,0), (-1,-1), 10),
        ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING',   (0,0), (-1,-1), 2),
        ('BOTTOMPADDING',(0,0), (-1,-1), 2),
        ('BOX',          (0,0), (-1,-1), 1, colors.HexColor("#cccccc")),
        ('LINEBEFORE',   (0,0), (0,-1), 4, NAVY),
    ]))
    return [sp(4), tbl, sp(6)]

def make_table(headers, rows, col_widths=None):
    """Build a styled ReportLab table."""
    usable = PAGE_W - L_MARGIN - R_MARGIN
    if col_widths is None:
        col_widths = [usable / len(headers)] * len(headers)
    
    header_row = [Paragraph(h, ThCell) for h in headers]
    data = [header_row]
    for i, row in enumerate(rows):
        bg = VERY_LIGHT if i % 2 == 0 else WHITE
        data.append([Paragraph(str(c), TdCell) for c in row])
    
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    style = TableStyle([
        ('BACKGROUND',   (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',    (0,0), (-1,0), WHITE),
        ('GRID',         (0,0), (-1,-1), 0.5, BORDER),
        ('TOPPADDING',   (0,0), (-1,-1), 5),
        ('BOTTOMPADDING',(0,0), (-1,-1), 5),
        ('LEFTPADDING',  (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('VALIGN',       (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS',(0,1),(-1,-1), [VERY_LIGHT, WHITE]),
    ])
    tbl.setStyle(style)
    return [sp(6), tbl, sp(8)]

def bullets(items):
    paras = []
    for item in items:
        paras.append(Paragraph(f"• &nbsp; {item}", BulletBody))
    return paras

def numbered(items):
    paras = []
    for i, item in enumerate(items, 1):
        paras.append(Paragraph(f"{i}. &nbsp; {item}", NumberedBody))
    return paras

def check(passed=True):
    return "✓ PASS" if passed else "✗ FAIL"


# ─────────────────────────────────────────────
#  PAGE HEADER / FOOTER
# ─────────────────────────────────────────────
_chapter_title = [""]

def on_page(canvas, doc):
    canvas.saveState()
    pg = doc.page
    # Header
    if pg > 1:
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(L_MARGIN, PAGE_H - 15*mm,
                          "AI-Powered College Chatbot Using AIML & Google Gemini — GCOEK Project Report 2024–25")
        canvas.setLineWidth(0.5)
        canvas.setStrokeColor(colors.lightgrey)
        canvas.line(L_MARGIN, PAGE_H - 16*mm, PAGE_W - R_MARGIN, PAGE_H - 16*mm)
    # Footer
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(PAGE_W - R_MARGIN, 12*mm, f"Page {pg}")
    canvas.setLineWidth(0.5)
    canvas.line(L_MARGIN, 15*mm, PAGE_W - R_MARGIN, 15*mm)
    canvas.restoreState()


# ─────────────────────────────────────────────
#  IMAGE HELPER
# ─────────────────────────────────────────────
ARTIFACT_DIR = r"C:\Users\Admin\.gemini\antigravity-ide\brain\9ed76de9-1164-44c6-8751-beb96d6e38af"

def get_img(filename, width=None, caption=""):
    path = os.path.join(ARTIFACT_DIR, filename)
    if not os.path.exists(path):
        return [P(f"[Diagram: {caption}]", Caption)]
    usable = PAGE_W - L_MARGIN - R_MARGIN - 4
    w = width or usable
    img = Image(path, width=w, height=w * 0.65)
    return [sp(8), img, Paragraph(caption, Caption), sp(4)]


# ═══════════════════════════════════════════════════════════════════
#  BUILD STORY
# ═══════════════════════════════════════════════════════════════════

import re

def build_story():
    story = []
    
    # --- Cover Page & Fixed Front Matter ---
    story.append(sp(20))
    story.append(HR(color=NAVY, thickness=3))
    story.append(sp(10))
    story.append(Paragraph("GOVERNMENT COLLEGE OF ENGINEERING, KOLHAPUR", CovTitle))
    story.append(Paragraph("(Affiliated to DBATU, Lonere — DTE Code: 6036)", CovSub))
    story.append(Paragraph("Department of Artificial Intelligence &amp; Data Science", CovSub))
    story.append(sp(10))
    story.append(HR(color=NAVY, thickness=2))
    story.append(sp(14))
    story.append(Paragraph("MINI PROJECT REPORT", S("pr", fontName="Times-Bold", fontSize=13, alignment=TA_CENTER, textColor=STEEL, spaceAfter=6)))
    story.append(sp(6))
    story.append(Paragraph("HireMind — AI-Powered Interview Preparation System", S("pt", fontName="Times-Bold", fontSize=19, alignment=TA_CENTER, textColor=NAVY, leading=28, spaceAfter=10)))
    story.append(sp(6))
    story.append(Paragraph("Submitted By:<br/><b>Sarita Rajesh Mule</b><br/><b>Aarati Ganpat Pawar</b>", CovSub))
    story.append(sp(10))
    story.append(Paragraph("Under the Guidance of:<br/><b>Dr. Chitra Gaikwad</b>", CovSub))
    story.append(sp(20))
    story.append(HR(color=NAVY, thickness=2))
    story.append(Paragraph("Academic Year 2025 – 2026", CovSub))
    story.append(PageBreak())
    
    # --- Parse tp.txt for the rest of the content ---
    try:
        with open('tp.txt', 'r', encoding='utf-8') as f:
            raw_text = f.read()
    except Exception as e:
        story.append(Paragraph("Error reading tp.txt: " + str(e), Body))
        return story

    # Clean footers and page numbers
    text = re.sub(r'(?i)Hire Mind AI\s*Government College of Engineering, Kolhapur\s*\d*', '', raw_text)
    
    # Apply Chapter Name Replacements per Mini Project Report Format
    replacements = {
        "1.1 Background of the Domain": "1.1 Need for Research",
        "1.1 Background  of the Domain": "1.1 Need for Research",
        "1.2 Relevance of the Problem": "1.2 Major Challenges",
        "1.2 Relevance  of the Problem": "1.2 Major Challenges",
        "1.4 Project Objectives": "1.3 Objectives",
        "1.4 Project  Objectives": "1.3 Objectives",
        "2.1 Existing Solutions and Their Limitations": "2.1 Categorization and Description of Existing Work",
        "2.2 Identification of gaps": "2.2 Research Gaps and Issues Identified",
        "CHAPTER 3: METHODOLOGY": "CHAPTER 3 — METHODOLOGY USED",
        "CHAPTER  3: METHODOLOGY": "CHAPTER 3 — METHODOLOGY USED",
        "1.3 Problem Statement": "3.1 Problem Statement",
        "1.3 Problem  Statement": "3.1 Problem Statement",
        "3.1 Overall System Architecture": "3.3 Workflow / System Architecture",
        "3.1 Overall system architecture or workflow": "3.3 Workflow / System Architecture",
        "3.3 Description of the System": "3.4 Model Description",
        "CHAPTER 4: IMPLEMENTATION": "CHAPTER 4 — RESULTS AND ANALYSIS",
        "CHAPTER  4: IMPLEMENTATION": "CHAPTER 4 — RESULTS AND ANALYSIS",
        "4.1 Module-wise Implementation Details": "4.1 Experimental Setup",
        "4.1   Module -wise Implementation Details": "4.1 Experimental Setup",
        "CHAPTER 5: RESULTS AND TESTING": "",
        "CHAPTER  5: RESULTS  AND TESTING": "",
        "5.1 Test Cases and Test Results": "4.3 Experimental Results",
        "5.1 Test Cases  and Test Results": "4.3 Experimental Results",
        "CHAPTER 6: CONCLUSION AND FUTURE SCOPE": "CHAPTER 5 — CONCLUSION AND FUTURE WORK",
        "CHAPTER  6: CONCLUSION  AND  FUTURE  SCOPE": "CHAPTER 5 — CONCLUSION AND FUTURE WORK",
        "CHAPTER 7: REFERENCES": "CHAPTER 6 — REFERENCES (IEEE FORMAT)"
    }
    
    # Simple replace
    for old, new in replacements.items():
        text = text.replace(old, new)

    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    # Skip lines until abstract
    idx = 0
    while idx < len(lines):
        if lines[idx].lower() == 'abstract':
            break
        idx += 1
    
    current_para = []
    
    def flush_para():
        if current_para:
            p_text = " ".join(current_para)
            p_text = p_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(p_text, Body))
            current_para.clear()

    while idx < len(lines):
        l = lines[idx]
        
        # Heading heuristics
        if l.upper().startswith('CHAPTER'):
            flush_para()
            story.append(PageBreak())
            story.append(Paragraph(l.replace('&', '&amp;'), ChTitle))
            story.append(HR())
            story.append(sp(4))
        elif re.match(r'^\d+\.\d+(\.\d+)?\s+[A-Z]', l):
            flush_para()
            story.append(sp(8))
            story.append(Paragraph(l.replace('&', '&amp;'), SHead))
            story.append(HR(color=STEEL, thickness=0.8))
        elif l.isupper() and len(l) < 40 and not l.isdigit():
            flush_para()
            story.append(sp(10))
            story.append(Paragraph(l.replace('&', '&amp;'), SHead))
        else:
            if l.startswith('•') or re.match(r'^\d+\.', l):
                flush_para()
                story.append(Paragraph(l.replace('&', '&amp;'), BulletBody))
            else:
                current_para.append(l)
                if l.endswith('.'):
                    flush_para()
        
        idx += 1
        
    flush_para()
    return story

# Override main
if __name__ == "__main__":
    doc = SimpleDocTemplate(OUTPUT, pagesize=A4,
                            leftMargin=L_MARGIN, rightMargin=R_MARGIN,
                            topMargin=T_MARGIN, bottomMargin=B_MARGIN)
    story = build_story()
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print("Successfully generated", OUTPUT)
