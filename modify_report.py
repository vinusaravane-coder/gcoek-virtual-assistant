import os
import textwrap

def process():
    with open("generate_report.py", "r", encoding="utf-8") as f:
        text = f.read()

    # 1. Fonts and Spacing
    text = text.replace('fontName="Helvetica"', 'fontName="Times-Roman"')
    text = text.replace('fontName="Helvetica-Bold"', 'fontName="Times-Bold"')
    text = text.replace('fontName="Helvetica-Oblique"', 'fontName="Times-Italic"')
    
    text = text.replace('fontSize=11,\n    leading=18', 'fontSize=12,\n    leading=18')
    text = text.replace('fontSize=16,\n    leading=22', 'fontSize=16,\n    leading=24')
    text = text.replace('fontSize=13,\n    leading=18', 'fontSize=14,\n    leading=21')
    text = text.replace('fontSize=11.5,\n    leading=17', 'fontSize=14,\n    leading=21')
    text = text.replace('fontSize=9.5', 'fontSize=10')
    
    # 2. Output file
    text = text.replace('OUTPUT = "project_report_GCOEK.pdf"', 'OUTPUT = "mini_project_report_GCOEK.pdf"')
    
    # 3. Chapter Headings mapping
    replacements = {
        "1.1 Background of the Domain": "1.1 Need for Research",
        "1.2 Relevance of the Problem": "1.2 Major Challenges",
        "1.4 Project Objectives": "1.3 Objectives",
        "2.1 Existing Solutions and Their Limitations": "2.1 Categorization and Description of Existing Work",
        "2.2 Identification of Gaps": "2.2 Research Gaps and Issues Identified",
        "CHAPTER 3 — SYSTEM DESIGN / METHODOLOGY": "CHAPTER 3 — METHODOLOGY USED",
        "1.3 Problem Statement": "3.1 Problem Statement",
        "3.1 Overall System Architecture": "3.3 Workflow / System Architecture",
        "3.3 Tools, Languages, Modules & I/O Structure": "3.4 Model Description",
        "CHAPTER 4 — IMPLEMENTATION": "CHAPTER 4 — RESULTS AND ANALYSIS",
        "4.1 Module-wise Implementation Details": "4.1 Experimental Setup",
        "CHAPTER 5 — RESULTS AND TESTING": "",
        "5.1 Test Cases and Test Results": "4.3 Experimental Results",
        "Table 5.3: Performance Test Results": "4.4 Performance Analysis",
        "CHAPTER 6 — CONCLUSION AND FUTURE SCOPE": "CHAPTER 5 — CONCLUSION AND FUTURE WORK",
        "CHAPTER 7 — REFERENCES": "CHAPTER 6 — REFERENCES (IEEE FORMAT)"
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
        
    # Table of contents rewriting using strict string replace
    toc_start = text.find('toc_data = [')
    toc_end = text.find('    ]', toc_start) + 5
    
    new_toc = textwrap.dedent('''\
    toc_data = [
            ["Sr. No.", "Title", "Page"],
            ["-", "Certificate", "ii"],
            ["-", "Abstract", "iii"],
            ["-", "Table of Contents", "iv"],
            ["-", "List of Figures", "v"],
            ["-", "List of Tables", "v"],
            ["Chapter 1", "Introduction", "1"],
            ["1.1", "Need for Research", "1"],
            ["1.2", "Major Challenges", "3"],
            ["1.3", "Objectives", "6"],
            ["Chapter 2", "Literature Survey", "9"],
            ["2.1", "Categorization and Description of Existing Work", "9"],
            ["2.2", "Research Gaps and Issues Identified", "10"],
            ["Chapter 3", "Methodology Used", "12"],
            ["3.1", "Problem Statement", "12"],
            ["3.2", "Dataset Details", "13"],
            ["3.3", "Workflow / System Architecture", "16"],
            ["3.4", "Model Description", "18"],
            ["Chapter 4", "Results and Analysis", "21"],
            ["4.1", "Experimental Setup", "21"],
            ["4.2", "Parameter Metrics", "24"],
            ["4.3", "Experimental Results", "27"],
            ["4.4", "Performance Analysis", "28"],
            ["Chapter 5", "Conclusion and Future Work", "30"],
            ["Chapter 6", "References (IEEE Format)", "32"],
        ]''')
    
    text = text[:toc_start] + new_toc + text[toc_end:]
    
    # Fix toc_tbl_data loop logic
    text = text.replace('ch_rows = {0, 4, 11, 15, 20, 24, 27, 30, 32}', 'ch_rows = {0, 6, 10, 13, 18, 23, 24}')
    
    with open("generate_mini_report.py", "w", encoding="utf-8") as f:
        f.write(text)

if __name__ == "__main__":
    process()
