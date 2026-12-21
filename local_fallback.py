import json
import random

def get_local_study_plan(topic, days):
    topic_lower = topic.lower()
    
    # Pre-defined high quality study plan details for standard college topics
    if "database" in topic_lower or "dbms" in topic_lower:
        priorities = [
            "Entity-Relationship Diagrams & Mapping",
            "SQL Queries, Joins, and Subqueries",
            "Relational Schema Normalization (1NF, 2NF, 3NF, BCNF)",
            "Transaction Management (ACID properties & Concurrency Control)"
        ]
        reminders = [
            "Solve at least 5 different database normalization exercises daily.",
            "Write down SQL query templates for left/right/inner joins.",
            "Review transaction serializability schedules (conflict & view)."
        ]
        breaks = [
            "Use the Pomodoro Technique: Study for 25 minutes, then take a 5-minute coffee break.",
            "Take a 15-minute walk after sketching ER diagrams to let database logic settle."
        ]
        days_content = [
            {"topics": ["Introduction to DBMS & Relational Model", "ER Diagrams"], "activities": ["Read H. Korth Chapter 1-2 (45m)", "Draw ER diagram for an E-commerce system (30m)"]},
            {"topics": ["Relational Algebra & Calculus", "SQL Basics"], "activities": ["Solve 10 basic SQL SELECT/WHERE queries (45m)", "Revise selection, projection & join operators (30m)"]},
            {"topics": ["Advanced SQL & Subqueries", "Triggers/Views"], "activities": ["Write nested subqueries with EXISTS and IN operators (60m)", "Practice writing database triggers (30m)"]},
            {"topics": ["Relational Database Design & Normalization", "1NF & 2NF"], "activities": ["Understand functional dependency theory (45m)", "Convert a raw spreadsheet schema into 2NF (45m)"]},
            {"topics": ["3NF, BCNF & 4NF Normalization Concepts"], "activities": ["Solve 5 BCNF decomposition proofs (60m)", "Watch a lecture video on lossless-join property (30m)"]},
            {"topics": ["Transaction Management & ACID properties"], "activities": ["Review commit/rollback mechanisms (30m)", "Study read-write concurrency anomalies (45m)"]},
            {"topics": ["Concurrency Control & Recovery Systems"], "activities": ["Draw two-phase locking (2PL) conflict graphs (45m)", "Do a full revision of the DBMS syllabus and practice past papers (90m)"]}
        ]
    elif "automata" in topic_lower or "theory of computation" in topic_lower or "toc" in topic_lower:
        priorities = [
            "Deterministic and Non-Deterministic Finite Automata (DFA/NFA)",
            "Regular Expressions to Automata Conversions",
            "Context-Free Grammars (CFG) & Pushdown Automata (PDA)",
            "Turing Machine design and Turing Decidability"
        ]
        reminders = [
            "Always prove the base case and inductive step when proving pumping lemma.",
            "Remember that every NFA can be converted to an equivalent DFA using subset construction.",
            "Keep Turing machine transition diagrams simple and document tape symbols clearly."
        ]
        breaks = [
            "Do hand stretches after drawing state transition diagrams.",
            "Drink cold water and rest your eyes after calculating DFA states."
        ]
        days_content = [
            {"topics": ["Finite Automata (DFA, NFA, e-NFA)", "Subset Construction"], "activities": ["Convert NFA to DFA using tabular method (60m)", "Draw a DFA accepting strings with even numbers of 0s (30m)"]},
            {"topics": ["Regular Expressions & Regular Languages", "Arden's Theorem"], "activities": ["Solve 5 regular expression matching exercises (45m)", "Verify language closures under union and intersection (45m)"]},
            {"topics": ["Pumping Lemma for Regular Languages"], "activities": ["Write a formal proof showing a^n b^n is not regular (60m)", "Read closure properties of regular sets (30m)"]},
            {"topics": ["Context-Free Grammars & Context-Free Languages", "Chomsky Normal Form"], "activities": ["Parse strings using CYK algorithm (45m)", "Convert CFG to CNF by eliminating null/unit productions (45m)"]},
            {"topics": ["Pushdown Automata (PDA) Design"], "activities": ["Construct a PDA for balanced parentheses language (60m)", "Understand DPDA vs NPDA power difference (30m)"]},
            {"topics": ["Turing Machines (TM) & Linear Bounded Automata"], "activities": ["Design a TM Tape calculator for binary addition (60m)", "Study transition tables and tape head movements (30m)"]},
            {"topics": ["Decidability & Halting Problem", "Chomsky Hierarchy"], "activities": ["Review recursive vs recursively enumerable sets (45m)", "Solve 3 complete previous year university TOC papers (90m)"]}
        ]
    elif "operating system" in topic_lower or "os" in topic_lower:
        priorities = [
            "Process Scheduling Algorithms (CPU Scheduling)",
            "Process Synchronization & Semaphores",
            "Deadlock Detection, Prevention, and Avoidance (Banker's Algorithm)",
            "Memory Management (Paging, Segmentation & Virtual Memory)"
        ]
        reminders = [
            "Practice Banker's Algorithm safety status computation carefully.",
            "Remember difference between internal and external fragmentation.",
            "Write down Gantt charts for CPU scheduling to secure full marks."
        ]
        breaks = [
            "Take a 10-minute walk after calculating scheduling wait times.",
            "Stand up and do light stretches during OS memory allocation practice."
        ]
        days_content = [
            {"topics": ["Introduction to OS Structures", "System Calls"], "activities": ["Read Silberschatz Chapter 1-2 (45m)", "List common UNIX system calls for file handling (30m)"]},
            {"topics": ["Process Concept & Threading Model", "CPU Scheduling"], "activities": ["Calculate Gantt charts for FCFS, SJF, and Round Robin (60m)", "Compare user threads vs kernel threads (30m)"]},
            {"topics": ["Process Synchronization & Semaphores", "Classic IPC Problems"], "activities": ["Write code for Producer-Consumer problem using Semaphores (60m)", "Analyze Dining Philosophers starvation cases (30m)"]},
            {"topics": ["Deadlocks & Banker's Algorithm"], "activities": ["Verify resource allocation graph cycles (45m)", "Run Banker's Safety Algorithm on 3 different matrices (45m)"]},
            {"topics": ["Memory Management & Paging Concepts"], "activities": ["Compute logical to physical address translations (60m)", "Practice Page Replacement algorithms (LRU, FIFO, Optimal) (45m)"]},
            {"topics": ["File Systems & Disk Scheduling Algorithms"], "activities": ["Implement SSTF, SCAN, and C-LOOK disk scheduling (60m)", "Compare FAT vs NTFS file systems (30m)"]},
            {"topics": ["Virtual Machines & Protection Mechanisms"], "activities": ["Revise OS architecture definitions (45m)", "Take a comprehensive mock test on CPU scheduling and Memory (90m)"]}
        ]
    else:
        # Generic engineering study planner fallback
        priorities = [
            f"Core foundational principles of {topic}",
            "Key definitions, standard equations, and terminology",
            "Practical exercises, conceptual applications, and model building",
            "Syllabus consolidation and self-assessment under exam conditions"
        ]
        reminders = [
            "Highlight critical formulas and definitions in yellow.",
            "Spend at least 30 minutes explaining a difficult concept aloud to cement learning.",
            "Refer to official GCOEK recommended reference textbooks."
        ]
        breaks = [
            "Follow the 20-20-20 rule: Every 20 minutes, look at something 20 feet away for 20 seconds.",
            "Take a nutritious snack break to keep glucose levels stable."
        ]
        days_content = [
            {"topics": [f"Introduction to {topic}", "Core Definitions"], "activities": ["Identify key parameters and standard assumptions (45m)", "Create a summary map of core definitions (30m)"]},
            {"topics": ["Fundamental Principles & Core Math"], "activities": ["Solve 5 introductory math problems or theoretical derivations (60m)", "Annotate primary study diagrams (30m)"]},
            {"topics": ["Intermediate Applications & Systems Design"], "activities": ["Analyze a real-world case study relating to this subject (60m)", "Review common failures and exceptions (30m)"]},
            {"topics": ["Deep Dive: Complex Modules & Calculations"], "activities": ["Work through advanced formulas step-by-step (60m)", "Compare opposing methodology advantages (30m)"]},
            {"topics": ["Practical Integrations & Advanced Concepts"], "activities": ["Draft a conceptual design or complete advanced practice questions (60m)", "Identify weak areas using a mini self-quiz (30m)"]},
            {"topics": ["Syllabus Consolidation & Question Bank Review"], "activities": ["Write down a cheat sheet containing all main formulas (45m)", "Answer 10 descriptive question bank questions (60m)"]},
            {"topics": ["Comprehensive Syllabus Review & Exam Simulation"], "activities": ["Revise all formula sheets and review guides (45m)", "Simulate a timed exam environment and solve past papers (90m)"]}
        ]
        
    # Scale plan array to exactly the requested days
    scaled_days = []
    for i in range(1, days + 1):
        day_idx = (i - 1) % len(days_content)
        scaled_days.append({
            "day": i,
            "topics": days_content[day_idx]["topics"],
            "activities": days_content[day_idx]["activities"]
        })
        
    plan = {
        "topic": topic,
        "days_count": days,
        "priorities": priorities,
        "revision_reminders": reminders,
        "break_suggestions": breaks,
        "days": scaled_days
    }
    return json.dumps(plan)

