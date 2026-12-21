import uuid
import json
import os
import PyPDF2
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash
from flask_login import current_user, login_required, login_user, logout_user, LoginManager
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
load_dotenv()

from models import db, User, Message, Feedback, Ticket, Document, StudyPlan, UploadedNote, QuizHistory, WeakTopic, FAQ, Subject, Attendance, Marks, ExamSchedule, Semester, UploadedDocument, Syllabus
from chatbot import bot
from llm_client import generate_response, generate_study_plan, generate_mcq_quiz, generate_viva_questions, summarize_text

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chatbot.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = "login_user_route"
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route("/")
def index():
    if not current_user.is_authenticated:
        return redirect(url_for('login_user_route'))
    return render_template("index.html", user=current_user)

@app.route("/login/user", methods=["GET", "POST"])
def login_user_route():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password) and user.role != "admin":
            login_user(user)
            return redirect(url_for("index"))
        flash("Invalid student username or password", "error")
    return render_template("login_user.html")

@app.route("/login/admin", methods=["GET", "POST"])
def login_admin_route():
    if current_user.is_authenticated:
        if current_user.role == "admin":
            return redirect(url_for("admin_dashboard"))
        else:
            logout_user()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username, role="admin").first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("admin_dashboard"))
        flash("Invalid administrative credentials", "error")
    return render_template("login_admin.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        display_name = request.form.get("display_name", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        roll_no = request.form.get("roll_no", "").strip()
        department = request.form.get("department", "").strip()
        academic_year = request.form.get("academic_year", "").strip()
        
        if password != confirm_password:
            flash("Passwords do not match", "error")
        elif User.query.filter_by(username=username).first():
            flash("Username already exists", "error")
        else:
            user = User(
                username=username, 
                display_name=display_name,
                roll_no=roll_no,
                department=department,
                academic_year=academic_year
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("index"))
    return render_template("register.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login_user_route"))

@app.route("/admin_dashboard")
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash("You do not have administrative access.", "error")
        return redirect(url_for("index"))
    
    users = User.query.all()
    tickets = Ticket.query.filter_by(status='Open').order_by(Ticket.timestamp.desc()).all()
    metrics = {
        'total_users': len(users),
        'total_messages': Message.query.count(),
        'total_feedback': Feedback.query.count()
    }
    recent_feedbacks = Feedback.query.order_by(Feedback.id.desc()).limit(10).all()
    
    # Extract most asked questions / recent user queries to display in admin dashboard monitor
    recent_queries = Message.query.filter_by(role='user').order_by(Message.id.desc()).limit(15).all()
    
    return render_template("admin_dashboard.html", users=users, metrics=metrics, feedbacks=recent_feedbacks, tickets=tickets, recent_queries=recent_queries)

@app.route("/api/session", methods=["POST"])
def api_session():
    return jsonify({"session_id": str(uuid.uuid4())})

