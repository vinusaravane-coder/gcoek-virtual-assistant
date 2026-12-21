import os
import google.generativeai as genai

def get_local_chat_fallback(prompt, documents):
    prompt_lower = prompt.lower()
    
    # 1. Direct GCOEK Fact Matching
    if "fee" in prompt_lower or "cost" in prompt_lower or "charge" in prompt_lower:
        return (
            "🏦 **GCOEK Fee Structure (FY B.Tech):**\n\n"
            "* **Open / General Category:** ₹25,221 per year\n"
            "* **EBC / EWS (Boys):** ₹17,721 per year\n"
            "* **EBC / EWS (Girls), TFWS & OBC:** ₹10,221 per year\n"
            "* **SC / ST Category:** ₹1,796 per year\n\n"
            "*Note: All fees are subject to government regulations and university guidelines.*"
        )
    if "admission" in prompt_lower or "apply" in prompt_lower or "cap round" in prompt_lower or "cutoff" in prompt_lower:
        return (
            "📝 **GCOEK Admission & CAP Rounds:**\n\n"
            "Admissions are carried out strictly through the Centralized Admission Process (CAP) rounds conducted by the State Common Entrance Test Cell, Maharashtra.\n\n"
            "📞 **Admission Enquiry Helplines:**\n"
            "* +91 9422408403\n"
            "* +91 9890055075\n"
            "* +91 9970763374\n\n"
            "Our official college DTE Code is **6036**."
        )
    if "department" in prompt_lower or "course" in prompt_lower or "branch" in prompt_lower or "b.tech" in prompt_lower or "programme" in prompt_lower:
        return (
            "🎓 **GCOEK B.Tech Departments & Intake:**\n\n"
            "We offer 5 official B.Tech branches (each with an intake capacity of 60 students):\n"
            "1. **Computer Science & Engineering** (HOD: Dr. Bhushan S. Yelure)\n"
            "2. **Artificial Intelligence & Data Science** (HOD: Dr. Varsha P. Gaikwad)\n"
            "3. **Electrical Engineering**\n"
            "4. **Electronics & Telecommunication Engineering**\n"
            "5. **Mechanical & Automation Engineering**\n\n"
            "All programmes are affiliated with **Dr. Babasaheb Ambedkar Technological University (DBATU), Lonere**."
        )
    if "contact" in prompt_lower or "phone" in prompt_lower or "email" in prompt_lower or "address" in prompt_lower or "location" in prompt_lower:
        return (
            "📞 **GCOEK Official Contacts & Location:**\n\n"
            "* **Address:** University Road, Vidyanagar, Kolhapur, 416004, Maharashtra, India\n"
            "* **Phone:** +0231-2992900\n"
            "* **Email:** gcoekolhapur@gmail.com\n"
            "* **DTE Code:** 6036"
        )
    
    # 2. Search through knowledge base documents for best match
    best_doc = None
    best_score = 0
    
    # Remove common stop words for matching
    stop_words = {"what", "is", "the", "a", "an", "of", "and", "in", "to", "for", "on", "with", "at", "by", "from", "how", "gcoek", "college"}
    words = [w.strip("?,.!") for w in prompt_lower.split() if w.strip("?,.!") not in stop_words and len(w) > 2]
    
    if documents:
        for doc in documents:
            if not doc:
                continue
            doc_lower = doc.lower()
            score = 0
            for word in words:
                if word in doc_lower:
                    score += 1
            if score > best_score:
                best_score = score
                best_doc = doc
                
    if best_score >= 1 and best_doc:
        # Format the document a bit for display
        return f"📖 **Official GCOEK Information Source:**\n\n{best_doc}"
        
    # 3. Default response if absolutely no matches found
    return (
        "👋 Welcome to the Government College of Engineering, Kolhapur (GCOEK) Virtual Assistant!\n\n"
        "I am currently operating in **Offline Search Mode** due to an AI core connection limit.\n"
        "However, I can help you with core college information. Try asking about:\n"
        "* 🏦 **Fees Structure**\n"
        "* 📝 **Admission details & CAP Rounds**\n"
        "* 🎓 **B.Tech Departments & Courses**\n"
        "* 📞 **Helpline Contacts & Location**"
    )

