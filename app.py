import re
import streamlit as st

from modules.resume_parser import extract_text_from_pdf
from utils.gemini_helper import extract_resume_info
from modules.interview_generator import generate_questions
from modules.evaluator import evaluate_answer
from modules.skill_gap import analyze_skill_gap
from modules.roadmap import generate_roadmap
from utils.score_parser import extract_scores


# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="CareerBuddy AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =====================================================
# STATE
# =====================================================

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "resume_analysis" not in st.session_state:
    st.session_state.resume_analysis = ""

if "questions_markdown" not in st.session_state:
    st.session_state.questions_markdown = ""

if "questions_list" not in st.session_state:
    st.session_state.questions_list = []

if "latest_evaluation" not in st.session_state:
    st.session_state.latest_evaluation = ""

if "interview_scores" not in st.session_state:
    st.session_state.interview_scores = []

if "evaluation_history" not in st.session_state:
    st.session_state.evaluation_history = []

if "latest_skill_gap" not in st.session_state:
    st.session_state.latest_skill_gap = ""

if "latest_roadmap" not in st.session_state:
    st.session_state.latest_roadmap = ""


# =====================================================
# HELPERS
# =====================================================

PAGES = [
    ("Dashboard", "🏠"),
    ("Resume Analyzer", "📄"),
    ("Interview Generator", "🎯"),
    ("Mock Interview", "📝"),
    ("Interview Dashboard", "📈"),
    ("Skill Gap Analysis", "📊"),
    ("Learning Roadmap", "🚀"),
]


def go(page_name: str):
    st.session_state.page = page_name


def top_action_button(label: str, page_name: str, icon: str):
    if st.button(f"{icon} {label}", use_container_width=True, key=f"top_{page_name}"):
        go(page_name)