@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.json
    message = data.get("message", "")
    session_id = data.get("session_id", str(uuid.uuid4()))
    
    if current_user.is_authenticated:
        new_msg = Message(session_id=session_id, user_id=current_user.id, role="user", text=message)
        db.session.add(new_msg)
        db.session.commit()
        
    ai = bot.respond(message, session_id)
    
    # Intercept fallback with LLM Integration
    if ai.get("unknown", False) or ai["source"] == "fallback":
        # Extract last 10 messages from session to build conversational memory
        context_query = Message.query.filter_by(session_id=session_id).order_by(Message.id.desc()).limit(11).all()
        # Strip the current message and reverse to chronological
        context_msgs = context_query[1:] if current_user.is_authenticated else []
        context_msgs.reverse()
        
        hist = [{"role": m.role, "text": m.text} for m in context_msgs]
        
        # Construct User/ERP Context
        user_context_payload = None
        if current_user.is_authenticated:
            user_context_payload = {
                "name": current_user.display_name or current_user.username,
                "roll_no": current_user.roll_no,
                "department": current_user.department,
                "academic_year": current_user.academic_year
            }
            
            # Add ERP Academic Data
            attendances = Attendance.query.filter_by(user_id=current_user.id).all()
            marks = Marks.query.filter_by(user_id=current_user.id).all()
            erp_data = []
            for att in attendances:
                sub = Subject.query.get(att.subject_id)
                if sub:
                    pct = (att.attended / att.total * 100) if att.total > 0 else 0
                    erp_data.append(f"Subject: {sub.name} ({sub.code}) | Attendance: {att.attended}/{att.total} ({pct:.1f}%)")
            for mk in marks:
                sub = Subject.query.get(mk.subject_id)
                if sub:
                    erp_data.append(f"Marks for {sub.name}: MSE={mk.mse_marks}/30, ESE={mk.ese_marks}/70")
                    
            if erp_data:
                user_context_payload["erp_academic_data"] = "; ".join(erp_data)
            
        # Pull Knowledge Base Documents
        docs = [d.content for d in Document.query.order_by(Document.timestamp.desc()).limit(10).all()]
        
        # Pull syllabus chunks if relevant
        syllabus_chunks = retrieve_syllabus_context(message)
        docs.extend(syllabus_chunks)
        
        # Pull dynamic FAQs into memory
        faqs = FAQ.query.all()
        for f in faqs:
            docs.append(f"FAQ ({f.category}): Q: {f.question} A: {f.answer}")
            
        llm_reply = generate_response(message, hist, user_context=user_context_payload, documents=docs)
        
        # Ticket Detection Logic
        import re
        ticket_match = re.search(r'\[TICKET_CREATED:\s*(.*?)\]', llm_reply)
        if ticket_match and current_user.is_authenticated:
            issue_desc = ticket_match.group(1)
            new_ticket = Ticket(user_id=current_user.id, description=issue_desc)
            db.session.add(new_ticket)
            db.session.commit()
            # Strip the internal code from the final reply
            llm_reply = re.sub(r'\[TICKET_CREATED:.*?\]', '', llm_reply).strip()

        ai = {"reply": llm_reply, "source": "gemini"}
    
    if current_user.is_authenticated:
        bot_msg = Message(session_id=session_id, user_id=current_user.id, role="assistant", text=ai["reply"], source=ai["source"])
        db.session.add(bot_msg)
        db.session.commit()
        
    return jsonify({"reply": ai["reply"], "source": ai["source"], "session_id": session_id})

@app.route("/api/health")
def api_health():
    return jsonify({"ok": True})

@app.route("/api/topics")
def api_topics():
    return jsonify({
        "topics": [
            "Admission Process", "Required Documents", "Fee Structure", 
            "CAP Rounds Guidance", "Eligibility Criteria", "Placement Opportunities"
        ]
    })

@app.route("/api/faqs")
def api_faqs():
    faqs = FAQ.query.all()
    grouped = {}
    for f in faqs:
        if f.category not in grouped:
            grouped[f.category] = []
        grouped[f.category].append({"q": f.question, "a": f.answer})
    return jsonify({"faqs": grouped})

@app.route("/api/metrics")
def api_metrics():
    return jsonify({
        "active_sessions": db.session.query(Message.session_id).distinct().count(),
        "total_messages": Message.query.count(),
        "total_feedback": Feedback.query.count(),
        "open_tickets": Ticket.query.filter_by(status='Open').count()
    })

@app.route("/api/admin/tickets")
@login_required
def api_admin_tickets():
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    tickets = Ticket.query.order_by(Ticket.timestamp.desc()).all()
    user_map = {u.id: u.display_name for u in User.query.all()}
    return jsonify({
        "tickets": [{
            "id": t.id,
            "user": user_map.get(t.user_id, "Unknown"),
            "desc": t.description,
            "status": t.status,
            "time": t.timestamp.isoformat()
        } for t in tickets]
    })

@app.route("/api/admin/upload-doc", methods=["POST"])
@login_required
def api_admin_upload_doc():
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    data = request.json
    filename = data.get("filename", "Manual Entry")
    content = data.get("content")
    if not content:
        return jsonify({"error": "No content"}), 400
    
    new_doc = Document(filename=filename, content=content)
    db.session.add(new_doc)
    db.session.commit()
    return jsonify({"ok": True})

@app.route("/api/admin/faq", methods=["POST"])
@login_required
def api_admin_faq():
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    data = request.json
    category = data.get("category", "General")
    question = data.get("question")
    answer = data.get("answer")
    if not question or not answer:
        return jsonify({"error": "Missing fields"}), 400
        
    new_faq = FAQ(category=category, question=question, answer=answer)
    db.session.add(new_faq)
    db.session.commit()
    return jsonify({"ok": True})

@app.route("/api/admin/refresh-site", methods=["POST"])
@login_required
def api_admin_refresh_site():
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
    try:
        from scraper import run_scraper_pipeline
        success = run_scraper_pipeline(db.session)
        return jsonify({"ok": success})
    except Exception as e:
        print(f"Error during GCOEK scraping refresh: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/webhook/whatsapp", methods=["POST"])
