import re

with open('generate_report.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Apply font replacements (from Mini Project Report Format requirements)
text = text.replace('fontName="Helvetica"', 'fontName="Times-Roman"')
text = text.replace('fontName="Helvetica-Bold"', 'fontName="Times-Bold"')
text = text.replace('fontName="Helvetica-Oblique"', 'fontName="Times-Italic"')

text = text.replace('fontSize=11,\n    leading=18', 'fontSize=12,\n    leading=18')
text = text.replace('fontSize=16,\n    leading=22', 'fontSize=16,\n    leading=24')
text = text.replace('fontSize=13,\n    leading=18', 'fontSize=14,\n    leading=21')
text = text.replace('fontSize=11.5,\n    leading=17', 'fontSize=14,\n    leading=21')
text = text.replace('fontSize=9.5', 'fontSize=10')
text = text.replace('project_report_GCOEK.pdf', 'mini_project_report_HireMind.pdf')

lines = text.split('\n')
# Find the start of build_story()
for i, line in enumerate(lines):
    if line.startswith('def build_story('):
        header_lines = lines[:i]
        break

header = '\n'.join(header_lines) + '\n'

script_logic = '''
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

    lines = [l.strip() for l in text.split('\\n') if l.strip()]
    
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
'''

with open('generate_mini_hiremind_report.py', 'w', encoding='utf-8') as f:
    f.write(header + script_logic)
