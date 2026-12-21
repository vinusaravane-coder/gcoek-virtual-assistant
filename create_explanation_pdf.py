import markdown
from xhtml2pdf import pisa
import os

md_text = """
# Project Explanation: AI-Powered College Information Chatbot

## 1. Project Overview (What is it?)
This project is an **AI-Powered College Information Chatbot and Academic Companion** built specifically for the Government College of Engineering, Kolhapur (GCOEK). 

It is not just a simple question-and-answer bot. It is a **full-stack web application** (with student and admin logins) that acts as a 24/7 virtual assistant for students.

## 2. What is the Use? (Key Features & Use Cases)

* **24/7 College Enquiry (The Chatbot):** Students and parents can ask questions about admission processes, CAP rounds, fee structures, departments, and campus facilities at any time. It supports English, Hindi, and Marathi natively.
* **Study Companion (Academic Support):** Students can generate personalized study plans, practice MCQ quizzes, generate Viva/Interview questions for any topic, and upload their PDF notes for the AI to summarize instantly.
* **Personalized ERP Tracking:** The system looks at the student's attendance and marks in the database. If a student asks, "Can I bunk tomorrow?", the bot calculates their attendance and strictly warns them if it will drop below 75%.
* **Syllabus Explorer:** Admins can upload official PDF syllabi. The system automatically breaks the PDFs down into units/chapters, and students can chat with the bot to ask exactly what is in specific units.
* **Admin Dashboard & Ticketing:** If a student has a serious issue (like a fee payment failure), the bot detects it and automatically raises a "Support Ticket" that the college administration can resolve.

## 3. Why Use These Specific Technologies? (The Architecture)
The project utilizes a **Hybrid AI Architecture** which is its strongest selling point.

### A. Google Gemini 2.5 Flash (Large Language Model)
* **What it does:** Handles complex, conversational, and dynamic queries. It powers the Study Companion.
* **Why use it?:** Traditional bots cannot understand spelling mistakes, complex sentences, or multiple languages. Gemini allows the bot to have a real, human-like "brain" and answer in regional languages (Marathi/Hindi) flawlessly.

### B. AIML (Artificial Intelligence Markup Language)
* **What it does:** Acts as the first layer of the chatbot. It uses pattern matching to instantly answer basic questions like "Hi", "What is the college fee?", or "Who is the Principal?".
* **Why use it?:** Using Gemini for every single question is slow and costs API money. AIML is **free, deterministic (always gives the exact approved answer), and instant (under 50 milliseconds)**. If AIML doesn't know the answer, it escalates the question to Gemini.

### C. Local Offline Fallback
* **What it does:** Uses keyword searching across college documents.
* **Why use it?:** If the internet goes down, or if the Gemini API breaks/hits a quota limit, **the project does not crash**. The local fallback takes over and provides offline answers. This proves the system is highly reliable.

### D. Python Flask & SQLite
* **What it does:** Flask runs the backend web server, and SQLite stores user accounts, passwords, chat history, and attendance records.
* **Why use it?:** Flask is lightweight and integrates perfectly with Python-based AI libraries. SQLite is a serverless database that is incredibly easy to deploy locally without expensive cloud servers.

## Summary
The project solves the problem of administrative overload at GCOEK. Instead of staff answering repetitive questions, the AI handles it 24/7 in multiple languages. The **Hybrid Architecture** (AIML for fast offline matching, Gemini for deep intelligence) ensures the system is cost-effective, smart, and highly resilient.
"""

# Convert markdown to html
html_text = markdown.markdown(md_text, extensions=['tables'])

# Add some basic CSS for formatting
html_content = f'''
<html>
<head>
<style>
    body {{
        font-family: "Times New Roman", serif;
        font-size: 13pt;
        line-height: 1.6;
        text-align: justify;
    }}
    h1 {{
        font-size: 18pt;
        font-weight: bold;
        text-align: center;
        margin-bottom: 20px;
    }}
    h2 {{
        font-size: 15pt;
        font-weight: bold;
        margin-top: 20px;
        border-bottom: 1px solid #000;
        padding-bottom: 5px;
    }}
    h3 {{
        font-size: 13pt;
        font-weight: bold;
        margin-top: 15px;
    }}
    ul {{
        margin-bottom: 15px;
    }}
    li {{
        margin-bottom: 8px;
    }}
</style>
</head>
<body>
{html_text}
</body>
</html>
'''

pdf_file = "Project_Explanation_Details.pdf"
with open(pdf_file, "wb") as pdf_out:
    pisa_status = pisa.CreatePDF(html_content, dest=pdf_out)

if pisa_status.err:
    print("Error creating PDF")
else:
    print("PDF successfully created: " + os.path.abspath(pdf_file))
