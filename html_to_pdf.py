import os
from xhtml2pdf import pisa

source_html = "project_report.html"
output_pdf = "project_report_styled.pdf"

with open(source_html, "r", encoding="utf-8") as f:
    html_content = f.read()

# Make sure images load via absolute file paths
# xhtml2pdf sometimes needs relative paths or absolute file paths
artifact_dir = r"C:\Users\Admin\.gemini\antigravity-ide\brain\9ed76de9-1164-44c6-8751-beb96d6e38af"
# The HTML currently uses: src="file:///C:/Users/Admin/..."
# xhtml2pdf might prefer just the path "C:/Users/..." without "file:///"
html_content = html_content.replace('src="file:///', 'src="')

with open(output_pdf, "wb") as pdf_out:
    pisa_status = pisa.CreatePDF(
        html_content,
        dest=pdf_out
    )

if pisa_status.err:
    print("Error creating PDF")
else:
    print("PDF successfully created: " + os.path.abspath(output_pdf))