def sidebar_nav():
    st.sidebar.markdown(
        """
        <div style="
            padding: 18px 14px;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(37,99,235,0.18), rgba(168,85,247,0.12));
            border: 1px solid rgba(255,255,255,0.08);
            margin-bottom: 16px;">
            <div style="font-size: 28px; font-weight: 800; line-height: 1.1;">🚀 CareerBuddy AI</div>
            <div style="margin-top: 6px; color: rgba(255,255,255,0.72); font-size: 13px;">
                AI Career Coach Platform
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown("### Navigation")

    for page_name, icon in PAGES:
        if st.sidebar.button(
            f"{icon} {page_name}",
            use_container_width=True,
            key=f"nav_{page_name}",
        ):
            go(page_name)

    st.sidebar.markdown("---")
    st.sidebar.caption("Built by Lakshya 💖")

def inject_css():
    st.markdown("""
        <style>
        /* =====================================================
        GLOBAL & SCROLLBAR
        ===================================================== */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

        .stApp {
            background-color: #0B0F19;
            font-family: 'Inter', sans-serif;
        }
                
        header[data-testid="stHeader"] {
            background-color: transparent !important;
            background: transparent !important;
        }

        div[data-testid="stDecoration"] {
            background: transparent !important;
            display: none !important;
        }

        .block-container {
            padding-top: 2rem;
            max-width: 1350px;
        }

        /* Smooth scrollbar for a premium feel */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #0B0F19;
        }
        ::-webkit-scrollbar-thumb {
            background: #1F2937;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #374151;
        }

        /* =====================================================
        SIDEBAR
        ===================================================== */
        [data-testid="stSidebar"] {
            background-color: #0F172A;
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }

        [data-testid="stSidebar"] * {
            color: #E2E8F0 !important;
        }

        [data-testid="stSidebarNav"] {
            display: none;
        }

        /* Custom Sidebar Button Styling */
        div[data-testid="stSidebar"] .stButton > button {
            background: transparent !important;
            border: 1px solid transparent !important;
            color: #94A3B8 !important;
            text-align: left !important;
            padding: 10px 16px !important;
            height: 44px !important;
            border-radius: 10px !important;
            font-weight: 500 !important;
            transition: all 0.2s ease;
        }

        div[data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(255, 255, 255, 0.05) !important;
            color: #FFFFFF !important;
        }

        /* =====================================================
        TYPOGRAPHY & TEXT
        ===================================================== */
        h1, h2, h3, h4, h5, h6 {
            color: #FFFFFF !important;
            font-family: 'Inter', sans-serif;
            font-weight: 700 !important;
            letter-spacing: -0.02em;
        }

        p, span, label, div {
            color: #94A3B8;
        }
        
        /* Targets Streamlit widget labels */
        .stWidgetLabel p {
            color: #E2E8F0 !important;
            font-weight: 500 !important;
            font-size: 14px !important;
        }

        /* =====================================================
        HERO BANNER
        ===================================================== */
        .hero {
            background: linear-gradient(135deg, #1E40AF 0%, #6D28D9 100%);
            border-radius: 20px;
            padding: 40px;
            margin-bottom: 30px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
        }

        .hero-title {
            font-size: 38px !important;
            font-weight: 800 !important;
            color: #FFFFFF !important;
            margin-bottom: 8px;
            line-height: 1.2;
        }

        .hero-subtitle {
            font-size: 16px !important;
            color: #E2E8F0 !important;
            opacity: 0.9;
            max-width: 700px;
        }

        /* =====================================================
        CARDS (KPI, GLASS, FEATURE, WORKFLOW)
        ===================================================== */
        /* Base uniform card style to clean up the UI */
        .glass-card, .metric-card, .feature-card, .workflow-card {
            background: #111827 !important;
            border: 1px solid rgba(255, 255, 255, 0.06) !important;
            border-radius: 16px !important;
            padding: 24px !important;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2) !important;
            transition: transform 0.2s ease, border-color 0.2s ease !important;
        }

        .feature-card {
            height: 200px !important;
            margin-bottom: 12px;
        }

        .feature-card:hover {
            border-color: rgba(59, 130, 246, 0.4) !important;
            transform: translateY(-2px);
        }

        .feature-title {
            font-size: 18px !important;
            font-weight: 600 !important;
            color: #FFFFFF !important;
            margin-bottom: 10px !important;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .feature-desc {
            color: #94A3B8 !important;
            font-size: 14px !important;
            line-height: 1.5 !important;
        }

        .workflow-card {
            background: #1F2937 !important;
            text-align: center;
        }

        /* =====================================================
        STREAMLIT WIDGET OVERRIDES (INPUTS, BUTTONS, UPLOADER)
        ===================================================== */
        /* Primary Main Buttons */
        .stButton > button {
            background: linear-gradient(90deg, #2563EB, #1D4ED8) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            height: 44px !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            box-shadow: 0 4px 12px rgba(37, 99, 245, 0.2) !important;
            transition: all 0.2s ease !important;
        }

        .stButton > button:hover {
            background: linear-gradient(90deg, #1D4ED8, #1E40AF) !important;
            box-shadow: 0 6px 16px rgba(37, 99, 245, 0.3) !important;
            transform: translateY(-1px);
        }

        /* File Uploader Container */
        [data-testid="stFileUploader"] {
            background: #111827 !important;
            border: 1px dashed rgba(255, 255, 255, 0.15) !important;
            border-radius: 14px !important;
            padding: 20px !important;
        }
        
        [data-testid="stFileUploader"] * {
            color: #94A3B8 !important;
        }

        /* Selectboxes & Text Areas */
        div[data-baseweb="select"], div[data-baseweb="textarea"], input {
            background-color: #1F2937 !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 10px !important;
            color: #FFFFFF !important;
        }

        /* Expander overrides */
        .stDetails {
            background-color: #111827 !important;
            border: 1px solid rgba(255, 255, 255, 0.06) !important;
            border-radius: 10px !important;
        }

        /* =====================================================
        OUTPUT BOX / EXPERT RESPONSES
        ===================================================== */
        .result-box {
            background: #0F172A;
            border-left: 4px solid #3B82F6;
            border-radius: 8px;
            padding: 20px;
            color: #E2E8F0;
            font-size: 15px;
            line-height: 1.6;
        }

        </style>
        """, unsafe_allow_html=True)


def parse_questions(text: str):
    items = []
    if not text:
        return items

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if re.match(r"^\d+\.\s+", line):
            cleaned = re.sub(r"^\d+\.\s*", "", line).strip()
            if cleaned:
                items.append(cleaned)

    if items:
        return items

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.endswith("?") and len(line.split()) <= 20:
            items.append(line)

    return items


def extract_skill_match(text: str):
    if not text:
        return None
    match = re.search(r"Skill Match\s*.*?(\d+(?:\.\d+)?)\s*%", text, re.IGNORECASE | re.DOTALL)
    if match:
        return float(match.group(1))
    match = re.search(r"(\d+(?:\.\d+)?)\s*%", text)
    if match:
        return float(match.group(1))
    return None


def readiness_label(score):
    if score is None:
        return "Not enough data"
    if score >= 8:
        return "Placement Ready"
    if score >= 6:
        return "Almost Ready"
    return "Needs Practice"


def show_output_box(title: str, body: str):
    st.markdown(f"### {title}")
    st.markdown(
        f"""
        <div class="result-box">
            {body}
        </div>
        """,
        unsafe_allow_html=True,
    )


# =====================================================
# RENDER
# =====================================================

inject_css()
sidebar_nav()

current_page = st.session_state.page

# =====================================================
# DASHBOARD
# =====================================================

if current_page == "Dashboard":
    st.markdown("""
    <div style="
    background:linear-gradient(135deg,#2563EB,#7C3AED);
    padding:40px;
    border-radius:24px;
    color:white;
    margin-bottom:30px;
    ">
    <div style="font-size:16px;font-weight:600;opacity:0.85;margin-bottom:10px;">🚀 AI Career Coach Platform</div>
    <div style="font-size:58px;font-weight:800;line-height:1.1;margin-bottom:20px;">CareerBuddy AI</div>
    <div style="font-size:22px;max-width:850px;opacity:0.92;line-height:1.6;">
    Analyze resumes, prepare for interviews, identify skill gaps and build personalized learning roadmaps for internships and placements.
    </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    c1, c2, c3, c4 = st.columns(4)
    avg_score = None
    if st.session_state.interview_scores:
        avg_score = round(sum(st.session_state.interview_scores) / len(st.session_state.interview_scores), 2)

    c1.metric("Resume Status", "Ready" if st.session_state.resume_text else "Pending")
    c2.metric("Average Interview Score", f"{avg_score}/10" if avg_score is not None else "—")
    c3.metric("Questions Attempted", len(st.session_state.interview_scores))
    c4.metric("Readiness", readiness_label(avg_score))

    st.write("")
    st.markdown('<div class="section-title">Quick Actions</div>', unsafe_allow_html=True)

    a1, a2, a3, a4 = st.columns(4)
    with a1:
        st.markdown('<div class="feature-card"><div class="feature-title">📄 Resume Analyzer</div><div class="feature-desc">Upload your resume and let Gemini extract skills, projects, and education.</div></div>', unsafe_allow_html=True)
        if st.button("Open Resume Analyzer", use_container_width=True, key="dash_open_resume"):
            go("Resume Analyzer")
            st.rerun()

    with a2:
        st.markdown('<div class="feature-card"><div class="feature-title">🎯 Interview Generator</div><div class="feature-desc">Create role-based technical, project, and HR questions from your resume context.</div></div>', unsafe_allow_html=True)
        if st.button("Generate Questions", use_container_width=True, key="dash_gen_questions"):
            go("Interview Generator")
            st.rerun()

    with a3:
        st.markdown('<div class="feature-card"><div class="feature-title">📝 Mock Interview</div><div class="feature-desc">Pick a generated question, answer it, and get AI feedback with scoring.</div></div>', unsafe_allow_html=True)
        if st.button("Start Mock Interview", use_container_width=True, key="dash_start_mock"):
            go("Mock Interview")
            st.rerun()

    with a4:
        st.markdown('<div class="feature-card"><div class="feature-title">📊 Career Analytics</div><div class="feature-desc">Track interview readiness, missing skills, and your learning progress over time.</div></div>', unsafe_allow_html=True)
        if st.button("Open Dashboard", use_container_width=True, key="dash_open_perf"):
            go("Interview Dashboard")
            st.rerun()

# =====================================================
# RESUME ANALYZER
# =====================================================

elif current_page == "Resume Analyzer":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title">Resume Analyzer</div>
            <div class="hero-subtitle">
                Upload a PDF resume and extract structured insights about skills, projects, and education.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    left, right = st.columns([1.1, 1.2], vertical_alignment="top")

    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Upload your resume")
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"], label_visibility="collapsed")

        if uploaded_file:
            st.success("Resume uploaded successfully")
            st.session_state.resume_text = extract_text_from_pdf(uploaded_file)

            if st.button("Analyze Resume", use_container_width=True, key="btn_analyze_res"):
                with st.spinner("Analyzing resume with Gemini..."):
                    st.session_state.resume_analysis = extract_resume_info(st.session_state.resume_text)
                    st.rerun()

        if st.session_state.resume_text:
            with st.expander("Resume preview", expanded=False):
                st.text(st.session_state.resume_text[:4000])
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Structured analysis")
        if st.session_state.resume_analysis:
            st.markdown(st.session_state.resume_analysis)
            
            st.write("---")
            if st.button("🎯 Proceed to Question Generation ➔", use_container_width=True, key="pipeline_goto_generator"):
                go("Interview Generator")
                st.rerun()
        else:
            st.caption("Upload and analyze a resume to see extracted information here.")
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================================
# INTERVIEW GENERATOR
# =====================================================

elif current_page == "Interview Generator":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title">Interview Question Generator</div>
            <div class="hero-subtitle">
                Generate role-specific technical, project-based, and HR questions from your resume.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    left, right = st.columns([0.75, 1.25], vertical_alignment="top")

    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Settings")

        role = st.selectbox(
            "Select target role",
            ["AI/ML Engineer", "Data Analyst", "Frontend Developer", "Full Stack Developer"],
        )

        generate_btn = st.button("Generate Interview Questions", use_container_width=True, key="btn_run_generation")

        if generate_btn:
            if not st.session_state.resume_text:
                st.warning("Please upload and analyze your resume first.")
            else:
                with st.spinner("Generating interview questions..."):
                    st.session_state.questions_markdown = generate_questions(st.session_state.resume_text, role)
                    st.session_state.questions_list = parse_questions(st.session_state.questions_markdown)
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Generated questions")
        if st.session_state.questions_markdown:
            st.markdown(st.session_state.questions_markdown)
            
            st.write("---")
            if st.button("📝 Go to Live Mock Practice ➔", use_container_width=True, key="pipeline_goto_mock"):
                go("Mock Interview")
                st.rerun()
        else:
            st.caption("Generated questions will appear here.")
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================================
# MOCK INTERVIEW
# =====================================================

elif current_page == "Mock Interview":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title">Mock Interview Practice</div>
            <div class="hero-subtitle">
                Pick a question to test your skills, or generate a master answer key for all questions to study.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    if not st.session_state.questions_list:
        st.info("Generate interview questions first from the Interview Generator page.")
    else:
        # Create a 3-column layout to accommodate the answer key toggle at the top
        top_left, top_right = st.columns([1.0, 1.2])
        
        with top_left:
            # Initialize a session state flag for the answer key view if it doesn't exist
            if "show_answer_key" not in st.session_state:
                st.session_state.show_answer_key = False
            if "master_answers_markdown" not in st.session_state:
                st.session_state.master_answers_markdown = ""

            # Master Answer Guide Trigger Button
            if st.button("💡 Generate Answer Keys for All Questions", use_container_width=True, key="btn_gen_all_answers"):
                st.session_state.show_answer_key = True
                with st.spinner("Gemini is drafting comprehensive expert sample answers..."):
                    # We pass the full raw questions markdown to our generation helper
                    # (Assuming your modules have access to evaluate_answer or a similar helper, 
                    # we can batch-prompt it directly here using your existing utility setup)
                    from utils.gemini_helper import extract_resume_info 
                    # Using a direct contextual call to generate the answer guide layout
                    from modules.interview_generator import generate_questions
                    
                    # Custom prompt sent to your evaluator/helper layout to build the guide
                    # If you have an explicit function for this in modules, import it here instead!
                    prompt_context = f"Here is the list of interview questions:\n{st.session_state.questions_markdown}\n\nProvide an ideal, technically accurate, and structured sample answer for each of these questions based on best industry standards."
                    st.session_state.master_answers_markdown = evaluate_answer("Master Answer Key Request", prompt_context)
                st.rerun()

        st.write("")

        # --- CONDITION 1: DISPLAY MASTER ANSWER KEY ---
        if st.session_state.show_answer_key and st.session_state.master_answers_markdown:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.markdown("### 📘 Master Answer Study Guide")
            st.write("")
            st.markdown(st.session_state.master_answers_markdown)
            st.write("---")
            if st.button("⬅️ Hide Answer Guide & Return to Mock Interview", use_container_width=True):
                st.session_state.show_answer_key = False
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        # --- CONDITION 2: DISPLAY STANDARD MOCK INTERVIEW INTERFACE ---
        else:
            left, right = st.columns([1.0, 1.2], vertical_alignment="top")

            with left:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.markdown("### Question picker")

                selected_question = st.selectbox(
                    "Choose a question", 
                    st.session_state.questions_list,
                    label_visibility="visible"
                )
                
                # Full question text display box
                st.write("")
                st.markdown(
                    f"""
                    <div style="
                        background: rgba(37, 99, 235, 0.1);
                        border-left: 4px solid #3B82F6;
                        padding: 16px;
                        border-radius: 8px;
                        margin-top: 15px;
                    ">
                        <div style="font-size: 12px; font-weight: 600; text-transform: uppercase; color: #3B82F6; margin-bottom: 6px; letter-spacing: 0.05em;">
                            Active Question:
                        </div>
                        <div style="font-size: 16px; color: #FFFFFF; font-weight: 500; line-height: 1.5;">
                            {selected_question}
                        </div>
                    </div>
                    """, 
                    unsafe_allow_html=True
                )
                st.markdown("</div>", unsafe_allow_html=True)

            with right:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.markdown("### Your answer")

                answer = st.text_area(
                    "Type your answer", 
                    height=240, 
                    label_visibility="collapsed", 
                    placeholder="Write your answer here..."
                )

                if st.button("Evaluate Answer", use_container_width=True, key="btn_evaluate_ans"):
                    if not answer.strip():
                        st.warning("Please enter your answer before evaluating.")
                    else:
                        with st.spinner("Evaluating..."):
                            result = evaluate_answer(selected_question, answer)
                            st.session_state.latest_evaluation = result
                            scores = extract_scores(result)
                            if scores:
                                st.session_state.interview_scores.append(scores["overall"])
                                st.session_state.evaluation_history.append(scores)
                            st.rerun()

                if st.session_state.latest_evaluation:
                    st.write("---")
                    st.markdown(st.session_state.latest_evaluation)
                st.markdown("</div>", unsafe_allow_html=True)

# =====================================================
# INTERVIEW DASHBOARD
# =====================================================

elif current_page == "Interview Dashboard":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title" style="font-size: 42px;">Interview Dashboard</div>
            <div class="hero-subtitle">
                See your progress, average score, and readiness level in one place.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    if not st.session_state.interview_scores:
        st.info("Complete a few mock interviews first to populate your dashboard.")
    else:
        avg_score = round(
            sum(st.session_state.interview_scores) / len(st.session_state.interview_scores),
            2,
        )
        readiness = readiness_label(avg_score)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Questions Attempted", len(st.session_state.interview_scores))
        c2.metric("Average Score", f"{avg_score}/10")
        c3.metric("Readiness", readiness)
        c4.metric("Best Score", f"{max(st.session_state.interview_scores)}/10")

        st.write("")
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Performance trend")
        st.progress(min(int(avg_score * 10), 100))
        st.line_chart(st.session_state.interview_scores)
        st.markdown("</div>", unsafe_allow_html=True)

        st.write("")
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Score breakdown")
        if st.session_state.evaluation_history:
            last = st.session_state.evaluation_history[-1]
            b1, b2, b3, b4 = st.columns(4)
            b1.metric("Accuracy", f"{last['technical']}/10")
            b2.metric("Clarity", f"{last['clarity']}/10")
            b3.metric("Completeness", f"{last['completeness']}/10")
            b4.metric("Confidence", f"{last['confidence']}/10")
        else:
            st.caption("No detailed evaluation yet.")
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================================
# SKILL GAP ANALYSIS
# =====================================================

elif current_page == "Skill Gap Analysis":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title" style="font-size: 42px;">Skill Gap Analysis</div>
            <div class="hero-subtitle">
                Compare your resume against role expectations and identify missing skills.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    left, right = st.columns([0.75, 1.25], vertical_alignment="top")

    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        role = st.selectbox(
            "Select target role",
            ["AI/ML Engineer", "Data Analyst", "Frontend Developer", "Full Stack Developer"],
        )
        if st.button("Analyze Skill Gap", use_container_width=True):
            if not st.session_state.resume_text:
                st.warning("Please upload and analyze your resume first.")
            else:
                with st.spinner("Analyzing skill gap..."):
                    st.session_state.latest_skill_gap = analyze_skill_gap(
                        st.session_state.resume_text,
                        role,
                    )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Result")
        if st.session_state.latest_skill_gap:
            st.markdown(st.session_state.latest_skill_gap)
            match = extract_skill_match(st.session_state.latest_skill_gap)
            if match is not None:
                st.progress(min(int(match), 100))
                st.caption(f"Skill match: {match}%")
        else:
            st.caption("Run analysis to view current skills and missing skills.")
        st.markdown("</div>", unsafe_allow_html=True)

# =====================================================
# LEARNING ROADMAP
# =====================================================

elif current_page == "Learning Roadmap":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-title" style="font-size: 42px;">Learning Roadmap</div>
            <div class="hero-subtitle">
                Generate a personalized roadmap based on your current resume and the selected role.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    left, right = st.columns([0.75, 1.25], vertical_alignment="top")

    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        role = st.selectbox(
            "Select target role",
            ["AI/ML Engineer", "Data Analyst", "Frontend Developer", "Full Stack Developer"],
        )
        if st.button("Generate Roadmap", use_container_width=True):
            if not st.session_state.resume_text:
                st.warning("Please upload and analyze your resume first.")
            else:
                with st.spinner("Generating roadmap..."):
                    st.session_state.latest_roadmap = generate_roadmap(
                        st.session_state.resume_text,
                        role,
                    )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### Personalized roadmap")
        if st.session_state.latest_roadmap:
            st.markdown(st.session_state.latest_roadmap)
        else:
            st.caption("Your roadmap will appear here after generation.")
        st.markdown("</div>", unsafe_allow_html=True)