def generate_response(prompt, context_messages=[], user_context=None, documents=[]):
    """
    context_messages: [{"role": "user", "text": "..."}, {"role": "assistant", "text": "..."}]
    user_context: dictionary containing personalized database fields for the current user.
    documents: list of strings representing extracted PDF text from admin dashboard.
    """
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is missing. Invoking local database knowledge base search.")
        return get_local_chat_fallback(prompt, documents)
    
    # Initialize the modern Gemini Client
    try:
        genai.configure(api_key=api_key)
        
        sys_instr = (
            "You are the GCOEK (Government College of Engineering, Kolhapur) Smart Admission Assistant and Virtual Counselor. "
            "Created to assist upcoming students and parents with the complete admission process, CAP rounds, fee structures, eligibility, and college inquiries. "
            "You must act strictly as a highly professional AI admission counselor for engineering students. "
            "MULTILINGUAL RULE: You must automatically detect the language of the user's prompt (English, Hindi, or Marathi). "
            "If they ask in Marathi or Hindi, you MUST reply entirely in that exact same language using the correct native script (Devanagari for Marathi/Hindi) or Romanized text if they use Romanized Hinglish/Marathi. "
            "Here is the core college context you MUST rely on: "
            "established in 2023 to redefine engineering education. "
            "Location: University Road, Vidyanagar, Kolhapur. 416004 (Maharashtra) India. "
            "Contact: +0231-2992900, Email: gcoekolhapur@gmail.com. "
            "Codes: DTE CODE - 6036 | AICTE CODE:1-43363660274 | AISHE CODE: C-70713. "
            "Leadership: Principal is Capt. (Dr.) N.P. Sonaje. Coordinator is Dr. Ranjit.K.Sawant. "
            "Administration includes Shri B Venugopal Reddy, IAS (Hon. Addl. Chief Secretary, Higher & Technical Education), Dr. Vinod Mohitkar (Director of Technical Education), and Dr. D. V. Jadhav (Joint Director, Regional Office Pune). "
            "Recent Achievements: Our E-Cell has secured Runner-Up in the Advanced Track – NEC 2025, IIT Bombay. "
            "Important Helplines: 112, 1800-891-4416, 181, 1930, 155260. "
            "Departments/Programmes: Computer Science & Engineering (Code: 603624210, HOD: Dr. Bhushan Sukumar Yelure), "
            "Artificial Intelligence & Data Science (Code: 603626310, HOD: Dr. Varsha Prabhakar Gaikwad), "
            "Electronics & Telecommunication Engineering (Code: 603637210), Mechanical & Automation Engineering (Code: 603661210), Electrical Engineering (Code: 603629310), and Science & Humanities. "
            "Fee Structure (FY B.Tech): Open/Gen: ₹25,221 | EBC/EWS (Boys): ₹17,721 | EBC/EWS (Girls) & TFWS/OBC: ₹10,221 | SC/ST: ₹1,796. "
            "Intake: Each program has an intake capacity of 60 students. "
            "Affiliation: Affiliated with Dr. Babasaheb Ambedkar Technological University (DBATU), Lonere. "
            "Admission Enquiry: Contact +91 9422408403, +91 9890055075, or +91 9970763374. "
            "Be extremely polite, concise, and helpful."
        )
 
        sys_instr += (
            "\n\nHELPDESK FEATURE: If the student explicitly states they have a severe technical issue, grievance, or complaint that requires human intervention (e.g. 'hostel room issue', 'fee portal bug', 'helpdesk report'), "
            "you MUST output EXACTLY the phrase `[TICKET_CREATED: <summary of issue>]` somewhere in your response, and assure them the Administration office has been notified!"
        )
 
        if user_context:
            sys_instr += (
                f"\n\nIMPORTANT CONTEXT: You are currently talking directly to a logged-in student named '{user_context.get('name', 'Student')}'. "
                f"Their Roll Number is '{user_context.get('roll_no', 'Unknown')}'. "
                f"They are studying in the '{user_context.get('department', 'Unknown')}' department, "
                f"enrolled in their '{user_context.get('academic_year', 'Unknown')}' academic year. "
            )
            if 'erp_academic_data' in user_context:
                sys_instr += (
                    f"\n\nPERSONALIZED ERP ACADEMIC DATA:\n{user_context['erp_academic_data']}\n"
                    "ERP ROLE: Use this academic data strictly if they ask about attendance, marks, bunking, or progress. "
                    "If they ask 'Can I bunk tomorrow?', calculate their exact percentage and strictly warn them if bunking drops them below 75%. "
                    "Identify their weak subjects based on marks and provide improvement suggestions and academic recommendations natively."
                )
            else:
                sys_instr += "If they ask about themselves, use this internal database knowledge to give a personalized and impressive answer."
             
        if documents:
            sys_instr += "\n\nCRITICAL KNOWLEDGE BASE & DYNAMIC FAQs:\n"
            for doc in documents:
                sys_instr += f"---\n{doc}\n---\n"
            sys_instr += "Use the above official knowledge base, admission info, and FAQs to accurately answer user questions. Provide clear step-by-step guidance, exact fee numbers, and personalized suggestions if appropriate."
             
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash', 
            system_instruction=sys_instr,
            generation_config={"temperature": 0.1, "top_p": 0.95}
        )
        
        # Format history map
        history = []
        for msg in context_messages:
            gemini_role = "user" if msg["role"] == "user" else "model"
            history.append({
                "role": gemini_role,
                "parts": [msg["text"]]
            })
             
         
        # Initiate the session securely
        chat = model.start_chat(history=history)
        response = chat.send_message(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API Error (Quota/Rate Limit). Invoking local database knowledge base search: {e}")
        return get_local_chat_fallback(prompt, documents)

def generate_study_plan(topic, days):
    from local_fallback import get_local_study_plan
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is missing. Invoking high-fidelity academic local fallback.")
        return get_local_study_plan(topic, days)
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name='gemini-2.5-flash')
    prompt = (
        f"Create a detailed, high-quality academic study plan for the topic: {topic} spanning {days} days. "
        "The plan must include daily schedules, subject priorities, revision reminders, and specific break suggestions (e.g. Pomodoro details). "
        "Return ONLY a valid JSON object matching the following structure exactly (do not output any other text or markdown block): "
        "{"
        f'  "topic": "{topic}",'
        f'  "days_count": {days},'
        '  "priorities": ["Priority subject area 1", "Priority subject area 2"],'
        '  "revision_reminders": ["Revision tip/reminder 1", "Revision tip/reminder 2"],'
        '  "break_suggestions": ["Break/well-being suggestion 1", "Break/well-being suggestion 2"],'
        '  "days": ['
        '    {'
        '      "day": 1,'
        '      "topics": ["subtopic A", "subtopic B"],'
        '      "activities": ["Study activity 1 (duration)", "Practice exercise 2"]'
        '    }'
        '  ]'
        '}'
    )
    try:
        res = model.generate_content(prompt)
        text = res.text.strip()
        if text.startswith("```json"): text = text[7:]
        if text.startswith("```"): text = text[3:]
        if text.endswith("```"): text = text[:-3]
        
        # Test if valid JSON
        import json
        json.loads(text.strip())
        return text.strip()
    except Exception as e:
        print("Study Plan Gemini API Error (Quota/Rate Limit). Invoking local fallback.", e)
        return get_local_study_plan(topic, days)