def webhook_whatsapp():
    # Scaffold for future Twilio integration
    return "OK", 200

@app.route("/api/rating", methods=["POST"])
def api_rating():
    data = request.json
    session_id = data.get("session_id")
    helpful = data.get("helpful")
    if current_user.is_authenticated:
        fb = Feedback(session_id=session_id, user_id=current_user.id, helpful=helpful, text=data.get("reply_preview"))
        db.session.add(fb)
        db.session.commit()
    return jsonify({"success": True})

@app.route("/api/feedback", methods=["POST"])
def api_feedback():
    data = request.json
    if current_user.is_authenticated:
        fb = Feedback(session_id=data.get("session_id"), user_id=current_user.id, text=data.get("message"))
        db.session.add(fb)
        db.session.commit()
    return jsonify({"success": True})

# --- ERP Dashboard Removed ---

# --- Study Companion Routes ---

def _detect_weak_topics_from_chat(user_id):
    try:
        # Fetch user's recent chat messages
        messages = Message.query.filter_by(user_id=user_id, role="user").order_by(Message.id.desc()).limit(30).all()
        if not messages:
            return
        
        chat_text = " ".join([m.text for m in messages]).lower()
        
        # Mapping key academic domains and subjects to dynamic keywords
        academic_keywords = {
            "Database Management Systems (DBMS)": ["dbms", "database", "sql", "query", "normalization", "transaction", "acid", "relational"],
            "Operating Systems (OS)": ["os", "operating system", "thread", "process", "semaphore", "deadlock", "paging", "scheduling"],
            "Theory of Computation (TOC)": ["toc", "automata", "cfg", "dfa", "nfa", "turing machine", "regular expression", "pumping lemma"],
            "Computer Networks (CN)": ["network", "tcp", "udp", "ip address", "routing", "osi model", "dns", "ethernet"],
            "Artificial Intelligence & ML": ["ai", "machine learning", "neural network", "regression", "classification", "deep learning", "supervised"]
        }
        
        for topic, keywords in academic_keywords.items():
            match_count = sum(1 for kw in keywords if kw in chat_text)
            if match_count >= 2:  # Found multiple references/doubts on this subject
                existing = WeakTopic.query.filter_by(user_id=user_id, topic=topic).first()
                if not existing:
                    db.session.add(WeakTopic(user_id=user_id, topic=topic))
        db.session.commit()
    except Exception as e:
        print("Error during chat analysis for weak topics:", e)

@app.route("/study")
@login_required
def study_dashboard():
    # Dynamically scan user's chats to extract weak topics before loading dashboard
    _detect_weak_topics_from_chat(current_user.id)

    # Pass user's plans, quizzes, and notes to template
    raw_plans = StudyPlan.query.filter_by(user_id=current_user.id).order_by(StudyPlan.created_at.desc()).all()
    quizzes = QuizHistory.query.filter_by(user_id=current_user.id).order_by(QuizHistory.created_at.desc()).all()
    notes = UploadedNote.query.filter_by(user_id=current_user.id).order_by(UploadedNote.created_at.desc()).all()
    weak_topics = WeakTopic.query.filter_by(user_id=current_user.id).order_by(WeakTopic.detected_at.desc()).all()
    
    # Pre-parse plans JSON for beautiful rendering in Jinja
    plans = []
    for p in raw_plans:
        try:
            parsed = json.loads(p.plan_data)
        except Exception:
            parsed = {"topic": p.topic, "days": []}
        plans.append({
            "id": p.id,
            "topic": p.topic,
            "days": p.days,
            "created_at": p.created_at,
            "plan_data": parsed
        })

    return render_template("study_dashboard.html", 
                           plans=plans, quizzes=quizzes, notes=notes, weak_topics=weak_topics)

@app.route("/api/study/plan", methods=["POST"])
@login_required
def api_study_plan():
    data = request.json
    topic = data.get("topic", "")
    days = data.get("days", 7)
    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    
    plan_json = generate_study_plan(topic, days)
    new_plan = StudyPlan(user_id=current_user.id, topic=topic, days=days, plan_data=plan_json)
    db.session.add(new_plan)
    db.session.commit()
    
    return jsonify({"success": True, "plan_id": new_plan.id, "plan": json.loads(plan_json)})

