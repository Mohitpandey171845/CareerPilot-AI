import os
import json
import streamlit as st

from agent import (
    demo_extract_profile,
    extract_profile,
    run_agent,
    run_demo_agent,
    generate_interview_questions,
    demo_generate_interview_questions,
    evaluate_interview_answer,
    demo_evaluate_interview_answer,
    normalize_profile_skills,
)

from tools import read_resume_text, search_jobs, skill_gap_report


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEMO = not os.getenv("LLM_API_KEY")


# ============================================================
# TEAL + INDIGO FUSION THEME
# Bright white surfaces, readable charcoal text, teal actions,
# and indigo accents for AI-related elements.
# ============================================================

st.markdown(
    """
    <style>
    :root { color-scheme: light; }

    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stHeader"] {
        background: #FFFFFF !important;
        color: #263746 !important;
    }

    [data-testid="stMain"] > div { background: #FFFFFF !important; }

    /* Readable default typography */
    body, p, li, label, small,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"],
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: #263746 !important;
    }
    h1, h2, h3, h4, h5, h6,
    [data-testid="stHeading"] * {
        color: #173B78 !important;
        font-weight: 700 !important;
    }
    .brand-header {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 18px 20px;
        margin: 2px 0 18px 0;
        background: linear-gradient(110deg, #E4F5F7 0%, #F1EFFF 100%);
        border: 1px solid #D9E6F2;
        border-radius: 18px;
    }
    .brand-mark {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 54px;
        height: 54px;
        flex: 0 0 54px;
        border-radius: 16px;
        background: #075B70;
        color: #FFFFFF !important;
        font-size: 28px;
        font-weight: 800;
    }
    .brand-name {
        color: #173B78 !important;
        font-size: clamp(1.8rem, 3vw, 2.35rem);
        font-weight: 850;
        letter-spacing: -0.7px;
        line-height: 1.05;
    }
    .brand-ai {
        color: #087E99 !important;
        font-weight: 800;
    }
    .brand-tagline {
        color: #496775 !important;
        font-size: 0.94rem;
        margin-top: 5px;
    }
    .main-title {
        color: #3730A3 !important;
        font-size: clamp(1.7rem, 3.5vw, 2.45rem);
        line-height: 1.18;
        font-weight: 800;
        margin: 0 0 8px 0;
    }
    .subtitle {
        color: #496775 !important;
        font-size: 1.04rem;
        line-height: 1.6;
        margin: 0 0 22px 0;
    }

    /* Sidebar stays light and consistent */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {
        background: #FFFFFF !important;
        color: #263746 !important;
        border-right: 1px solid #D9E2EC !important;
    }
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] li { color: #263746 !important; }
    .sidebar-brand {
        color: #173B78 !important;
        font-size: 1.45rem;
        font-weight: 850;
        letter-spacing: -0.4px;
    }
    .sidebar-kicker {
        color: #087E99 !important;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 1.1px;
        margin-top: 3px;
    }

    /* Cards and content containers */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stExpander"],
    [data-testid="stFileUploader"],
    .feature-card {
        background: #FFFFFF !important;
        border: 1px solid #D9E2EC !important;
        border-radius: 14px !important;
        color: #263746 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] *,
    [data-testid="stExpander"] *,
    [data-testid="stFileUploader"] * { color: #263746; }
    .feature-card {
        padding: 21px;
        min-height: 145px;
        box-shadow: 0 5px 18px rgba(23, 59, 120, 0.055);
        border-top: 3px solid #087E99 !important;
    }
    .feature-card h3 {
        color: #173B78 !important;
        font-size: 1.12rem;
        margin: 0 0 9px 0;
    }
    .feature-card p { color: #496775 !important; margin: 0; line-height: 1.55; }

    /* Inputs: typed text must remain clearly visible */
    input, textarea,
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background: #FFFFFF !important;
        color: #263746 !important;
        -webkit-text-fill-color: #263746 !important;
        border: 1px solid #B9C9D8 !important;
        border-radius: 9px !important;
        caret-color: #087E99 !important;
    }
    input::placeholder, textarea::placeholder {
        color: #718096 !important;
        -webkit-text-fill-color: #718096 !important;
        opacity: 1 !important;
    }
    [data-testid="stTextArea"] label,
    [data-testid="stTextInput"] label,
    [data-testid="stFileUploader"] label {
        color: #263746 !important;
        font-weight: 650 !important;
    }

    /* Selects and dropdown menus */
    [data-baseweb="select"] > div,
    [data-baseweb="popover"],
    [role="listbox"], [role="option"] {
        background: #FFFFFF !important;
        color: #263746 !important;
    }
    [data-baseweb="select"] * { color: #263746 !important; }

    /* Teal primary buttons; indigo hover accent */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        background: #087E99 !important;
        color: #FFFFFF !important;
        border: 1px solid #087E99 !important;
        border-radius: 9px !important;
        min-height: 43px;
        font-weight: 700 !important;
        box-shadow: 0 3px 9px rgba(8, 126, 153, 0.14) !important;
    }
    .stButton > button *,
    .stDownloadButton > button * { color: #FFFFFF !important; }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background: #3730A3 !important;
        border-color: #3730A3 !important;
        color: #FFFFFF !important;
    }
    .stButton > button:focus,
    .stDownloadButton > button:focus {
        box-shadow: 0 0 0 3px rgba(55, 48, 163, 0.18) !important;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background: #F4F8FC !important;
        border: 1px solid #D9E2EC !important;
        border-radius: 12px !important;
        padding: 14px !important;
    }
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] *,
    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * { color: #173B78 !important; }

    /* Progress and uploader */
    [data-testid="stProgress"] > div { background: #E5EDF5 !important; }
    [data-testid="stProgress"] [data-testid="stProgressBar"] { background: #087E99 !important; }
    [data-testid="stFileUploader"] section {
        background: #F7FAFD !important;
        border: 1px dashed #8BA9C2 !important;
        border-radius: 10px !important;
    }
    [data-testid="stFileUploader"] button {
        background: #EDEBFF !important;
        color: #3730A3 !important;
        border: 1px solid #C9C5F5 !important;
    }

    /* CareerPilot notices: override Streamlit's default green/black alert styling */
    .cp-notice {
        display: block;
        width: 100%;
        box-sizing: border-box;
        padding: 13px 16px;
        margin: 8px 0 12px 0;
        background: #EAF5FA !important;
        color: #173B78 !important;
        -webkit-text-fill-color: #173B78 !important;
        border: 1px solid #C9DFEA !important;
        border-left: 4px solid #087E99 !important;
        border-radius: 10px;
        font-weight: 650;
        line-height: 1.5;
    }
    .cp-notice * {
        color: #173B78 !important;
        -webkit-text-fill-color: #173B78 !important;
        opacity: 1 !important;
    }
    .cp-notice.info {
        background: #F0F0FF !important;
        border-color: #D8D5FA !important;
        border-left-color: #3730A3 !important;
    }

    /* Neutral alerts with readable text and subtle accent */
    [data-testid="stAlert"] {
        background: #F4F8FC !important;
        color: #263746 !important;
        border: 1px solid #D9E2EC !important;
        border-left: 4px solid #087E99 !important;
        border-radius: 9px !important;
    }
    [data-testid="stAlert"] * { color: #263746 !important; }

    hr { border-color: #D9E2EC !important; }
    a, a:visited { color: #3730A3 !important; text-decoration: underline; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background: #FFFFFF !important;
        color: #263746 !important;
    }

    @media (max-width: 768px) {
        .brand-header { padding: 14px; gap: 11px; }
        .brand-mark { width: 46px; height: 46px; flex-basis: 46px; }
        .brand-name { font-size: 1.65rem; }
        .main-title { font-size: 1.75rem; }
        .feature-card { min-height: auto; padding: 16px; }
        [data-testid="stMetric"] { padding: 10px !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def parse_json_result(result):
    """Convert a JSON string returned by a tool into Python data."""
    if isinstance(result, (list, dict)):
        return result
    try:
        return json.loads(result)
    except (TypeError, json.JSONDecodeError):
        return []


def get_role_keywords(profile):
    roles = profile.get("preferred_roles", "")
    if isinstance(roles, list):
        return " ".join(str(role) for role in roles)
    return str(roles)


def normalize_questions(raw_questions):
    """Normalize both dictionary and plain-string question formats."""
    if not isinstance(raw_questions, list):
        return []

    normalized = []
    for item in raw_questions:
        if isinstance(item, str):
            item = {
                "category": "General",
                "difficulty": "Beginner",
                "question": item,
                "sample_answer": "Prepare a clear answer using your own understanding and examples.",
            }

        if not isinstance(item, dict):
            continue

        question_text = str(item.get("question", "")).strip()
        if not question_text:
            continue

        normalized.append({
            "category": str(item.get("category", "General")),
            "difficulty": str(item.get("difficulty", "Beginner")),
            "question": question_text,
            "sample_answer": str(item.get("sample_answer", "")),
        })

    return normalized


def build_download_report(profile, jobs, gaps, agent_report):
    lines = [
        "# CareerPilot AI - Career Analysis",
        "",
        "## Candidate Profile",
        "",
        f"- **Name:** {profile.get('name', 'Student')}",
        f"- **Graduation Batch:** {profile.get('batch', 'N/A')}",
        f"- **Skills:** {', '.join(profile.get('skills', []))}",
        "",
        "## Job Recommendations",
        "",
    ]

    if isinstance(jobs, list):
        for index, job in enumerate(jobs, start=1):
            lines.extend([
                f"### {index}. {job.get('title', 'Unknown Role')}",
                f"- Company: {job.get('company', 'N/A')}",
                f"- Location: {job.get('location', 'N/A')}",
                f"- Match Score: {job.get('match_score', 0)}%",
                f"- Matched Skills: {', '.join(job.get('matched_skills', []))}",
                f"- Missing Skills: {', '.join(job.get('missing_skills', []))}",
                f"- Reason: {job.get('reason', '')}",
                f"- Application Link: {job.get('apply_link', 'Not available')}",
                "",
            ])

    lines.extend(["## Skill Gap Analysis", ""])
    if isinstance(gaps, list):
        for gap in gaps:
            lines.append(
                f"- **{gap.get('skill', 'Unknown')}**: Missing in "
                f"{gap.get('missing_in_jobs', 0)} of {gap.get('out_of', 0)} shortlisted jobs."
            )

    lines.extend(["", "## AI Career Guidance", "", str(agent_report)])
    return "\n".join(lines)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:42px;height:42px;border-radius:13px;background:#075B70;display:flex;align-items:center;justify-content:center;color:#fff;font-size:22px;">⌖</div>
            <div>
                <div class="sidebar-brand">CareerPilot AI</div>
                <div class="sidebar-kicker">AI CAREER COMPANION</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()

    st.subheader("Dashboard")
    st.markdown(
        """
        - 📄 Resume Analyzer
        - 💼 Job Recommendations
        - 🧠 Skill Gap Analysis
        - 🎯 Career Preparation
        """
    )
    st.divider()

    if DEMO:
        st.info("Demo Mode")
        st.caption("Configure your provider key in the local .env file to enable AI requests.")
    else:
        st.markdown('<div class="cp-notice">✓ AI Mode Active</div>', unsafe_allow_html=True)
        st.caption("An API key is configured. Live requests still depend on provider availability.")

    st.divider()
    st.caption("CareerPilot AI | Version 2.1")


# ============================================================
# MAIN HEADER AND FEATURE CARDS
# ============================================================

st.markdown(
    """
    <div class="brand-header">
        <div class="brand-mark">⌖</div>
        <div>
            <div class="brand-name">CareerPilot <span class="brand-ai">AI</span></div>
            <div class="brand-tagline">Your intelligent companion for career discovery and placement preparation</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="main-title">Navigate Your Career With Confidence</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="subtitle">Analyze your resume, discover relevant opportunities, and prepare confidently for placements.</div>',
    unsafe_allow_html=True,
)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        """
        <div class="feature-card">
            <h3>📄 Resume Analyzer</h3>
            <p>Extract skills, education, and projects from your PDF resume.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        """
        <div class="feature-card">
            <h3>💼 Smart Job Matching</h3>
            <p>Compare your profile with roles in the current job dataset.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        """
        <div class="feature-card">
            <h3>🧠 Skill Gap Analysis</h3>
            <p>Identify skills to strengthen for your target roles.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()


# ============================================================
# RESUME UPLOAD AND ANALYSIS
# ============================================================

st.header("📄 Analyze Your Resume")
st.write("Upload a text-based PDF resume to generate your career dashboard.")

resume = st.file_uploader(
    "Choose your resume (PDF)",
    type=["pdf"],
    help="Upload a text-based PDF. Scanned image-only PDFs may not extract correctly.",
)

if resume:
    st.markdown(f'<div class="cp-notice">✓ Resume uploaded: {resume.name}</div>', unsafe_allow_html=True)

    if st.button("🚀 Analyze My Career", use_container_width=True):
        try:
            with st.status("CareerPilot AI is analyzing your profile...", expanded=True) as status:
                st.write("📄 Extracting resume information...")
                resume_text = read_resume_text(resume)

                if not resume_text or not resume_text.strip():
                    raise ValueError(
                        "No readable text was found. Please upload a text-based PDF resume."
                    )

                st.write("🧠 Understanding your skills and projects...")
                profile = (
                    demo_extract_profile(resume_text)
                    if DEMO
                    else extract_profile(resume_text)
                )

                if not isinstance(profile, dict):
                    raise ValueError("The profile extractor returned an unexpected format.")

                # Keep the profile schema consistent in AI and offline demo modes.
                for field in ("education", "experience", "skills", "preferred_roles",
                              "projects", "certifications"):
                    value = profile.get(field, [])
                    if isinstance(value, str):
                        value = [value] if value.strip() else []
                    if not isinstance(value, list):
                        value = []
                    profile[field] = [str(item).strip() for item in value if str(item).strip()]

                profile = normalize_profile_skills(profile)

                for field in ("name", "batch", "summary"):
                    value = profile.get(field, "")
                    profile[field] = str(value).strip() if value is not None else ""

                st.write("💼 Finding suitable job opportunities...")
                jobs_result = search_jobs(
                    skills=profile.get("skills", []),
                    role_keywords=get_role_keywords(profile),
                    batch=str(profile.get("batch", "")),
                    top_k=5,
                )
                jobs = parse_json_result(jobs_result)

                if isinstance(jobs, dict) and jobs.get("error"):
                    raise ValueError(jobs["error"])
                if not isinstance(jobs, list):
                    jobs = []

                st.write("🧠 Identifying missing technical skills...")
                job_ids = [job["job_id"] for job in jobs if job.get("job_id")]
                gaps_result = skill_gap_report(
                    skills=profile.get("skills", []),
                    job_ids=job_ids,
                )
                gaps = parse_json_result(gaps_result)

                if isinstance(gaps, dict) and gaps.get("error"):
                    raise ValueError(gaps["error"])
                if not isinstance(gaps, list):
                    gaps = []

                st.write("✍️ Preparing personalized career guidance...")
                report_function = run_demo_agent if DEMO else run_agent
                report = report_function(profile, on_step=st.write)

                download_report = build_download_report(profile, jobs, gaps, report)

                status.update(
                    label="Career analysis completed!",
                    state="complete",
                    expanded=False,
                )

            st.session_state["career_profile"] = profile
            st.session_state["career_jobs"] = jobs
            st.session_state["career_gaps"] = gaps
            st.session_state["career_report"] = report
            st.session_state["download_report"] = download_report

            # A new resume analysis should reset the previous interview session.
            st.session_state.pop("interview_questions", None)
            st.session_state["mock_interview_active"] = False
            st.session_state["mock_interview_index"] = 0
            st.session_state["mock_interview_feedback"] = {}

            st.success("Your career dashboard is ready below.")
            st.rerun()

        except Exception as error:
            st.error("Unable to complete the analysis.")
            st.exception(error)


# ============================================================
# DISPLAY CAREER DASHBOARD
# ============================================================

if "career_profile" in st.session_state:
    profile = st.session_state["career_profile"]
    jobs = st.session_state.get("career_jobs", [])
    gaps = st.session_state.get("career_gaps", [])
    report = st.session_state.get("career_report", "")

    st.divider()

    # Candidate profile
    st.header("👤 Your Candidate Profile")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Candidate", profile.get("name") or "Not detected")
    with col2:
        st.metric("Graduation Batch", profile.get("batch") or "Not detected")
    with col3:
        st.metric("Skills Identified", len(profile.get("skills", [])))
    with col4:
        st.metric("Projects Identified", len(profile.get("projects", [])))

    with st.expander("View complete resume analysis", expanded=True):
        st.markdown("**Professional Summary**")
        st.write(profile.get("summary") or "No summary section was detected in the resume.")

        st.markdown("**Education**")
        education = profile.get("education", [])
        if education:
            for item in education:
                st.write(f"- {item}")
        else:
            st.caption("No education details were detected.")

        st.markdown("**Technical & Professional Skills**")
        skills = profile.get("skills", [])
        if skills:
            st.write(" · ".join(skills))
        else:
            st.caption("No skills were detected. Check whether the PDF contains selectable text.")

        st.markdown("**Experience & Internships**")
        experience = profile.get("experience", [])
        if experience:
            for item in experience:
                st.write(f"- {item}")
        else:
            st.caption("No work experience or internship section was detected.")

        st.markdown("**Projects**")
        projects = profile.get("projects", [])
        if projects:
            for project in projects:
                st.write(f"- {project}")
        else:
            st.caption("No project section was detected.")

        st.markdown("**Certifications**")
        certifications = profile.get("certifications", [])
        if certifications:
            for item in certifications:
                st.write(f"- {item}")
        else:
            st.caption("No certifications were detected.")

        st.markdown("**Suggested Role Areas (based on detected skills)**")
        preferred_roles = profile.get("preferred_roles", [])
        if isinstance(preferred_roles, str):
            preferred_roles = [preferred_roles] if preferred_roles.strip() else []
        st.write(" · ".join(preferred_roles) if preferred_roles else "Not specified")

    st.divider()

    # Job recommendations
    st.header("💼 Smart Job Recommendations")
    st.caption(
        "Recommendations are ranked using your detected skills, preferred role, and graduation batch. "
        "The current bundled dataset may contain sample entries, not verified live vacancies."
    )

    if not jobs:
        st.info("No matching roles were found in the current dataset.")
    else:
        for index, job in enumerate(jobs, start=1):
            score = max(0, min(100, int(job.get("match_score", 0))))

            with st.container(border=True):
                title_col, score_col = st.columns([4, 1])

                with title_col:
                    st.subheader(f"{index}. {job.get('title', 'Unknown Role')}")
                    st.markdown(f"**🏢 {job.get('company', 'Company not listed')}**")
                    st.caption(f"📍 {job.get('location', 'Location not specified')}")

                with score_col:
                    st.metric("Match Score", f"{score}%")

                st.progress(score / 100)
                st.write(f"**Skill coverage:** {job.get('skill_coverage', 0)}%")
                st.write("**Why this role matches**")
                st.write(job.get("reason", "No explanation available."))

                matched = job.get("matched_skills", [])
                missing = job.get("missing_skills", [])
                skill_col1, skill_col2 = st.columns(2)

                with skill_col1:
                    st.markdown("**Matched Skills**")
                    st.write(", ".join(matched) if matched else "No matching skills listed.")

                with skill_col2:
                    st.markdown("**Skills to Learn**")
                    st.write(", ".join(missing) if missing else "No missing skills listed.")

                apply_link = str(job.get("apply_link", ""))
                if apply_link.startswith(("https://", "http://")):
                    st.markdown(f"[Open application information]({apply_link})")

                if "(sample)" in str(job.get("company", "")).lower():
                    st.caption(
                        "Sample dataset entry — this is not a verified live vacancy. "
                        "Check the employer's official careers page before applying."
                    )

    st.divider()

    # Skill gaps
    st.header("🧠 Your Skill Gap Analysis")
    st.caption(
        "These skills appear in shortlisted dataset roles but were not detected in your resume."
    )

    if not gaps:
        st.info("No missing skills were identified in the current shortlist.")
    else:
        for gap in gaps:
            skill = gap.get("skill", "Unknown")
            priority = str(gap.get("priority", "Medium"))
            missing_count = gap.get("missing_in_jobs", 0)
            total_jobs = gap.get("out_of", 0)

            with st.container(border=True):
                gap_col, priority_col = st.columns([3, 1])
                with gap_col:
                    st.subheader(skill)
                    st.write(
                        f"Required in {missing_count} out of {total_jobs} shortlisted roles."
                    )
                with priority_col:
                    st.metric("Priority", priority)

    st.divider()

    # Career guidance
    st.header("🎯 AI Career Guidance")
    if report:
        st.markdown(report)
    else:
        st.info("No career guidance report is available.")

    st.divider()

    # Personalized interview questions
    st.header("🎤 Personalized Interview Preparation")
    st.write(
        "Generate practice questions using the skills and projects extracted from your resume."
    )

    if st.button("Generate My Interview Questions", use_container_width=True):
        try:
            with st.spinner("Preparing questions based on your resume..."):
                question_function = (
                    demo_generate_interview_questions
                    if DEMO
                    else generate_interview_questions
                )
                raw_questions = question_function(profile)
                questions = normalize_questions(raw_questions)

                if not questions:
                    st.warning("No interview questions could be generated. Please try again.")
                else:
                    st.session_state["interview_questions"] = questions
                    st.session_state["mock_interview_active"] = False
                    st.session_state["mock_interview_index"] = 0
                    st.session_state["mock_interview_feedback"] = {}
                    st.success(f"Generated {len(questions)} personalized questions!")
                    st.rerun()

        except Exception as error:
            st.error("Unable to generate interview questions.")
            st.exception(error)

    # Normalize saved questions too, protecting against older session data.
    questions = normalize_questions(
        st.session_state.get("interview_questions", [])
    )
    if questions:
        st.session_state["interview_questions"] = questions
        st.subheader("Your Interview Practice Set")

        for index, item in enumerate(questions, start=1):
            with st.container(border=True):
                st.markdown(f"**Question {index}: {item['category']}**")
                st.caption(f"Difficulty: {item['difficulty']}")
                st.write(item["question"])

                with st.expander("Show sample answer"):
                    st.write(
                        item["sample_answer"]
                        or "Prepare a structured answer using your own understanding and a practical example."
                    )

        st.info(
            "Try answering each question in your own words before opening the sample answer."
        )

    st.divider()

    # Interactive mock interview
    st.header("🎙️ Interactive Mock Interview")
    st.write("Answer one question at a time and review constructive feedback.")

    if not questions:
        st.markdown('<div class="cp-notice info">Generate your personalized interview questions above to start the mock interview.</div>', unsafe_allow_html=True)
    else:
        st.session_state.setdefault("mock_interview_active", False)
        st.session_state.setdefault("mock_interview_index", 0)
        st.session_state.setdefault("mock_interview_feedback", {})

        if not st.session_state["mock_interview_active"]:
            if st.button("▶ Start Mock Interview", use_container_width=True):
                st.session_state["mock_interview_active"] = True
                st.session_state["mock_interview_index"] = 0
                st.session_state["mock_interview_feedback"] = {}
                st.rerun()

        else:
            current_index = st.session_state["mock_interview_index"]
            total_questions = len(questions)

            if current_index >= total_questions:
                st.success("Mock interview completed!")

                feedback_items = list(
                    st.session_state["mock_interview_feedback"].values()
                )
                st.metric("Questions Attempted", len(feedback_items))
                st.subheader("Your Practice Summary")

                for index, feedback in enumerate(feedback_items, start=1):
                    st.markdown(f"**Question {index}**")
                    if isinstance(feedback, dict):
                        st.write(feedback.get("assessment", "Feedback unavailable."))

                if st.button("Restart Mock Interview", use_container_width=True):
                    st.session_state["mock_interview_index"] = 0
                    st.session_state["mock_interview_feedback"] = {}
                    st.rerun()

                if st.button("Finish Mock Interview", use_container_width=True):
                    st.session_state["mock_interview_active"] = False
                    st.rerun()

            else:
                current_question = questions[current_index]
                question_text = current_question["question"]

                st.progress((current_index + 1) / total_questions)
                st.caption(f"Question {current_index + 1} of {total_questions}")

                with st.container(border=True):
                    st.subheader(f"{current_question['category']} Interview Question")
                    st.caption(f"Difficulty: {current_question['difficulty']}")
                    st.markdown(f"### {question_text}")

                answer_key = f"mock_answer_{current_index}"
                existing_feedback = st.session_state["mock_interview_feedback"].get(
                    str(current_index)
                )

                if existing_feedback is None:
                    candidate_answer = st.text_area(
                        "Your answer",
                        key=answer_key,
                        height=170,
                        placeholder="Write your answer here. Your text will appear in black on white.",
                    )

                    if st.button("Submit Answer", use_container_width=True):
                        if not candidate_answer.strip():
                            st.warning("Please enter an answer before submitting.")
                        else:
                            try:
                                with st.spinner("Reviewing your answer..."):
                                    evaluation_function = (
                                        demo_evaluate_interview_answer
                                        if DEMO
                                        else evaluate_interview_answer
                                    )
                                    feedback = evaluation_function(
                                        question=question_text,
                                        answer=candidate_answer,
                                        profile=profile,
                                    )

                                    if not isinstance(feedback, dict):
                                        feedback = {
                                            "assessment": str(feedback),
                                            "strengths": [],
                                            "improvements": [],
                                            "suggestion": "",
                                        }

                                    st.session_state["mock_interview_feedback"][
                                        str(current_index)
                                    ] = feedback
                                st.rerun()

                            except Exception as error:
                                st.error("Unable to evaluate your answer.")
                                st.exception(error)

                else:
                    st.subheader("📝 Feedback")
                    st.write(existing_feedback.get("assessment", "No assessment provided."))

                    st.markdown("**What you did well**")
                    strengths = existing_feedback.get("strengths", [])
                    if strengths:
                        for point in strengths:
                            st.write(f"- {point}")
                    else:
                        st.write("Keep practising clear and structured explanations.")

                    st.markdown("**Areas to improve**")
                    improvements = existing_feedback.get("improvements", [])
                    if improvements:
                        for point in improvements:
                            st.write(f"- {point}")
                    else:
                        st.write("No specific improvement points were returned.")

                    st.markdown("**Suggestion**")
                    st.write(existing_feedback.get("suggestion", ""))

                    with st.expander("View sample answer"):
                        st.write(
                            current_question["sample_answer"]
                            or "Build your answer with a definition, explanation, and example."
                        )

                    if st.button("➡ Next Question", use_container_width=True):
                        st.session_state["mock_interview_index"] += 1
                        st.rerun()

    st.divider()

    # Download report
    st.markdown('<div class="cp-notice">✓ Your career analysis is ready. Use the recommendations to plan your next steps.</div>', unsafe_allow_html=True)
    st.download_button(
        label="⬇ Download Career Analysis",
        data=st.session_state.get("download_report", ""),
        file_name="CareerPilot_Career_Analysis.md",
        mime="text/markdown",
        use_container_width=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()
st.markdown(
    "<p style='text-align:center; color:#333333;'>Built with ❤️ | CareerPilot AI</p>",
    unsafe_allow_html=True,
)