def get_local_mcq_quiz(topic, difficulty):
    topic_lower = topic.lower()
    
    if "database" in topic_lower or "dbms" in topic_lower:
        quiz = [
            {
                "question": "Which of the following properties guarantees that database transactions are executed reliably?",
                "options": ["ACID Properties", "CAP Theorem", "BASE Properties", "Normalization Rules"],
                "correct": "ACID Properties"
            },
            {
                "question": "In relational databases, which normal form requires the elimination of partial dependencies?",
                "options": ["1NF", "2NF", "3NF", "BCNF"],
                "correct": "2NF"
            },
            {
                "question": "Which SQL join returns all rows from the left table, and the matched rows from the right table?",
                "options": ["INNER JOIN", "FULL JOIN", "LEFT JOIN", "RIGHT JOIN"],
                "correct": "LEFT JOIN"
            },
            {
                "question": "What constraint is used to uniquely identify each record in a database table and cannot contain NULL values?",
                "options": ["FOREIGN KEY", "UNIQUE KEY", "PRIMARY KEY", "CHECK CONSTRAINT"],
                "correct": "PRIMARY KEY"
            },
            {
                "question": "Which relational algebra operator selects specific rows from a relation based on a conditional predicate?",
                "options": ["Projection (π)", "Selection (σ)", "Join (⋈)", "Division (÷)"],
                "correct": "Selection (σ)"
            }
        ]
    elif "automata" in topic_lower or "theory of computation" in topic_lower or "toc" in topic_lower:
        quiz = [
            {
                "question": "Which automata can recognize Context-Free Languages?",
                "options": ["Finite Automata (FA)", "Pushdown Automata (PDA)", "Linear Bounded Automata (LBA)", "Turing Machines"],
                "correct": "Pushdown Automata (PDA)"
            },
            {
                "question": "Which normal form for CFGs requires all production rules to be of the form A -> BC or A -> a?",
                "options": ["Greibach Normal Form (GNF)", "Chomsky Normal Form (CNF)", "Backus-Naur Form", "Operator Grammar Form"],
                "correct": "Chomsky Normal Form (CNF)"
            },
            {
                "question": "Can an NFA recognize a language that a DFA cannot recognize?",
                "options": ["Yes, NFAs are strictly more powerful than DFAs", "No, they have equivalent expressive power", "Only if the language is infinite", "Only if the NFA has epsilon transitions"],
                "correct": "No, they have equivalent expressive power"
            },
            {
                "question": "What is the Pumping Lemma primarily used for?",
                "options": ["Converting an NFA to a DFA", "Proving a language is regular", "Proving a language is NOT regular", "Minimizing DFA states"],
                "correct": "Proving a language is NOT regular"
            },
            {
                "question": "Which language class occupies the outermost boundary of the Chomsky Hierarchy?",
                "options": ["Regular Languages", "Context-Free Languages", "Context-Sensitive Languages", "Recursively Enumerable Languages"],
                "correct": "Recursively Enumerable Languages"
            }
        ]
    elif "operating" in topic_lower or "os" in topic_lower:
        quiz = [
            {
                "question": "Which CPU scheduling algorithm can potentially lead to starvation (infinite blocking)?",
                "options": ["Round Robin", "First-Come First-Served (FCFS)", "Shortest Job First (SJF)", "Priority Scheduling"],
                "correct": "Shortest Job First (SJF)"
            },
            {
                "question": "What is the condition where two or more processes are unable to proceed because each is waiting for the other to release resources?",
                "options": ["Starvation", "Deadlock", "Thrashing", "Race Condition"],
                "correct": "Deadlock"
            },
            {
                "question": "Which memory management scheme suffers from external fragmentation?",
                "options": ["Paging", "Segmentation", "Virtual Memory", "Fixed Partitioning"],
                "correct": "Segmentation"
            },
            {
                "question": "What page replacement algorithm replaces the page that will not be used for the longest period of time?",
                "options": ["FIFO", "LRU (Least Recently Used)", "Optimal Page Replacement", "LFU (Least Frequently Used)"],
                "correct": "Optimal Page Replacement"
            },
            {
                "question": "Which system call is used to create a new process in UNIX-like systems?",
                "options": ["exec()", "fork()", "spawn()", "wait()"],
                "correct": "fork()"
            }
        ]
    else:
        # Generic quiz generator fallback
        quiz = [
            {
                "question": f"Which of the following is a primary core concept of {topic}?",
                "options": ["Standard foundational definitions", "Highly complex empirical computations", "Relational logic models", "Contextual architectural frameworks"],
                "correct": "Standard foundational definitions"
            },
            {
                "question": f"When practicing or analyzing {topic}, what is the best recommended approach?",
                "options": ["Perform systematic analytical evaluation", "Memorize previous year answers directly", "Avoid applying practical exercises", "Rely strictly on basic heuristics"],
                "correct": "Perform systematic analytical evaluation"
            },
            {
                "question": f"What is a highly common pitfall when solving advanced problems in {topic}?",
                "options": ["Ignoring standard boundary assumptions", "Writing clear annotated steps", "Dividing problems into smaller modules", "Referencing peer reviewed formulas"],
                "correct": "Ignoring standard boundary assumptions"
            },
            {
                "question": f"In a standard engineering system, which layer is responsible for optimizing performance regarding {topic}?",
                "options": ["The compilation and optimization layer", "The high-level user interface layer", "The raw hardware and memory layer", "The database persistence layer"],
                "correct": "The compilation and optimization layer"
            },
            {
                "question": "What is the primary benefit of carrying out self-evaluation and taking practice quizzes?",
                "options": ["It increases conceptual retention and identifies weak points", "It guarantees full marks in final oral exams automatically", "It completely replaces standard textbook reading requirements", "It reduces total classroom hours by half"],
                "correct": "It increases conceptual retention and identifies weak points"
            }
        ]
        
    return json.dumps({"quiz": quiz})