@app.route("/api/study/quiz", methods=["POST"])
@login_required
def api_study_quiz():
    data = request.json
    topic = data.get("topic", "")
    difficulty = data.get("difficulty", "medium")
    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    
    quiz_json = generate_mcq_quiz(topic, difficulty)
    return jsonify({"success": True, "quiz": json.loads(quiz_json)})

@app.route("/api/study/quiz/submit", methods=["POST"])
@login_required
def api_study_quiz_submit():
    data = request.json
    topic = data.get("topic", "")
    score = data.get("score", 0)
    total = data.get("total", 5)
    difficulty = data.get("difficulty", "medium")
    
    new_quiz = QuizHistory(user_id=current_user.id, topic=topic, score=score, total=total, difficulty=difficulty)
    db.session.add(new_quiz)
    
    if score / total < 0.5:
        # Save as weak topic if scored less than 50%
        existing_weak = WeakTopic.query.filter_by(user_id=current_user.id, topic=topic).first()
        if not existing_weak:
            db.session.add(WeakTopic(user_id=current_user.id, topic=topic))
            
    db.session.commit()
    return jsonify({"success": True})

@app.route("/api/study/viva", methods=["POST"])
@login_required
def api_study_viva():
    data = request.json
    topic = data.get("topic", "")
    if not topic:
        return jsonify({"error": "Topic is required"}), 400
    
    viva_json = generate_viva_questions(topic)
    return jsonify({"success": True, "viva": json.loads(viva_json)})

@app.route("/api/study/upload", methods=["POST"])
@login_required
def api_study_upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
        
    if file and file.filename.endswith('.pdf'):
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
                
            # Limit text length to avoid token limits (approx top 4000 chars)
            text_to_summarize = text[:10000]
            summary = summarize_text(text_to_summarize)
            
            note = UploadedNote(user_id=current_user.id, filename=secure_filename(file.filename), summary=summary)
            db.session.add(note)
            db.session.commit()
            
            return jsonify({"success": True, "summary": summary, "filename": file.filename})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
            
    return jsonify({"error": "Only PDFs are supported"}), 400

# ==========================================
# AI&DS SYLLABUS RETRIEVAL & MANAGEMENT CORE
# ==========================================

def process_syllabus_pdf(filepath, subject_id, uploaded_document_id):
    import PyPDF2
    import re
    from models import Syllabus, db
    
    # Extract raw text
    reader = PyPDF2.PdfReader(filepath)
    full_text = ""
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text:
            full_text += f"\n{page_text}"
            
    # Normalize newline characters
    full_text = re.sub(r'\r\n', '\n', full_text)
    
    # Try to segment the text by Units/Modules
    # Matches common headings like: Unit I, Unit 1, Module I, Module 1, Unit - 1, Unit-I, Chapter 1
    unit_pattern = r'(?i)\b(unit|module|chapter)\b\s*[-:]?\s*([0-9a-f-ivx]+)'
    
    matches = list(re.finditer(unit_pattern, full_text))
    chunks = []
    
    if len(matches) >= 2:
        # Segment by unit matches
        for idx, match in enumerate(matches):
            start = match.start()
            end = matches[idx+1].start() if idx + 1 < len(matches) else len(full_text)
            
            unit_label = match.group(0).strip()
            unit_num_str = match.group(2).strip()
            
            # Extract content of this segment
            chunk_content = full_text[start:end].strip()
            
            chunks.append({
                "unit_number_str": unit_num_str,
                "unit_title": unit_label,
                "content": chunk_content
            })
    else:
        # Fallback to page-based chunking if headings aren't clear
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text and page_text.strip():
                chunks.append({
                    "unit_number_str": str(i+1),
                    "unit_title": f"Syllabus Part {i+1}",
                    "content": page_text.strip()
                })
                
    # Insert chunks into the Syllabus database table
    Syllabus.query.filter_by(subject_id=subject_id).delete()
    db.session.commit()
    
    for idx, chunk in enumerate(chunks):
        # Roman numeral mapping helper
        val = None
        s = chunk["unit_number_str"].upper()
        roman_map = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10}
        if s in roman_map:
            val = roman_map[s]
        else:
            try:
                val = int(s)
            except ValueError:
                val = None
                
        syllabus_entry = Syllabus(
            subject_id=subject_id,
            uploaded_document_id=uploaded_document_id,
            unit_number=val,
            unit_title=chunk["unit_title"],
            content=chunk["content"],
            chunk_index=idx
        )
        db.session.add(syllabus_entry)
        
    db.session.commit()
    return full_text

