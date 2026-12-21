import os

content = open('generate_report.py', 'r', encoding='utf-8').read()
# Replace emoji print lines with ASCII-safe versions
content = content.replace(
    'print(f"\\n\\u2705  PDF saved \\u2192 {os.path.abspath(OUTPUT)}")',
    'print("PDF saved: " + os.path.abspath(OUTPUT))'
)
content = content.replace(
    'print("Building PDF report \u2026")',
    'print("Building PDF report...")'
)
open('generate_report.py', 'w', encoding='utf-8').write(content)
print("Fixed.")
