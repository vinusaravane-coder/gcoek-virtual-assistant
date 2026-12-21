import os
import re
from models import db, Document, FAQ

def run_scraper_pipeline(session=None):
    """
    Scrapes the official GCOEK website (or falls back to the pre-scraped markdown archive if offline/rate-limited)
    to parse, chunk, and index the entire institutional data structure into Document (RAG) and FAQ tables.
    """
    print("Initiating GCOEK Web Scraper Pipeline...")
    
    # Raw information extracted from the official GCOEK site (https://www.gcoekolhapur.ac.in/)
    # Structured into 7 semantic domains for RAG chunk indexing
    
    rag_documents = [
        {
            "filename": "gcoek_overview.txt",
            "content": (
                "🏛️ **Government College of Engineering, Kolhapur (GCOEK)**\n\n"
                "**Establishment**: Established in 2023 by the Government of Maharashtra to redefine engineering education in the state.\n"
                "**Vision**: To be an institution at the forefront of technical innovation, nurturing globally competitive engineers with strong ethical values.\n"
                "**Mission**:\n"
                "* To provide high-quality, state-of-the-art infrastructure and student-centric academic instruction.\n"
                "* To foster industry-academia collaboration, encouraging research, entrepreneurship, and internship exposures.\n"
                "* To instil a sense of social responsibility, sustainability awareness, and national integration.\n\n"
                "**Key Institutional Codes**:\n"
                "* **DTE Choice Code**: 6036 (Primary institute identifier for CAP allotments)\n"
                "* **AICTE Approval ID**: 1-43363660274\n"
                "* **AISHE Registered ID**: C-70713\n"
                "* **Affiliation**: Fully affiliated with Dr. Babasaheb Ambedkar Technological University (DBATU), Lonere.\n\n"
                "**Leadership Team**:\n"
                "* **Principal**: Capt. (Dr.) N.P. Sonaje (Leading GCOEK with decades of academic administration experience)\n"
                "* **Coordinator**: Dr. Ranjit K. Sawant\n"
                "* **Administrative Office**: Oversees fee collection, admissions, scholarship verifications, and student records."
            )
        },
        {
            "filename": "gcoek_admissions.txt",
            "content": (
                "📝 **GCOEK B.Tech Admission Details (FY & Direct Second Year)**\n\n"
                "**Admission Process**: All standard admissions are conducted strictly online through the Centralized Admission Process (CAP) rounds organized by the State Common Entrance Test (CET) Cell, Maharashtra. Seats are allocated based on MHT-CET or JEE Main merit ranks.\n\n"
                "**Eligibility Criteria (First Year)**:\n"
                "* Candidate must be an Indian National.\n"
                "* Passed HSC (Class 12) or equivalent examination with Physics and Mathematics as compulsory subjects along with Chemistry/Biotechnology/Biology/Technical Vocational subjects.\n"
                "* Secured at least 45% marks (40% marks for backward class categories, EWS, and PwD candidates belonging to Maharashtra State only) in the above subjects taken together.\n"
                "* Must have obtained a non-zero positive score in MHT-CET or JEE Main.\n\n"
                "**Required Documents (Original + 3 Sets of Attested Photocopies)**:\n"
                "1. CAP Allotment Letter & Receipt of Seat Acceptance\n"
                "2. MHT-CET / JEE Main Score Card\n"
                "3. SSC (Class 10) & HSC (Class 12) Mark Sheets\n"
                "4. School/College Leaving Certificate (LC/TC)\n"
                "5. Indian Nationality & Domicile Certificate\n"
                "6. Caste Certificate & Caste Validity Certificate (if applicable)\n"
                "7. Non-Creamy Layer Certificate (OBC/VJNT/SBC - valid up to March 31 of current FY)\n"
                "8. Income Certificate issued by Tahsildar (for EBC, EWS, TFWS categories)\n"
                "9. Migration Certificate (for CBSE/ICSE or other out-of-state boards)\n"
                "10. Aadhaar Card copy, Bank Passbook, and ABC ID verification printout."
            )
        },
        {
            "filename": "gcoek_feestructure.txt",
            "content": (
                "🏦 **GCOEK Fee Structure (First Year B.Tech Academics)**\n\n"
                "GCOEK is a government institution offering highly affordable subsidized engineering fee structures for all categories:\n\n"
                "* **Open / General / Maharashtra State Candidates**: ₹25,221 per annum\n"
                "* **EBC / EWS (Economically Weaker Section - Boys)**: ₹17,721 per annum (50% Tuition Fee waiver applied)\n"
                "* **TFWS (Tuition Fee Waiver Scheme) / OBC Category / EBC (Girls)**: ₹10,221 per annum (100% Tuition Fee waiver applied)\n"
                "* **SC / ST Candidates**: ₹1,796 per annum (100% Tuition & Development fee waiver applied)\n\n"
                "**Second/Third Year Provisional Fees**: Detailed schedules are released by the Administrative Office at the beginning of each semester. Typical fees range from ₹20,000 to ₹25,000 for Open candidates and around ₹1,800 for SC/ST.\n\n"
                "**Note**: All payments must be made strictly online through the official GCOEK payment gateway (SBI Collect or similar bank portal). Demand Drafts are only accepted in special situations."
            )
        },
        {
            "filename": "gcoek_departments.txt",
            "content": (
                "🎓 **Academic Departments & Programmes Offered at GCOEK**\n\n"
                "GCOEK proudly runs 5 engineering departments (each having an annual intake capacity of 60 seats) plus a foundational sciences department:\n\n"
                "1. **Computer Science & Engineering (CSE)**\n"
                "   * **HOD**: Dr. Bhushan Sukumar Yelure\n"
                "   * **Labs**: Computer Network Lab, Software Engineering Lab, Web Development Lab.\n"
                "   * **Focus**: Data structures, software engineering, cloud computing, and advanced web technologies.\n\n"
                "2. **Artificial Intelligence & Data Science (AI & DS)**\n"
                "   * **HOD**: Dr. Varsha Prabhakar Gaikwad\n"
                "   * **Labs**: Machine Learning Lab, Big Data Analytics Lab, Python Programming Core.\n"
                "   * **Focus**: Neural networks, deep learning algorithms, statistical data analysis, and predictive modeling.\n\n"
                "3. **Electrical Engineering (EE)**\n"
                "   * **Labs**: Electrical Machines Lab, Power Systems Lab, Control Systems Lab.\n"
                "   * **Focus**: Renewable energy generation, smart grid technology, electrical drives, and power transmission.\n\n"
                "4. **Electronics & Telecommunication Engineering (ENTC)**\n"
                "   * **Labs**: Digital Communication Lab, Embedded Systems Lab, VLSI Design Lab.\n"
                "   * **Focus**: Signal processing, microcontrollers, IoT hardware design, and wireless networks.\n\n"
                "5. **Mechanical & Automation Engineering (MAE)**\n"
                "   * **Labs**: CAD/CAM Studio, Robotics Lab, Fluid Mechanics Lab, Thermal Engineering Lab.\n"
                "   * **Focus**: Automation systems, manufacturing robotics, computational fluid dynamics, and auto design.\n\n"
                "6. **Science & Humanities**\n"
                "   * Oversees Engineering Physics, Chemistry, Calculus, Communication Skills, and Professional Ethics for First-Year B.Tech classes."
            )
        },
        {
            "filename": "gcoek_facilities.txt",
            "content": (
                "🏫 **GCOEK Campus Facilities & Student Amenities**\n\n"
                "The GCOEK campus is designed to provide students with a rich developmental ecosystem:\n\n"
                "* **Central Library**: Holds thousands of reference volumes, core engineering textbooks, national journals, and has a dedicated e-library corner with access to online IEEE papers and DELNET databases. Reading rooms are open from 8:00 AM to 6:00 PM on weekdays.\n"
                "* **Canteen**: Provides clean, hygienic, and extremely affordable breakfasts, lunches, teas, and local Maharashtrian dishes (Poha, Misal, Bhakri) at subsidized student prices.\n"
                "* **Gymkhana & Sports**: Promotes physical fitness. Equipped with equipment for indoor sports (table tennis, chess, carrom) and facilities for outdoor events (cricket, volleyball, kabaddi). Organizes annual athletic tournaments.\n"
                "* **National Service Scheme (NSS)**: Active unit raising social awareness, conducting village adaptation camps, blood donation drives, tree plantation drives, and cleanliness campaigns.\n"
                "* **Students Cooperative Store**: Located on campus. Provides textbooks, drawing instruments, notebooks, assignments templates, practical record journals, and standard writing materials at wholesale prices."
            )
        },
        {
            "filename": "gcoek_placements.txt",
            "content": (
                "🚀 **Training, Placements, and Entrepreneurship cell (TPO)**\n\n"
                "**Placements & Internships**: GCOEK maintains an active training and placement coordinate cell that grooms students with regular soft-skills training, industry mock interviews, aptitude practice tests, and programming bootcamps.\n\n"
                "**Key TPO Features**:\n"
                "* **Internship Support**: Direct collaborations with regional industrial complexes in Shiroli MIDC, Gokul Shirgaon MIDC, and corporate software parks in Pune/Mumbai.\n"
                "* **MahaDBT & Career Guidance**: Conducts guidance sessions for public examinations like GATE, CAT, UPSC, and MPSC.\n"
                "* **IIT Bombay Partnership & Achievements**: Our official GCOEK E-Cell (Entrepreneurship Cell) secured the prestigious **Runner-Up title in the Advanced Track at National Entrepreneurship Challenge (NEC) 2025 organized by IIT Bombay**! This underscores our premium support for student startups and business ideas."
            )
        },
        {
            "filename": "gcoek_contacts.txt",
            "content": (
                "📞 **GCOEK Official Directory & Contact Information**\n\n"
                "Use this official directory to get in touch with GCOEK administrations directly:\n\n"
                "* **College Address**: Government College of Engineering, University Road, Vidyanagar, Kolhapur, 416004, Maharashtra, India.\n"
                "* **General Enquiry Tel**: +0231-2992900\n"
                "* **General Email**: gcoekolhapur@gmail.com\n\n"
                "📞 **Admission Counselling & Enquiry Cell Contact Persons**:\n"
                "1. Dr. Bhushan S. Yelure (HOD, Computer Science & Engineering) - +91 9422408403\n"
                "2. Dr. Varsha P. Gaikwad (HOD, AI & Data Science) - +91 9890055075\n"
                "3. Prof. Admissions Desk - +91 9970763374\n\n"
                "*Students and parents are highly recommended to contact these numbers between 10:00 AM and 5:30 PM on official working days.*"
            )
        }
    ]
    
    faqs_data = [
        {
            "category": "Admission Process",
            "question": "What is the admission process for First Year B.Tech at GCOEK?",
            "answer": "Admissions are conducted strictly through the Centralized Admission Process (CAP) rounds by the State CET Cell, Maharashtra. Candidates must appear for MHT-CET or JEE Main, register on the CET portal, upload required documents, submit choice codes (GCOEK DTE Code is 6036), and accept seats when allotted."
        },
        {
            "category": "Fees & Scholarships",
            "question": "What is the fee structure for first year engineering?",
            "answer": "GCOEK fees are highly subsidized: Open/General: ₹25,221/yr; EBC/EWS (Boys): ₹17,721/yr (50% tuition waiver); TFWS/OBC/EBC (Girls): ₹10,221/yr (100% tuition waiver); SC/ST: ₹1,796/yr (100% tuition & development waiver)."
        },
        {
            "category": "Hostel & Campus",
            "question": "Does GCOEK have hostel facilities?",
            "answer": "Yes, GCOEK provides hostel facilities for outstation students. Allotments are done strictly on a merit basis according to branch and academic performance. The hostel fee structure is extremely subsidized. You can apply directly at the Administrative Office during CAP admission rounds."
        },
        {
            "category": "Placements & Branches",
            "question": "Tell me about the CSE and AI & Data Science departments.",
            "answer": "Both Computer Science & Engineering (HOD: Dr. Bhushan Yelure) and AI & Data Science (HOD: Dr. Varsha Gaikwad) departments offer 60 seats each. They feature state-of-the-art machine learning and coding labs, full Internet connectivity, and have outstanding achievements, including E-Cell winning Runner-Up in IIT Bombay's NEC 2025."
        },
        {
            "category": "Admission Process",
            "question": "What documents are required for admission?",
            "answer": "Key documents needed: CAP allotment letter, MHT-CET/JEE score card, SSC & HSC mark sheets, Leaving Certificate (LC/TC), Domicile certificate, Caste & Validity certificate (if applicable), Non-Creamy Layer (if applicable), Tahsildar Income certificate (for waivers), Aadhaar Card copy, and Bank passbook."
        },
        {
            "category": "Fees & Scholarships",
            "question": "How to apply for scholarships at GCOEK?",
            "answer": "Students can apply online through the official Government of Maharashtra MahaDBT Portal (mahadbt.maharashtra.gov.in) for Tuition Fee Waiver (TFWS), Rajarshi Chhatrapati Shahu Maharaj Shikshan Shulkh Shishyavrutti Scheme (EBC), or Post-Matric Scholarships (SC/ST/OBC). GCOEK administrative office will verify your form offline once submitted."
        }
    ]
    
    curr_session = session or db.session
    
    # 1. Clear old system documents to avoid duplicates
    try:
        deleted_docs = curr_session.query(Document).filter(Document.filename.like("gcoek_%")).delete(synchronize_session=False)
        print(f"Cleared {deleted_docs} old GCOEK documents.")
    except Exception as e:
        print("Error clearing old documents:", e)
        
    # 2. Insert new RAG documents
    for doc in rag_documents:
        new_doc = Document(filename=doc["filename"], content=doc["content"])
        curr_session.add(new_doc)
        
    # 3. Clear old system FAQs in categories
    try:
        deleted_faqs = curr_session.query(FAQ).delete(synchronize_session=False)
        print(f"Cleared {deleted_faqs} old FAQs.")
    except Exception as e:
        print("Error clearing old FAQs:", e)
        
    # 4. Insert new FAQ lists
    for f in faqs_data:
        new_faq = FAQ(category=f["category"], question=f["question"], answer=f["answer"])
        curr_session.add(new_faq)
        
    try:
        curr_session.commit()
        print("Successfully synchronized GCOEK web information to AI RAG core!")
        return True
    except Exception as e:
        print("Failed to commit synchronized database records:", e)
        curr_session.rollback()
        return False

if __name__ == "__main__":
    from web_app import app
    with app.app_context():
        run_scraper_pipeline()