def generate_mcq_quiz(topic, difficulty):
    from local_fallback import get_local_mcq_quiz
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is missing. Invoking high-fidelity MCQ local fallback.")
        return get_local_mcq_quiz(topic, difficulty)
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name='gemini-2.5-flash')
    prompt = f"Create a 5-question multiple choice quiz on the topic: {topic} at a {difficulty} difficulty level. Return ONLY a valid JSON object with the following structure: {{\"quiz\": [{{\"question\": \"...\", \"options\": [\"A\", \"B\", \"C\", \"D\"], \"correct\": \"A\"}}]}}"
    try:
        res = model.generate_content(prompt)
        text = res.text.strip()
        if text.startswith("```json"): text = text[7:]
        if text.startswith("```"): text = text[3:]
        if text.endswith("```"): text = text[:-3]
        
        # Test if valid JSON
        import json
        json.loads(text.strip())
        return text.strip()
    except Exception as e:
        print("Quiz Gemini API Error (Quota/Rate Limit). Invoking local fallback.", e)
        return get_local_mcq_quiz(topic, difficulty)

def generate_viva_questions(topic):
    from local_fallback import get_local_viva_questions
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is missing. Invoking high-fidelity Viva local fallback.")
        return get_local_viva_questions(topic)
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name='gemini-2.5-flash')
    prompt = f"Generate 5 important Viva/Interview questions with brief answers for the topic: {topic}. Return ONLY a valid JSON object with structure: {{\"viva\": [{{\"question\": \"...\", \"answer\": \"...\"}}]}}"
    try:
        res = model.generate_content(prompt)
        text = res.text.strip()
        if text.startswith("```json"): text = text[7:]
        if text.startswith("```"): text = text[3:]
        if text.endswith("```"): text = text[:-3]
        
        # Test if valid JSON
        import json
        json.loads(text.strip())
        return text.strip()
    except Exception as e:
        print("Viva Gemini API Error (Quota/Rate Limit). Invoking local fallback.", e)
        return get_local_viva_questions(topic)

def summarize_text(text):
    from local_fallback import get_local_summary
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is missing. Invoking high-fidelity summarizer local fallback.")
        return get_local_summary(text)
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name='gemini-2.5-flash')
    prompt = f"Summarize the following notes. Extract important points and explain difficult topics simply. Notes: {text}"
    try:
        res = model.generate_content(prompt)
        return res.text
    except Exception as e:
        print("Summarize Gemini API Error (Quota/Rate Limit). Invoking local fallback.", e)
        return get_local_summary(text)