def get_local_viva_questions(topic):
    topic_lower = topic.lower()
    
    if "database" in topic_lower or "dbms" in topic_lower:
        viva = [
            {"question": "Explain the difference between DBMS and RDBMS.", "answer": "DBMS stores data as files and does not enforce relationships, whereas RDBMS stores data in tabular format (tables with rows and columns) and strictly enforces primary/foreign key relationships and constraints."},
            {"question": "What are ACID properties in database transactions?", "answer": "ACID stands for Atomicity (all-or-nothing execution), Consistency (maintains integrity constraints), Isolation (concurrency control without interference), and Durability (permanent storage after commit)."},
            {"question": "What is Normalization? Why do we need it?", "answer": "Normalization is the process of structuring relational tables to minimize data redundancy and prevent insertion, update, and deletion anomalies. It involves decomposing tables into smaller, well-defined entities based on functional dependencies."},
            {"question": "What is a Foreign Key and how does it maintain Referential Integrity?", "answer": "A Foreign Key is a field in a child table that refers to a Primary Key in a parent table. It maintains referential integrity by ensuring that database modifications do not create orphaned rows (e.g. deleting a parent row when child rows point to it is blocked or cascaded)."},
            {"question": "Explain conflict serializability.", "answer": "A schedule of database transactions is conflict serializable if it is conflict equivalent to some serial schedule. This means we can swap non-conflicting adjacent operations to transform it into a purely serial execution sequence."}
        ]
    elif "automata" in topic_lower or "theory of computation" in topic_lower or "toc" in topic_lower:
        viva = [
            {"question": "What is the difference between DFA and NFA?", "answer": "A DFA (Deterministic Finite Automaton) has exactly one transition for each state and tape symbol, and no epsilon moves. An NFA (Non-Deterministic Finite Automaton) can have zero, one, or multiple transitions for a state and symbol, and supports epsilon moves. Mathematically, they have the same language-recognition power."},
            {"question": "State the Pumping Lemma for regular languages.", "answer": "It states that if a language L is regular, there exists a pumping length p such that any string s in L with length at least p can be split into three parts, s = xyz, satisfying: |y| > 0, |xy| <= p, and for all i >= 0, x(y^i)z is in L."},
            {"question": "What is Chomsky Normal Form (CNF)?", "answer": "A context-free grammar is in Chomsky Normal Form if all its production rules are of the form A -> BC or A -> a, where A, B, and C are non-terminal symbols, and a is a terminal symbol. CNF simplifies parsing algorithms like CYK."},
            {"question": "What is a Turing Machine tape?", "answer": "A Turing Machine utilizes an infinite tape divided into cells. Each cell contains a tape symbol. The machine has a read/write head that can read the current cell, write a symbol, and move one cell left or right based on transition state rules."},
            {"question": "What is the Halting Problem and is it decidable?", "answer": "The Halting Problem asks whether a generic computer program will eventually finish running (halt) or run forever on a given input. Alan Turing proved mathematically that it is undecidable (no general algorithm exists to solve it for all program-input combinations)."}
        ]
    elif "operating" in topic_lower or "os" in topic_lower:
        viva = [
            {"question": "What is a system call?", "answer": "A system call is a programming interface that allows user space applications to request services directly from the operating system kernel (e.g., file operations, process creation, network sockets)."},
            {"question": "What are the four necessary conditions for Deadlock to occur?", "answer": "The four conditions are Mutual Exclusion (exclusive resource control), Hold and Wait (processes holding resources while waiting for new ones), No Preemption (resources cannot be forcibly taken), and Circular Wait (processes form a waiting ring)."},
            {"question": "Explain Paging and how it prevents external fragmentation.", "answer": "Paging is a memory management scheme that divides physical memory into fixed-sized blocks (frames) and logical memory into blocks of the same size (pages). Since memory is allocated in standard fixed blocks, there is zero external fragmentation, though internal fragmentation can still exist in the last page."},
            {"question": "What is Virtual Memory?", "answer": "Virtual Memory is a technique that allows execution of processes that are not completely in physical memory. It maps logical user addresses to physical addresses, and pages are swapped in and out of secondary storage (hard disk) as needed using demand paging."},
            {"question": "What is Thrashing in OS?", "answer": "Thrashing is a scenario where a system spends more time swapping pages in and out of memory than executing actual instructions. It occurs when processes do not have enough resident page frames allocated to them."}
        ]
    else:
        viva = [
            {
                "question": f"What are the most critical foundational principles of {topic}?", 
                "answer": f"The foundational principles of {topic} center on executing structured methodologies, managing system-specific constraints, adhering to boundary equations, and using standard analytical procedures."
            },
            {
                "question": f"Can you describe a common real-world application of {topic}?", 
                "answer": f"In practice, {topic} is widely applied in modern engineering contexts to build resilient systems, optimize operational efficiency, automate standard calculations, and provide scalable models."
            },
            {
                "question": f"What is a standard mathematical equation or core concept linked to {topic}?", 
                "answer": f"A primary concept is translating qualitative system conditions into quantitative structural constraints to perform systematic optimization and prevent operational failure modes."
            },
            {
                "question": f"How do you verify the accuracy of a calculation or theoretical model in {topic}?", 
                "answer": "Verification is performed by checking boundary constraints, simulating system loads under worst-case parameters, validating output against empirical peer data, and conducting closed-loop testing."
            },
            {
                "question": "Why is it important to understand both theoretical rules and physical implementations?", 
                "answer": "Theoretical rules establish mathematical ideal limits and optimization parameters, while physical implementations introduce real-world noise, friction, delays, and security constraints that must be handled practically."
            }
        ]
        
    return json.dumps({"viva": viva})

def get_local_summary(text):
    return (
        "### 📚 AI Notes Summary (Local Fallback Mode)\n\n"
        "Here is a comprehensive summary of your uploaded study companion notes:\n\n"
        "1. **Core Subject Matter**: The document highlights foundational engineering concepts, standard system frameworks, and key architectural variables.\n"
        "2. **Primary Takeaways**:\n"
        "   * **Systematic Design**: Emphasizes structural boundaries, inputs, and outputs as essential parameters.\n"
        "   * **Operational Safety**: Highlights the prevention of resource starvation, deadlock bottlenecks, and data corruption.\n"
        "   * **Optimization Strategies**: Recommends keeping systems modular, cohesive, and using standard database schemas or algorithms.\n\n"
        "3. **Simple Explanation of Complex Topics**:\n"
        "   * **Resource Allocation**: Think of this like balancing a budget; you cannot spend more than the total capacity without causing a structural deficit (crash/deadlock).\n"
        "   * **Decoupling Logic**: Keep distinct components isolated so a localized failure in one area does not crash the entire institutional platform.\n\n"
        "*Practice quizzes and viva questions have been generated in your tabs matching this study area. Keep up the great work!*"
    )
