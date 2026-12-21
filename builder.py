import re

with open('generate_report.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

header_lines = lines[:283] # Grab up to build_story()
header = ''.join(header_lines).replace('project_report_GCOEK.pdf', 'project_report_HireMind.pdf')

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
    story.append(Paragraph("MINI PROJECT REPORT", S("pr", fontName="Helvetica-Bold", fontSize=13, alignment=TA_CENTER, textColor=STEEL, spaceAfter=6)))
    story.append(sp(6))
    story.append(Paragraph("HireMind — AI-Powered Interview Preparation System", S("pt", fontName="Helvetica-Bold", fontSize=19, alignment=TA_CENTER, textColor=NAVY, leading=28, spaceAfter=10)))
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
    # Also clean single digits on lines (page numbers)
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

with open('generate_hiremind_report.py', 'w', encoding='utf-8') as f:
    f.write(header + script_logic)
