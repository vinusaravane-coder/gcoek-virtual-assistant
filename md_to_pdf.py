import markdown
from xhtml2pdf import pisa
import os

md_file = "Mini_Project_Report.md"
pdf_file = "Mini_Project_Report.pdf"

with open(md_file, "r", encoding="utf-8") as f:
    md_text = f.read()

# Convert markdown to html
html_text = markdown.markdown(md_text, extensions=['tables'])

# Add some basic CSS for tables and formatting
html_content = f"""
<html>
<head>
<style>
    body {{
        font-family: "Times New Roman", serif;
        font-size: 12pt;
        line-height: 1.5;
        text-align: justify;
    }}
    h1 {{
        font-size: 16pt;
        font-weight: bold;
    }}
    h2, h3 {{
        font-size: 14pt;
        font-weight: bold;
    }}
    table {{
        border-collapse: collapse;
        width: 100%;
        font-size: 10pt;
    }}
    table, th, td {{
        border: 1px solid black;
    }}
    th, td {{
        padding: 8px;
        text-align: left;
    }}
</style>
</head>
<body>
{html_text}
</body>
</html>
"""

with open(pdf_file, "wb") as pdf_out:
    pisa_status = pisa.CreatePDF(html_content, dest=pdf_out)

if pisa_status.err:
    print("Error creating PDF")
else:
    print("PDF successfully created: " + os.path.abspath(pdf_file))