def retrieve_syllabus_context(query_text):
    query_lower = query_text.lower()
    from models import Subject, Syllabus, Semester
    
    syllabus_indicators = ["syllabus", "subject", "semester", "unit", "module", "curriculum", "course", "credits", "study"]
    has_indicator = any(ind in query_lower for ind in syllabus_indicators)
    
    subjects = Subject.query.filter_by(branch='AI&DS').all()
    matched_subject_ids = []
    for sub in subjects:
        if sub.code.lower() in query_lower or (len(sub.name) > 3 and sub.name.lower() in query_lower):
            matched_subject_ids.append(sub.id)
            
    import re
    sem_match = re.search(r'\b(semester|sem)\b\s*([1-8])', query_lower)
    matched_semester_num = None
    if sem_match:
        matched_semester_num = int(sem_match.group(2))
        
    if not matched_subject_ids and not matched_semester_num and not has_indicator:
        return []
        
    chunks = []
    
    # 1. Pull subjects list if semester is asked
    if matched_semester_num:
        sem = Semester.query.filter_by(number=matched_semester_num).first()
        if sem:
            subjects_in_sem = Subject.query.filter_by(semester_id=sem.id, branch='AI&DS').all()
            if subjects_in_sem:
                sub_names = [f"{s.name} ({s.code}) [Credits: {s.credits}]" for s in subjects_in_sem]
                chunks.append(f"Official GCOEK Syllabus | Semester {matched_semester_num} Subjects List for AI&DS branch: {', '.join(sub_names)}")
                
    # 2. Pull subject chunks if subjects matched
    if matched_subject_ids:
        syllabus_records = Syllabus.query.filter(Syllabus.subject_id.in_(matched_subject_ids)).order_by(Syllabus.chunk_index).all()
        for rec in syllabus_records:
            sub = Subject.query.get(rec.subject_id)
            chunks.append(f"Syllabus for {sub.name} ({sub.code}) | {rec.unit_title or 'Unit'}: {rec.content}")
            
    # 3. Pull keyword search over all Syllabus chunks if keywords match
    stop_words = {"what", "is", "the", "a", "an", "of", "and", "in", "to", "for", "on", "with", "at", "by", "from", "how", "syllabus", "unit", "explain", "show", "tell"}
    words = [w.strip("?,.!") for w in query_lower.split() if w.strip("?,.!") not in stop_words and len(w) > 2]
    
    if words:
        all_syllabus = Syllabus.query.all()
        scored = []
        for s in all_syllabus:
            sub = Subject.query.get(s.subject_id)
            content_lower = s.content.lower()
            score = 0
            for w in words:
                if w in content_lower:
                    score += 1
                if s.unit_title and w in s.unit_title.lower():
                    score += 2
                if w in sub.name.lower():
                    score += 3
            if score > 0:
                scored.append((score, s, sub))
        scored.sort(key=lambda x: x[0], reverse=True)
        for score, s, sub in scored[:4]:
            chunks.append(f"Syllabus Details (Subject: {sub.name} - {sub.code}) | {s.unit_title or 'Module'}: {s.content}")
            
    seen = set()
    unique_chunks = []
    for c in chunks:
        if c not in seen:
            seen.add(c)
            unique_chunks.append(c)
            
    return unique_chunks[:6]

# Student Syllabus Explorer Page
@app.route("/syllabus")
@login_required
def student_syllabus():
    semesters = Semester.query.order_by(Semester.number).all()
    subjects = Subject.query.filter_by(branch='AI&DS').all()
    return render_template("syllabus.html", semesters=semesters, subjects=subjects)

# Admin upload new syllabus
@app.route("/api/admin/syllabus/upload", methods=["POST"])
@login_required
def api_admin_syllabus_upload():
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
        
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
        
    semester_num = int(request.form.get("semester_num", 1))
    academic_year = request.form.get("academic_year", "")
    subject_name = request.form.get("subject_name", "")
    subject_code = request.form.get("subject_code", "")
    
    if not subject_name or not subject_code or not academic_year:
        return jsonify({"error": "All fields are required"}), 400
        
    if file and file.filename.endswith('.pdf'):
        try:
            # Check uploads folder exists
            upload_dir = os.path.join(app.root_path, 'uploads', 'syllabus')
            os.makedirs(upload_dir, exist_ok=True)
            
            filename = secure_filename(file.filename)
            base_name, ext = os.path.splitext(filename)
            unique_filename = f"{base_name}_{uuid.uuid4().hex[:6]}{ext}"
            filepath = os.path.join(upload_dir, unique_filename)
            file.save(filepath)
            
            # Find or seed semester
            sem = Semester.query.filter_by(number=semester_num).first()
            if not sem:
                sem = Semester(number=semester_num, name=f"Semester {semester_num}")
                db.session.add(sem)
                db.session.commit()
                
            # Find or create subject
            sub = Subject.query.filter_by(code=subject_code).first()
            if not sub:
                sub = Subject(name=subject_name, code=subject_code, branch='AI&DS', semester_id=sem.id, credits=3)
                db.session.add(sub)
                db.session.commit()
            else:
                sub.name = subject_name
                sub.semester_id = sem.id
                sub.branch = 'AI&DS'
                db.session.commit()
                
            # Create UploadedDocument
            doc = UploadedDocument(
                filename=filename,
                filepath=filepath,
                branch='AI&DS',
                semester_num=semester_num,
                subject_code=subject_code,
                academic_year=academic_year
            )
            db.session.add(doc)
            db.session.commit()
            
            # Process PDF and chunk split
            extracted_text = process_syllabus_pdf(filepath, sub.id, doc.id)
            doc.extracted_text = extracted_text
            db.session.commit()
            
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            return jsonify({"error": str(e)}), 500
            
    return jsonify({"error": "Only PDFs are supported"}), 400

# Admin delete syllabus PDF and drops chunks
@app.route("/api/admin/syllabus/delete/<int:doc_id>", methods=["POST"])
@login_required
def api_admin_syllabus_delete(doc_id):
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
        
    doc = UploadedDocument.query.get_or_404(doc_id)
    try:
        # Delete associated chunks
        Syllabus.query.filter_by(uploaded_document_id=doc.id).delete()
        
        # Delete file from filesystem
        if os.path.exists(doc.filepath):
            os.remove(doc.filepath)
            
        db.session.delete(doc)
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Admin reindex existing syllabus PDF
@app.route("/api/admin/syllabus/reindex/<int:doc_id>", methods=["POST"])
@login_required
def api_admin_syllabus_reindex(doc_id):
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
        
    doc = UploadedDocument.query.get_or_404(doc_id)
    sub = Subject.query.filter_by(code=doc.subject_code).first()
    if not sub:
        return jsonify({"error": "Subject not found for code " + doc.subject_code}), 404
        
    try:
        extracted_text = process_syllabus_pdf(doc.filepath, sub.id, doc.id)
        doc.extracted_text = extracted_text
        db.session.commit()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# List uploaded syllabus documents
@app.route("/api/admin/syllabus/list", methods=["GET"])
@login_required
def api_admin_syllabus_list():
    if current_user.role != 'admin':
        return jsonify({"error": "Unauthorized"}), 403
        
    docs = UploadedDocument.query.filter_by(branch='AI&DS').order_by(UploadedDocument.created_at.desc()).all()
    out = []
    for d in docs:
        sub = Subject.query.filter_by(code=d.subject_code).first()
        out.append({
            "id": d.id,
            "filename": d.filename,
            "semester": d.semester_num,
            "subject_name": sub.name if sub else d.subject_code,
            "subject_code": d.subject_code,
            "academic_year": d.academic_year
        })
    return jsonify({"docs": out})

# Stream / download a syllabus PDF file
@app.route("/api/syllabus/download/<int:doc_id>", methods=["GET"])
def api_syllabus_download(doc_id):
    doc = UploadedDocument.query.get_or_404(doc_id)
    try:
        from flask import send_file
        return send_file(doc.filepath, as_attachment=True, download_name=doc.filename)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    with app.app_context():
        # Ensure new models are created without dropping existing ones
        db.create_all()
        
        # Seed Semester objects 1 through 8
        for i in range(1, 9):
            if not Semester.query.filter_by(number=i).first():
                sem = Semester(number=i, name=f"Semester {i}")
                db.session.add(sem)
        db.session.commit()
        
        if not User.query.filter_by(username='admin').first():
            u = User(username='admin', role='admin', display_name='Administrator')
            u.set_password('admin')
            db.session.add(u)
            db.session.commit()
            
        if not User.query.filter_by(username='admin123').first():
            u = User(username='admin123', role='admin', display_name='Administrator')
            u.set_password('admin123')
            db.session.add(u)
            db.session.commit()
    app.run(debug=True)
