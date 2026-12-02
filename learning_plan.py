
import streamlit as st
import pandas as pd
from datetime import datetime
from urllib.parse import quote_plus
from pathlib import Path

from database import (
    assessments_collection,
    learning_resources_collection,
    progress_collection
)


# =====================================================
# CAREER REQUIREMENTS
# =====================================================

CAREER_REQUIREMENTS = {
    "AI / ML Engineer": {
        "Python": 85, "SQL": 60, "DSA": 70,
        "Machine Learning": 90, "Problem Solving": 85
    },
    "Data Scientist": {
        "Python": 80, "SQL": 80, "DSA": 55,
        "Machine Learning": 90, "Problem Solving": 85
    },
    "Data Analyst": {
        "Python": 60, "SQL": 90, "DSA": 40,
        "Machine Learning": 55, "Problem Solving": 70
    },
    "Python Developer": {
        "Python": 90, "SQL": 60, "DSA": 75,
        "Machine Learning": 40, "Problem Solving": 85
    },
    "Software Developer": {
        "Python": 70, "SQL": 60, "DSA": 90,
        "Machine Learning": 30, "Problem Solving": 90
    },
    "Backend Developer": {
        "Python": 80, "SQL": 85, "DSA": 70,
        "Machine Learning": 30, "Problem Solving": 85
    },
    "Machine Learning Developer": {
        "Python": 85, "SQL": 60, "DSA": 70,
        "Machine Learning": 95, "Problem Solving": 90
    },
    "Business / Data Intelligence Analyst": {
        "Python": 55, "SQL": 85, "DSA": 35,
        "Machine Learning": 50, "Problem Solving": 80
    }
}


# =====================================================
# LEARNING CONTENT
# =====================================================

LEARNING_RESOURCES = {
    "Python": {
        "topics": [
            "Python fundamentals",
            "Functions and modules",
            "Lists, dictionaries and sets",
            "Object-oriented programming",
            "File handling",
            "NumPy and Pandas"
        ],
        "practice": "Write a program using functions and dictionaries."
    },
    "SQL": {
        "topics": [
            "SELECT and WHERE",
            "ORDER BY and GROUP BY",
            "Aggregate functions",
            "JOIN operations",
            "Subqueries",
            "Database design"
        ],
        "practice": "Write queries to filter, group and join tables."
    },
    "DSA": {
        "topics": [
            "Arrays and strings",
            "Linked lists",
            "Stacks and queues",
            "Searching and sorting",
            "Trees and graphs",
            "Time and space complexity"
        ],
        "practice": "Solve three problems and explain their time complexity."
    },
    "Machine Learning": {
        "topics": [
            "Machine learning fundamentals",
            "Supervised and unsupervised learning",
            "Regression and classification",
            "Clustering",
            "Train-test split",
            "Model evaluation"
        ],
        "practice": "Train a simple model and evaluate its predictions."
    },
    "Problem Solving": {
        "topics": [
            "Understanding a problem",
            "Algorithm design",
            "Pseudocode and flowcharts",
            "Breaking problems into steps",
            "Debugging",
            "Divide and conquer"
        ],
        "practice": "Solve a programming problem and test edge cases."
    }
}


# =====================================================
# CAREER-SPECIFIC LEARNING FOCUS
# =====================================================

CAREER_LEARNING_FOCUS = {
    "AI / ML Engineer": "AI model development and evaluation",
    "Data Scientist": "data exploration, statistical analysis and predictive modelling",
    "Data Analyst": "data cleaning, querying, analysis and reporting",
    "Python Developer": "Python application development and maintainable code",
    "Software Developer": "software design, implementation and testing",
    "Backend Developer": "server-side development, APIs and database integration",
    "Machine Learning Developer": "machine-learning pipelines, model training and deployment",
    "Business / Data Intelligence Analyst": "business data analysis, reporting and decision support"
}


# These are SkillPath project ideas, not verbatim O*NET task statements.
CAREER_PROJECT_BRIEFS = {
    "AI / ML Engineer": "Prepare a small dataset, train a classification model, evaluate it, and explain its limitations.",
    "Data Scientist": "Explore a dataset, clean missing values, identify patterns, and present an evidence-based finding.",
    "Data Analyst": "Use a sample business dataset to answer questions with SQL and summarize the results in a report.",
    "Python Developer": "Build a small Python command-line application with functions, input validation, and file handling.",
    "Software Developer": "Design and implement a small application feature, test normal and edge cases, and document the design.",
    "Backend Developer": "Design a simple API workflow, validate inputs, and demonstrate how data is stored and retrieved.",
    "Machine Learning Developer": "Build a repeatable model-training workflow with preprocessing, train-test separation, and evaluation.",
    "Business / Data Intelligence Analyst": "Analyse a business dataset, create summary queries, identify a trend, and communicate a decision-oriented insight."
}


def get_personalized_learning_content(career, skill, gap):
    """
    Rule-based selection using career context and the existing skill gap.
    This does not generate an AI prediction or change assessment scores.
    """
    all_topics = LEARNING_RESOURCES[skill]["topics"]
    career_focus = CAREER_LEARNING_FOCUS.get(
        career, "career-related practical application"
    )

    if gap >= 30:
        level = "Foundation"
        topics = all_topics[:4]
        practice = (
            f"Complete a beginner-level {skill} exercise related to "
            f"{career_focus}. Explain each step and test the result."
        )
    elif gap >= 15:
        level = "Core practice"
        topics = all_topics[1:5]
        practice = (
            f"Complete a small {skill} task related to {career_focus}. "
            "Use at least two concepts from the topics above."
        )
    elif gap > 0:
        level = "Applied practice"
        topics = all_topics[2:]
        practice = (
            f"Build a small practical {skill} example relevant to "
            f"{career_focus}. Test it and document what you learned."
        )
    else:
        level = "Maintenance and extension"
        topics = all_topics[-2:]
        practice = (
            f"Complete an extension task using {skill} for "
            f"{career_focus}, then review and improve your solution."
        )

    return {
        "level": level,
        "career_focus": career_focus,
        "topics": topics,
        "practice": practice
    }


SKILL_NAMES = [
    "Python",
    "SQL",
    "DSA",
    "Machine Learning",
    "Problem Solving"
]


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def calculate_skill_gap(current_score, target_score):
    return max(0.0, target_score - current_score)


def get_priority(gap):
    if gap >= 30:
        return "High"
    elif gap >= 15:
        return "Medium"
    elif gap > 0:
        return "Low"
    return "Maintenance"


def calculate_weeks(gap):
    if gap >= 30:
        return 4
    elif gap >= 15:
        return 3
    elif gap > 0:
        return 2
    return 1


def youtube_search_url(skill, topic):
    query = quote_plus(
        f"{skill} {topic} tutorial for beginners"
    )
    return (
        f"https://www.youtube.com/results?search_query={query}"
    )


# =====================================================
# LOAD CAREER TECHNOLOGIES
# =====================================================

def load_career_technologies(career):

    base_dir = Path(__file__).resolve().parent

    file_path = (
        base_dir
        / "dataset_sources"
        / "career_technology_recommendations.csv"
    )

    if not file_path.exists():
        return pd.DataFrame()

    try:
        df = pd.read_csv(file_path)

        career_data = df[
            df["Career"].astype(str).str.strip() == career
        ].copy()

        career_data["In Demand"] = (
            career_data["In Demand"]
            .astype(str)
            .str.upper()
        )

        career_data["Hot Technology"] = (
            career_data["Hot Technology"]
            .astype(str)
            .str.upper()
        )

        career_data["Priority"] = (
            career_data["In Demand"].eq("Y").astype(int) * 2
            + career_data["Hot Technology"].eq("Y").astype(int)
        )

        career_data = career_data.sort_values(
            by=["Priority", "Workplace Example"],
            ascending=[False, True]
        )

        return career_data.drop_duplicates(
            subset=["Workplace Example"]
        )

    except Exception as error:
        st.error(
            f"Unable to load O*NET technologies: {error}"
        )
        return pd.DataFrame()


# =====================================================
# LOAD OCCUPATION-SPECIFIC TECHNOLOGY SUGGESTIONS
# =====================================================

def get_occupation_technology_suggestions(career, limit=5):
    """Get technology examples from the existing O*NET-derived dataset."""
    technology_df = load_career_technologies(career)

    if technology_df.empty or "Workplace Example" not in technology_df.columns:
        return []

    names = (
        technology_df["Workplace Example"]
        .dropna()
        .astype(str)
        .str.strip()
    )
    names = [
        name for name in names
        if name and name.lower() not in {"nan", "none"}
    ]
    return list(dict.fromkeys(names))[:limit]


# =====================================================
# LOAD O*NET OCCUPATIONAL SKILL REQUIREMENTS
# =====================================================

def load_onet_career_requirements(career):

    base_dir = Path(__file__).resolve().parent

    file_path = (
        base_dir
        / "dataset_sources"
        / "onet_career_requirements_validated.csv"
    )

    if not file_path.exists():
        st.warning(
            "Validated O*NET career requirements file not found."
        )
        return pd.DataFrame()

    try:
        df = pd.read_csv(file_path)

        required_columns = [
            "Career",
            "Element Name",
            "Skill_Group",
            "Importance",
            "Level",
            "Mapping_Type"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            st.error(
                f"O*NET dataset is missing columns: {missing_columns}"
            )
            return pd.DataFrame()

        career_data = df[
            df["Career"].astype(str).str.strip() == career
        ].copy()

        career_data["Importance"] = pd.to_numeric(
            career_data["Importance"],
            errors="coerce"
        )

        career_data["Level"] = pd.to_numeric(
            career_data["Level"],
            errors="coerce"
        )

        career_data = career_data.dropna(
            subset=[
                "Element Name",
                "Importance",
                "Level"
            ]
        )

        career_data = career_data.sort_values(
            by="Importance",
            ascending=False
        )

        return career_data

    except Exception as error:
        st.error(
            f"Unable to load O*NET career requirements: {error}"
        )
        return pd.DataFrame()




# =====================================================
# LOAD ASSESSMENT-TO-O*NET SKILL MAPPING
# =====================================================

def load_assessment_onet_mapping(career):

    base_dir = Path(__file__).resolve().parent

    file_path = (
        base_dir
        / "dataset_sources"
        / "onet_assessment_skill_mapping.csv"
    )

    if not file_path.exists():
        st.warning(
            "Assessment-to-O*NET mapping file not found."
        )
        return pd.DataFrame()

    try:
        df = pd.read_csv(file_path)

        required_columns = [
            "Career",
            "Assessment_Domain",
            "O*NET Skill",
            "Importance",
            "Mapping_Directness",
            "Mapping_Status",
            "Mapping_Rationale",
            "Occupation_Mapping_Type"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            st.error(
                f"Mapping dataset is missing columns: {missing_columns}"
            )
            return pd.DataFrame()

        career_data = df[
            df["Career"].astype(str).str.strip() == career
        ].copy()

        career_data["Importance"] = pd.to_numeric(
            career_data["Importance"],
            errors="coerce"
        )

        career_data = career_data[
            career_data["Mapping_Status"] == "Matched"
        ].copy()

        career_data = career_data.sort_values(
            by=["Assessment_Domain", "Importance"],
            ascending=[True, False]
        )

        return career_data

    except Exception as error:
        st.error(
            f"Unable to load assessment-to-O*NET mapping: {error}"
        )
        return pd.DataFrame()


# =====================================================
# LEARNING PLAN PAGE
# =====================================================

def learning_plan_page():

    student = st.session_state.get("student")

    if not student:
        st.warning("Please login first.")
        return


    # -------------------------------------------------
    # LEARNING STUDIO — COMPACT DASHBOARD LAYOUT
    # -------------------------------------------------
    latest_assessment = assessments_collection.find_one(
        {"student_email": student["email"]},
        sort=[("completed_at", -1)]
    )
    if not latest_assessment:
        st.warning("Please complete the skill assessment first.")
        if st.button("📝 Take Assessment", use_container_width=True):
            st.session_state["page"] = "assessment"
            st.rerun()
        return

    raw_scores = latest_assessment.get("scores", {})
    current_scores = {}
    for skill in SKILL_NAMES:
        try:
            score = float(raw_scores.get(skill, 0))
        except (TypeError, ValueError):
            score = 0.0
        current_scores[skill] = max(0.0, min(100.0, score))

    recommended_career = st.session_state.get("recommended_career")
    if recommended_career not in CAREER_REQUIREMENTS:
        st.warning("No valid ML-recommended career is available. Please visit Career Guidance and generate your career recommendation first.")
        if st.button("Go to Career Guidance"):
            st.session_state["page"] = "career"
            st.rerun()
        return

    if st.session_state.get("_last_synced_ml_career") != recommended_career:
        st.session_state["learning_career_selector"] = recommended_career
        st.session_state["_last_synced_ml_career"] = recommended_career
    st.markdown("""
    <style>
    .lp-hero{padding:22px 26px;border:1px solid #386fbd;border-radius:20px;background:radial-gradient(circle at 88% 20%,rgba(34,211,238,.24),transparent 27%),linear-gradient(115deg,#17194c 0%,#123b70 58%,#07576c 100%);box-shadow:0 14px 34px rgba(0,0,0,.24);margin:0 0 14px}
    .lp-eyebrow{font-size:12px;letter-spacing:2px;font-weight:900;color:#8be9f5;text-transform:uppercase;margin-bottom:5px}
     .lp-title{font-size:clamp(32px,3.4vw,44px);line-height:1.15;font-weight:900;color:#fff;margin:0 0 7px}
    .lp-subtitle{font-size:16px;line-height:1.5;color:#e2edff;margin:0;max-width:850px}
    .lp-panel{height:100%;padding:20px 21px;border:1px solid #3479a9;border-radius:17px;background:linear-gradient(145deg,#102d50,#0c2440);box-shadow:0 8px 20px rgba(0,0,0,.17)}
    .lp-panel-title{font-size:20px;font-weight:900;color:#f8fbff;margin:0 0 9px}
    .lp-kpi{height:100%;min-height:118px;padding:17px 19px;border:1px solid #3676a6;border-top:3px solid #22d3ee;border-radius:15px;background:linear-gradient(145deg,#15365b,#102843)}
    .lp-kpi-label{font-size:14px;color:#c8dcf3;font-weight:800;margin-bottom:5px}.lp-kpi-value{font-size:30px;line-height:1.15;font-weight:900;color:#fff;overflow-wrap:anywhere}.lp-kpi-note{font-size:13px;color:#a9c6e3;margin-top:4px}
     .lp-takeaway{padding:12px 0;border-bottom:1px solid rgba(151,190,224,.22);font-size:15px;color:#edf6ff;line-height:1.5}.lp-takeaway:last-child{border-bottom:0}
    .lp-skill{height:100%;min-height:185px;padding:17px 12px;border:1px solid #3874a2;border-radius:14px;background:linear-gradient(155deg,#16365a,#102842);text-align:center}
    .lp-skill-name{min-height:42px;font-size:15px;line-height:1.2;font-weight:900;color:#fff}.lp-skill-score{font-size:23px;font-weight:900;color:#fff;margin:5px 0 1px}.lp-skill-target{font-size:12px;color:#c1d4e9}.lp-track{height:9px;border-radius:99px;background:#2b4b6b;margin:8px 0;overflow:hidden}.lp-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#818cf8,#22d3ee)}
    .lp-pill{display:inline-block;padding:5px 10px;border-radius:99px;font-size:12px;font-weight:900;background:rgba(245,158,11,.16);color:#fcd34d;border:1px solid rgba(245,158,11,.35)}.lp-pill.high{background:rgba(248,113,113,.16);color:#fca5a5;border-color:rgba(248,113,113,.4)}.lp-pill.low{background:rgba(52,211,153,.14);color:#6ee7b7;border-color:rgba(52,211,153,.35)}
    .lp-week{height:100%;min-height:118px;padding:14px 11px;border:1px solid #5368b6;border-top:2px solid #9b70ff;border-radius:13px;background:linear-gradient(145deg,#182d55,#102a47);text-align:center}.lp-week-day{font-size:14px;font-weight:900;color:#67e8f9;margin-bottom:5px}.lp-week-task{font-size:13px;line-height:1.35;color:#e8f1ff}
    .lp-mini-row{display:flex;justify-content:space-between;gap:12px;padding:10px 0;border-bottom:1px solid rgba(148,190,225,.2);font-size:14px;color:#e7f2ff}.lp-mini-row:last-child{border-bottom:0}.lp-resource{display:block;padding:10px 0;border-bottom:1px solid rgba(148,190,225,.2);font-size:14px;color:#dff6ff!important;text-decoration:none}.lp-resource:hover{color:#67e8f9!important} .lp-tech{font-size:14px;color:#eaf4ff;padding:4px 0}.lp-tech b{color:#4ade80;margin-right:7px}
    .lp-section-kicker{font-size:12px;letter-spacing:1.7px;text-transform:uppercase;color:#9fb4ff;font-weight:900;margin:4px 0}.lp-section-title{font-size:25px!important;font-weight:900!important;color:#f8fbff!important;margin:0 0 4px!important}.lp-section-copy{font-size:15px;color:#c7d9ef;line-height:1.45;margin:0 0 12px}
    .stApp [data-testid="stMainBlockContainer"]{max-width:1550px;padding-top:1rem;padding-bottom:2.5rem}
    .stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp [data-testid="stMarkdownContainer"] h1,.stApp [data-testid="stMarkdownContainer"] h2,.stApp [data-testid="stMarkdownContainer"] h3,.stApp [data-testid="stMarkdownContainer"] h4{color:#f8fafc!important;opacity:1!important}
    .stApp p,.stApp li,.stApp label,.stApp [data-testid="stCaptionContainer"]{color:#dce8f7}
    .stApp [data-testid="stMetric"]{background:linear-gradient(145deg,#15365b,#102843)!important;border:1px solid #3676a6!important;border-radius:14px!important}
    .stApp [data-testid="stMetricLabel"],.stApp [data-testid="stMetricLabel"] *{color:#c8dcf3!important}.stApp [data-testid="stMetricValue"],.stApp [data-testid="stMetricValue"] *{color:#fff!important}
    .stApp [data-testid="stExpander"]{background:#102a47!important;border:1px solid #426b92!important;border-radius:13px!important;margin:7px 0!important;overflow:hidden}
    .stApp [data-testid="stExpander"] summary,.stApp [data-testid="stExpander"] summary p,.stApp [data-testid="stExpander"] summary span{color:#f8fbff!important;background:#153353!important;font-weight:800!important}
    .stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"]{background:#102a47!important}.stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"] p,.stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"] li{color:#e5effb!important}
    .stApp [data-testid="stProgress"]>div{height:9px!important;background:#294665!important;border-radius:99px;overflow:hidden}.stApp [data-testid="stProgress"]>div>div{background:linear-gradient(90deg,#818cf8,#22d3ee)!important}
    .stApp [data-testid="stMainBlockContainer"] .stButton>button{min-height:43px;border-radius:12px;border:1px solid #5ab9d8;background:linear-gradient(105deg,#6444db,#0786a0);color:#fff;font-weight:850}
    div[data-baseweb="select"]>div{background:#172b49!important;border-color:#527394!important}div[data-baseweb="select"] *{color:#f8fafc!important}
    .stApp [data-testid="stDataFrame"]{border-radius:12px;overflow:hidden}
    /* Responsive technology table stays within its existing card. */
    .lp-tech-table-wrap{width:100%;max-width:100%;overflow-x:hidden;border:1px solid #426b92;border-radius:12px;background:#f8fafc;container-type:inline-size}
    .lp-tech-table{width:100%;max-width:100%;border-collapse:collapse;table-layout:fixed;color:#172033;font-size:14px}
    .lp-tech-table th,.lp-tech-table td{padding:8px 9px;border:1px solid #d7e0ea;text-align:left;vertical-align:top;overflow-wrap:anywhere;word-break:break-word;white-space:normal}
    .lp-tech-table th{background:#e8eef6;font-weight:850}
    .lp-tech-table th:nth-child(1){width:23%}.lp-tech-table th:nth-child(2){width:29%}.lp-tech-table th:nth-child(3){width:9%}.lp-tech-table th:nth-child(4){width:13%}.lp-tech-table th:nth-child(5){width:26%}
    @container (max-width: 420px){
        .lp-tech-table thead{display:none}
        .lp-tech-table,.lp-tech-table tbody,.lp-tech-table tr,.lp-tech-table td{display:block;width:100%}
        .lp-tech-table tr{border-bottom:8px solid #102a47}
        .lp-tech-table td{display:grid;grid-template-columns:minmax(92px,38%) minmax(0,1fr);gap:8px;padding:7px 9px}
        .lp-tech-table td::before{content:attr(data-label);font-weight:800;color:#334155}
    }
    /* Larger, more readable dashboard typography and roomier cards */
    .stApp [data-testid="stMainBlockContainer"]{font-size:17px!important}
    .stApp [data-testid="stMainBlockContainer"] p,
    .stApp [data-testid="stMainBlockContainer"] li,
    .stApp [data-testid="stMainBlockContainer"] label,
    .stApp [data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"]{
        font-size:16px!important;line-height:1.6!important
    }
    .lp-panel-title{font-size:22px!important}
    .lp-kpi-label{font-size:16px!important}
    .lp-kpi-note{font-size:15px!important}
    .lp-takeaway{font-size:16px!important}
    .lp-skill-name{font-size:17px!important}
    .lp-skill-target{font-size:14px!important}
    .lp-pill{font-size:14px!important}
    .lp-week-day{font-size:16px!important}
    .lp-week-task{font-size:15px!important}
    .lp-mini-row,.lp-resource,.lp-tech{font-size:15px!important}
    .lp-section-title{font-size:27px!important}
    .lp-section-copy{font-size:16px!important}
    .lp-panel{border-radius:19px;box-shadow:0 10px 25px rgba(0,0,0,.22)}
    .lp-kpi{border-radius:18px}
    .lp-skill{border-radius:17px}
    .lp-week{border-radius:16px}
    .stApp [data-testid="stExpander"]{margin:10px 0!important;border-radius:16px!important}
    .stApp [data-testid="stExpander"] summary{min-height:54px!important;padding:12px 16px!important}
    .stApp [data-testid="stExpander"] summary p,
    .stApp [data-testid="stExpander"] summary span{font-size:16px!important}
    .stApp [data-testid="stExpander"] [data-testid="stExpanderDetails"]{padding:18px!important}
    .stApp [data-testid="stMainBlockContainer"] .stButton>button{min-height:52px!important;font-size:16px!important}
    div[data-baseweb="select"]>div{min-height:48px!important;font-size:16px!important}
    @media(max-width:900px){
        .lp-tech-table thead{display:none}
        .lp-tech-table,.lp-tech-table tbody,.lp-tech-table tr,.lp-tech-table td{display:block;width:100%}
        .lp-tech-table tr{border-bottom:8px solid #102a47}
        .lp-tech-table td{display:grid;grid-template-columns:minmax(92px,38%) minmax(0,1fr);gap:8px;padding:7px 9px}
        .lp-tech-table td::before{content:attr(data-label);font-weight:800;color:#334155}
        .lp-skill{min-height:170px}
        .lp-hero{padding:18px}
        .lp-title{font-size:30px}
        .lp-panel{padding:16px}
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div class='lp-hero' style='display:flex;align-items:center;justify-content:space-between;gap:18px'><div><div class='lp-eyebrow'>SkillPath AI · Your growth journey</div><div class='lp-title'>📚 Personalized Learning Plan</div><p class='lp-subtitle'>A structured, career-focused roadmap based on your assessment. Build the right skills, practise consistently, and track your progress.</p></div><div style='font-size:58px;min-width:100px;text-align:center;filter:drop-shadow(0 8px 14px rgba(34,211,238,.35))'>🎓💻</div></div>", unsafe_allow_html=True)

    # Career selector and ML recommendation in one row.
    career_col, recommendation_col = st.columns([1.45, 1], gap="medium")
    with career_col:
        st.markdown('<div class="lp-panel-title">🎯 Choose Your Target Career</div>', unsafe_allow_html=True)
        selected_career = st.selectbox(
            "Build a learning roadmap for:",
            list(CAREER_REQUIREMENTS.keys()),
            key="learning_career_selector",
            label_visibility="collapsed"
        )
    with recommendation_col:
        st.markdown('<div class="lp-panel-title">🏅 ML-Recommended Career</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="lp-panel"><div style="font-size:11px;color:#fcd34d;font-weight:800">MODEL RECOMMENDATION</div><div style="font-size:20px;font-weight:900;color:#fff;margin-top:5px">{recommended_career}</div></div>', unsafe_allow_html=True)

    if selected_career != recommended_career:
        st.info("You selected an alternative career. The learning roadmap uses that career's configured skill targets.")
    else:
        st.caption("Your selected learning goal matches the current ML career recommendation.")

    target_scores = CAREER_REQUIREMENTS[selected_career]
    mapping_df = load_assessment_onet_mapping(selected_career)
    onet_context = {}
    for skill in SKILL_NAMES:
        domain_rows = mapping_df[mapping_df["Assessment_Domain"].astype(str).str.strip() == skill].copy() if not mapping_df.empty else pd.DataFrame()
        if not domain_rows.empty:
            domain_rows["Importance"] = pd.to_numeric(domain_rows["Importance"], errors="coerce")
            valid_rows = domain_rows.dropna(subset=["Importance"])
            related_skills = domain_rows["O*NET Skill"].dropna().astype(str).drop_duplicates().tolist()
            onet_importance = float(valid_rows["Importance"].max()) if not valid_rows.empty else None
        else:
            related_skills, onet_importance = [], None
        onet_context[skill] = {"onet_importance": onet_importance, "onet_related_skills": related_skills}

    skill_plan = []
    for skill in SKILL_NAMES:
        current = current_scores[skill]
        target = float(target_scores[skill])
        gap = calculate_skill_gap(current, target)
        skill_plan.append({
            "skill": skill, "score": current, "initial_score": current,
            "target_score": target, "gap": gap, "priority": get_priority(gap),
            "weeks": calculate_weeks(gap),
            "onet_importance": onet_context[skill]["onet_importance"],
            "onet_related_skills": onet_context[skill]["onet_related_skills"],
            "status": "Completed" if gap == 0 else "Not Started"
        })
    priority_order = {"High": 0, "Medium": 1, "Low": 2, "Maintenance": 3}
    skill_plan.sort(key=lambda item: (priority_order[item["priority"]], -(item["onet_importance"] if item["onet_importance"] is not None else -1), -item["gap"], item["skill"]))
    skills_to_improve = sum(1 for item in skill_plan if item["gap"] > 0)
    targets_met = len(skill_plan) - skills_to_improve
    total_weeks = max(item["weeks"] for item in skill_plan)

    st.markdown('<div class="lp-section-kicker">Your learning snapshot</div>', unsafe_allow_html=True)
    kpis = [
        ("🎯 Skill Average", f"{sum(item['score'] for item in skill_plan)/len(skill_plan):.0f}%", "Current assessment average"),
        ("🗓️ Estimated Duration", f"{total_weeks} Weeks", "Suggested study time"),
        ("🧠 Skills to Improve", str(skills_to_improve), "Key skill areas"),
        ("🏁 Targets Met", f"{targets_met} / {len(skill_plan)}", "Configured targets completed")
    ]
    kpi_cols = st.columns(4, gap="small")
    for col, (label, value, note) in zip(kpi_cols, kpis):
        with col:
            st.markdown(f'<div class="lp-kpi"><div class="lp-kpi-label">{label}</div><div class="lp-kpi-value">{value}</div><div class="lp-kpi-note">{note}</div></div>', unsafe_allow_html=True)

    # Chart data and derived insights.
    chart_data = pd.DataFrame({"Current Score": [x["score"] for x in skill_plan], "Career Target": [x["target_score"] for x in skill_plan]}, index=[x["skill"] for x in skill_plan])
    strongest_skill = max(skill_plan, key=lambda item: item["score"])
    focus_skills = [x["skill"] for x in skill_plan if x["gap"] > 0]
    st.markdown('<div class="lp-section-kicker">01 · Understand your starting point</div>', unsafe_allow_html=True)
    chart_col, radar_col, take_col = st.columns([2.05, 1.05, 1.05], gap="small")
    with chart_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">📊 Current Skills vs Career Targets</div>', unsafe_allow_html=True)
            # Draw grouped (side-by-side) bars rather than stacked bars.
            # This keeps each student's score visually separate from the target.
            import matplotlib.pyplot as plt
            import numpy as np

            skills = chart_data.index.tolist()
            current_values = chart_data["Current Score"].astype(float).tolist()
            target_values = chart_data["Career Target"].astype(float).tolist()
            positions = np.arange(len(skills))
            bar_width = 0.36

            fig, ax = plt.subplots(figsize=(10.5, 5.0), dpi=130)
            fig.patch.set_alpha(0)
            ax.set_facecolor("#102747")
            ax.bar(positions - bar_width / 2, current_values, bar_width,
                   label="Current Score", color="#38BDF8", zorder=3)
            ax.bar(positions + bar_width / 2, target_values, bar_width,
                   label="Career Target", color="#A855F7", zorder=3)
            ax.set_xticks(positions)
            ax.set_xticklabels(skills, color="#E7F0FF", fontsize=10, rotation=0)
            ax.set_ylabel("Score (%)", color="#E7F0FF", fontsize=10)
            ax.set_ylim(0, 110)
            ax.set_yticks(np.arange(0, 101, 20))
            ax.tick_params(axis="y", colors="#D5E4F7", labelsize=9)
            ax.grid(axis="y", color="#49678D", alpha=0.45, linewidth=0.8, zorder=0)
            for spine in ax.spines.values():
                spine.set_color("#49678D")
            ax.legend(loc="upper left", frameon=False, labelcolor="#E7F0FF", fontsize=9, ncol=2)
            ax.margins(x=0.08)
            fig.tight_layout(pad=1.2)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
            st.caption("Current score and configured career target (%)")
    with radar_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">✦ Skill Balance</div>', unsafe_allow_html=True)
            # Lightweight SVG radar chart; no additional chart package required.
            import math
            cx, cy, radius = 112, 105, 76
            angles = [-math.pi/2 + i*2*math.pi/5 for i in range(5)]
            def radar_points(values):
                return " ".join(f"{cx + radius*max(0,min(100,float(v)))/100*math.cos(a):.1f},{cy + radius*max(0,min(100,float(v)))/100*math.sin(a):.1f}" for v,a in zip(values,angles))
            grid = "".join(f'<polygon points="{radar_points([level]*5)}" fill="none" stroke="#49678d" stroke-width="1"/>' for level in [20,40,60,80,100])
            current_poly = radar_points([x["score"] for x in skill_plan])
            target_poly = radar_points([x["target_score"] for x in skill_plan])
            radar_labels = "".join(f'<text x="{cx+ (radius+20)*math.cos(a):.1f}" y="{cy+ (radius+20)*math.sin(a):.1f}" fill="#dceaff" font-size="8" text-anchor="middle" dominant-baseline="middle">{x["skill"]}</text>' for x,a in zip(skill_plan,angles))
            radar_svg = f"<svg viewBox='0 0 224 224' width='100%' role='img' aria-label='Skill balance radar chart'>{grid}<polygon points='{target_poly}' fill='rgba(167,139,250,.10)' stroke='#a78bfa' stroke-width='2'/><polygon points='{current_poly}' fill='rgba(34,211,238,.20)' stroke='#22d3ee' stroke-width='2.5'/>" + "".join(f'<circle cx="{cx+radius*max(0,min(100,x["score"]))/100*math.cos(a):.1f}" cy="{cy+radius*max(0,min(100,x["score"]))/100*math.sin(a):.1f}" r="3.5" fill="#67e8f9"/>' for x,a in zip(skill_plan,angles)) + radar_labels + '</svg>'
            st.markdown(radar_svg, unsafe_allow_html=True)
            st.markdown('<div style="font-size:10px;color:#cbdcf1;text-align:center">🟦 Current score　🟪 Career target</div>', unsafe_allow_html=True)
    with take_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">💡 Key Takeaways</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="lp-takeaway">🟢 <b>Strongest skill:</b> {strongest_skill["skill"]} ({strongest_skill["score"]:.0f}%)</div><div class="lp-takeaway">🟡 <b>Needs focus:</b> {", ".join(focus_skills[:2]) if focus_skills else "No current gaps"}</div><div class="lp-takeaway">🟣 <b>Target career:</b> {selected_career}</div><div class="lp-takeaway">🔵 <b>Study plan:</b> {total_weeks} weeks</div>', unsafe_allow_html=True)
    st.caption("Career targets are prototype values configured in this project. O*NET indicators are not used as personal assessment scores.")

    # Main action-plan block: five skill cards beside a seven-day routine.
    st.markdown('<div class="lp-section-kicker">02 · Turn insights into action</div>', unsafe_allow_html=True)
    roadmap_col, routine_col = st.columns([1.75, 1], gap="small")
    with roadmap_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">📚 Your Personalized Roadmap</div><div style="font-size:12px;color:#c6d9ef;margin-bottom:10px">Focus on these skill areas to reach your target career.</div>', unsafe_allow_html=True)
            skill_cols = st.columns(5, gap="small")
            for col, item in zip(skill_cols, skill_plan):
                pclass = "high" if item["priority"] == "High" else ("low" if item["priority"] in ("Low", "Maintenance") else "")
                plabel = "On target" if item["gap"] == 0 else item["priority"]
                with col:
                    st.markdown(f'<div class="lp-skill"><div class="lp-skill-name">{item["skill"]}</div><div class="lp-skill-score">{item["score"]:.0f}%</div><div class="lp-skill-target">Target: {item["target_score"]:.0f}%</div><div class="lp-track"><div class="lp-fill" style="width:{max(0,min(100,item["score"])):.1f}%"></div></div><span class="lp-pill {pclass}">{plabel}</span></div>', unsafe_allow_html=True)
            st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
            for index, item in enumerate(skill_plan, start=1):
                skill = item["skill"]
                resource = get_personalized_learning_content(selected_career, skill, item["gap"])
                icon = "🟢" if item["gap"] == 0 else ("🔴" if item["priority"] == "High" else ("🟡" if item["priority"] == "Medium" else "🔵"))
                with st.expander(f"{icon} {skill} · {item['priority']} priority", expanded=False):
                    a,b,c = st.columns(3)
                    a.metric("Current", f"{item['score']:.0f}%")
                    b.metric("Target", f"{item['target_score']:.0f}%")
                    c.metric("Gap", f"{item['gap']:.0f} pts")
                    st.progress(int(round(item["score"])), text=f"Current assessment score: {item['score']:.1f}%")
                    st.write(f"**Career focus:** {resource['career_focus']} · **Learning stage:** {resource['level']}")
                    if item["onet_related_skills"]:
                        st.write("**Related O*NET skills:** " + ", ".join(item["onet_related_skills"]))
                        if item["onet_importance"] is not None:
                            st.caption(f"Highest related O*NET Importance: {item['onet_importance']:.2f}. This is occupational context, not your personal proficiency score.")
                    else:
                        st.caption("No matched O*NET skill relationship is available for this assessment domain.")
                    st.markdown("**Recommended topics**")
                    for topic in resource["topics"]:
                        st.write("• " + topic)
                    st.markdown("**Practice activity**")
                    st.write(resource["practice"])
                    st.markdown("**Mini project**")
                    st.write(CAREER_PROJECT_BRIEFS.get(selected_career, "Complete a practical project related to the selected career."))
                    st.markdown("**Video learning resources**")
                    for topic in resource["topics"][:3]:
                        st.markdown(f"- [{skill}: {topic} tutorial on YouTube]({youtube_search_url(skill, topic)})")
    with routine_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">🗓️ Suggested Weekly Study Routine</div>', unsafe_allow_html=True)
            weekly_plan = [
                ("Mon", "Learn core concepts", "📖"),
                ("Tue", "Practise exercises", "</>"),
                ("Wed", "Make notes & revise", "📝"),
                ("Thu", "Solve problems", "🎯"),
                ("Fri", "Build a mini task", "💻"),
                ("Sat", "Take a short test", "🧪"),
                ("Sun", "Review progress & plan", "📈")
            ]
            first_row = st.columns(4, gap="small")
            for i,(day,task,ico) in enumerate(weekly_plan[:4]):
                with first_row[i]:
                    st.markdown(f'<div class="lp-week"><div style="font-size:18px">{ico}</div><div class="lp-week-day">{day}</div><div class="lp-week-task">{task}</div></div>', unsafe_allow_html=True)
            second_row = st.columns(3, gap="small")
            for i,(day,task,ico) in enumerate(weekly_plan[4:]):
                with second_row[i]:
                    st.markdown(f'<div class="lp-week"><div style="font-size:18px">{ico}</div><div class="lp-week-day">{day}</div><div class="lp-week-task">{task}</div></div>', unsafe_allow_html=True)

    # Reference data panels in one row.
    st.markdown('<div class="lp-section-kicker">03 · Career reference and resources</div>', unsafe_allow_html=True)
    onet_skills_df = load_onet_career_requirements(selected_career)
    technology_df = load_career_technologies(selected_career)
    occupation_technologies = get_occupation_technology_suggestions(selected_career, limit=5)
    onet_col, tech_col, resource_col = st.columns([1,1,1], gap="small")
    with onet_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">📋 O*NET Occupational Context</div>', unsafe_allow_html=True)
            if onet_skills_df.empty:
                st.caption("O*NET occupational skills are unavailable for this career.")
            else:
                essential_count = onet_skills_df["Skill_Group"].astype(str).str.contains("Essential",case=False).sum()
                transferable_count = onet_skills_df["Skill_Group"].astype(str).str.contains("Transferable",case=False).sum()
                for label,value in [("Total Occupational Skills",len(onet_skills_df)),("Essential Skills",int(essential_count)),("Transferable Skills",int(transferable_count))]:
                    st.markdown(f'<div class="lp-mini-row"><span>{label}</span><b>{value}</b></div>', unsafe_allow_html=True)
                with st.expander("View detailed O*NET skills"):
                    for group_name,needle in [("Essential Skills","Essential"),("Transferable Skills","Transferable")]:
                        st.markdown(f"**{group_name}**")
                        subset = onet_skills_df[onet_skills_df["Skill_Group"].astype(str).str.contains(needle,case=False)]
                        st.dataframe(subset[["Element Name","Importance","Level","Mapping_Type"]].rename(columns={"Element Name":"Occupational Skill","Importance":"O*NET Importance","Level":"O*NET Level","Mapping_Type":"Occupation Mapping"}),use_container_width=True,hide_index=True)
                st.caption("O*NET values describe occupational requirements, not your assessment score.")
    with tech_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">💻 Career-Specific Technologies</div>', unsafe_allow_html=True)
            if technology_df.empty:
                st.caption("No technology recommendations are available for this career.")
            else:
                for tech in occupation_technologies:
                    st.markdown(f'<div class="lp-tech"><b>✓</b>{tech}</div>', unsafe_allow_html=True)
                with st.expander("View Recommended Technology Table", expanded=False):
                    import html

                    display_df = technology_df[
                        ["Workplace Example", "Element Name", "Hot Technology", "In Demand", "Mapping_Type"]
                    ].head(20).copy()

                    # Compact two-column technology grid keeps the reference
                    # inside its existing card without creating one long list.
                    technology_cards = []
                    for _, row in display_df.iterrows():
                        technology = html.escape(str(row["Workplace Example"]))
                        category = html.escape(str(row["Element Name"]))
                        hot = "Yes" if str(row["Hot Technology"]).strip().upper() in {"Y", "YES", "TRUE", "1"} else "No"
                        demand = "Yes" if str(row["In Demand"]).strip().upper() in {"Y", "YES", "TRUE", "1"} else "No"
                        mapping = html.escape(str(row["Mapping_Type"]))
                        technology_cards.append(
                            '<div class="lp-tech-grid-item">'
                            f'<div class="lp-tech-grid-name">{technology}</div>'
                            f'<div class="lp-tech-grid-category">{category}</div>'
                            f'<div class="lp-tech-grid-meta"><span><b>Hot:</b> {hot}</span>'
                            f'<span><b>In demand:</b> {demand}</span></div>'
                            f'<div class="lp-tech-grid-mapping"><b>Mapping:</b> {mapping}</div>'
                            '</div>'
                        )

                    table_html = (
                        '<style>'
                        '.lp-tech-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));'
                        'gap:9px;width:100%;max-width:100%;}'
                        '.lp-tech-grid-item{min-width:0;padding:14px 15px;border:1px solid #cbd8e6;'
                        'border-radius:9px;background:#f8fafc;color:#172033;overflow-wrap:anywhere;}'
                        '.lp-tech-grid-name{font-size:18px;font-weight:850;line-height:1.4;'
                        'color:#172554;margin-bottom:7px;}'
                        '.lp-tech-grid-category{font-size:16px;line-height:1.5;color:#334155;margin-bottom:9px;}'
                        '.lp-tech-grid-meta{display:flex;flex-wrap:wrap;gap:7px 14px;font-size:15px;'
                        'line-height:1.5;color:#334155;margin-bottom:7px;}'
                        '.lp-tech-grid-mapping{font-size:15px;line-height:1.5;color:#475569;}'
                        '@media(max-width:520px){.lp-tech-grid{grid-template-columns:1fr;}}'
                        '</style>'
                        '<div class="lp-tech-grid">' + ''.join(technology_cards) + '</div>'
                    )
                    st.markdown(table_html, unsafe_allow_html=True)

                st.caption("Occupational references, not verified assessments of current proficiency.")
    with resource_col:
        with st.container(border=True):
            st.markdown('<div class="lp-panel-title">▶️ Learning Resources</div>', unsafe_allow_html=True)
            shown = 0
            for item in skill_plan:
                rec = get_personalized_learning_content(selected_career,item["skill"],item["gap"])
                for topic in rec["topics"][:1]:
                    url = youtube_search_url(item["skill"],topic)
                    st.markdown(f'<a class="lp-resource" href="{url}" target="_blank">▶ {item["skill"]}: {topic} ↗</a>',unsafe_allow_html=True)
                    shown += 1
                    if shown >= 5: break
                if shown >= 5: break
            st.caption("Resources open YouTube search results for the relevant topic.")

    # Explicit assessment-domain to O*NET relationship section requested in the reference design.
    st.markdown('<div class="lp-section-kicker">04 · Assessment-to-occupation mapping</div><div class="lp-section-title">🔗 Assessment Skills and O*NET Relationships</div><p class="lp-section-copy">See how the five SkillPath assessment domains relate approximately to occupational skill categories.</p>', unsafe_allow_html=True)
    st.caption("These are approximate relationships, not direct measurements of personal proficiency. O*NET Importance is occupational context only.")
    if mapping_df.empty:
        st.info("No matched assessment-to-O*NET skill relationships are available for this career.")
    else:
        rel_cols = st.columns(2, gap="small")
        for i,domain in enumerate(SKILL_NAMES):
            domain_df = mapping_df[mapping_df["Assessment_Domain"].astype(str).str.strip() == domain].copy()
            with rel_cols[i%2]:
                with st.expander(f"📌 {domain} — {'Matched' if not domain_df.empty else 'No direct mapping'}", expanded=False):
                    if domain_df.empty:
                        st.info("No direct O*NET skill relationship is available for this domain.")
                    else:
                        display_mapping = domain_df[["O*NET Skill","Importance","Mapping_Directness","Occupation_Mapping_Type"]].rename(columns={"O*NET Skill":"Related Occupational Skill","Importance":"O*NET Importance","Mapping_Directness":"Relationship","Occupation_Mapping_Type":"Occupation Mapping"})
                        st.dataframe(display_mapping,use_container_width=True,hide_index=True)
                        st.caption(str(domain_df["Mapping_Rationale"].iloc[0]))
    st.caption("SQL has no direct O*NET skill mapping in this dataset. Approximate mappings must not be used as direct personal skill-gap measurements.")

    # Retain the existing save-to-MongoDB implementation below.

    # -------------------------------------------------
    # SAVE PLAN AND INITIAL PROGRESS
    # -------------------------------------------------

    st.markdown('<div class="lp-section-kicker">Save your roadmap</div><div class="lp-section-title">💾 Save My Learning Plan</div><p class="lp-section-copy">Store this career roadmap and initialize or update your progress record.</p>', unsafe_allow_html=True)

    st.caption(
        "Save the selected career roadmap and initialize "
        "its progress record."
    )

    # Style only the bottom Learning Plan action buttons to match the app theme.
    st.html("""
        <style>
        .st-key-learning_plan_actions [data-testid="stButton"] > button {
            width: 100% !important;
            min-height: 48px !important;
            height: auto !important;
            padding: 10px 12px !important;
            border: 1px solid rgba(103,232,249,.48) !important;
            border-radius: 12px !important;
            background: linear-gradient(100deg,#4F46E5 0%,#2563EB 55%,#0891B2 100%) !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-size: 13px !important;
            font-weight: 750 !important;
            box-shadow: 0 6px 16px rgba(8,145,178,.18) !important;
            opacity: 1 !important;
        }
        .st-key-learning_plan_actions [data-testid="stButton"] > button:hover {
            background: linear-gradient(100deg,#6366F1 0%,#3B82F6 55%,#06B6D4 100%) !important;
            border-color: rgba(103,232,249,.8) !important;
            color: #FFFFFF !important;
        }
        .st-key-learning_plan_actions [data-testid="stButton"] > button p {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }
        </style>
    """)
    with st.container(key="learning_plan_actions"):
        action_cols = st.columns(4, gap="small")
        with action_cols[0]:
            save_clicked = st.button(
                "💾 Save My Learning Plan",
                use_container_width=True,
                key="save_learning_plan"
            )
        with action_cols[1]:
            if st.button("📈 View Progress", use_container_width=True, key="learning_plan_view_progress"):
                st.session_state["page"] = "progress"
                st.rerun()
        with action_cols[2]:
            if st.button("🎯 Back to Career Guidance", use_container_width=True, key="learning_plan_back_career"):
                st.session_state["page"] = "career"
                st.rerun()
        with action_cols[3]:
            if st.button("🏠 Back to Dashboard", use_container_width=True, key="learning_plan_back_dashboard"):
                st.session_state["page"] = "dashboard"
                st.rerun()

    if save_clicked:
        now = datetime.now()

        learning_plan_data = {
            "student_email": student["email"],
            "student_name": student.get("name", ""),
            "target_career": selected_career,
            "recommended_career": recommended_career,
            "career_requirements": target_scores,
            "skills": skill_plan,
            "learning_priority_method": (
                "Existing skill-gap priority first; highest related "
                "O*NET Importance is a secondary ordering factor "
                "within the same priority level."
            ),
            "personalized_recommendations": {
                item["skill"]: get_personalized_learning_content(
                    selected_career, item["skill"], item["gap"]
                )
                for item in skill_plan
            },
            "occupation_specific_project": CAREER_PROJECT_BRIEFS.get(
                selected_career,
                "Complete a small practical task related to the selected occupation."
            ),
            "occupation_technology_references": occupation_technologies,
            "learning_recommendation_method": (
                "Rule-based selection using selected career, assessment "
                "skill gap and predefined learning content. O*NET "
                "Importance remains a separate secondary ordering factor."
            ),
            "total_weeks": total_weeks,
            "created_at": now
        }

        # Build the new checklist, preserving completion for matching
        # activities when the same student saves the same career plan again.
        learning_activities = {}

        for item in skill_plan:
            skill = item["skill"]
            recommendation = get_personalized_learning_content(
                selected_career, skill, item["gap"]
            )

            activity_items = [
                {
                    "title": topic,
                    "activity_type": "Learning topic",
                    "completed": False
                }
                for topic in recommendation["topics"]
            ]

            activity_items.append({
                "title": CAREER_PROJECT_BRIEFS.get(
                    selected_career,
                    "Complete a practical project related to the selected career."
                ),
                "activity_type": "Occupation-specific mini project",
                "completed": False
            })

            learning_activities[skill] = activity_items

        try:
            # Save the learning-plan history separately.
            learning_resources_collection.insert_one(
                learning_plan_data
            )

            # Reuse the latest progress record for this same career,
            # rather than creating a duplicate and resetting progress.
            existing_progress = progress_collection.find_one(
                {
                    "student_email": student["email"],
                    "target_career": selected_career
                },
                sort=[("created_at", -1)]
            )

            old_skills = (
                existing_progress.get("skills", {})
                if existing_progress else {}
            )
            old_activities = (
                existing_progress.get("learning_activities", {})
                if existing_progress else {}
            )

            progress_skills = {}

            for item in skill_plan:
                skill = item["skill"]
                old_skill = old_skills.get(skill, {})

                initial_score = old_skill.get(
                    "initial_score", item["score"]
                )
                current_score = old_skill.get(
                    "current_score", item["score"]
                )
                target_score = item["target_score"]
                gap = max(0.0, float(target_score) - float(current_score))

                if current_score >= target_score:
                    status = "Completed"
                elif current_score > initial_score:
                    status = "In Progress"
                else:
                    status = "Not Started"

                progress_skills[skill] = {
                    "initial_score": initial_score,
                    "current_score": current_score,
                    "target_score": target_score,
                    "gap": gap,
                    "status": status
                }

                # Preserve completed flags for activities whose title
                # and type are unchanged.
                old_items = old_activities.get(skill, [])
                old_status = {
                    (
                        activity.get("title"),
                        activity.get("activity_type")
                    ): bool(activity.get("completed", False))
                    for activity in old_items
                    if isinstance(activity, dict)
                }

                for activity in learning_activities[skill]:
                    activity_id = (
                        activity["title"],
                        activity["activity_type"]
                    )
                    activity["completed"] = old_status.get(
                        activity_id, False
                    )

            total_activities = sum(
                len(items) for items in learning_activities.values()
            )
            completed_activities = sum(
                1
                for items in learning_activities.values()
                for activity in items
                if activity.get("completed", False)
            )
            activity_completion_percent = (
                round(completed_activities / total_activities * 100)
                if total_activities else 0
            )

            target_progress_values = [
                min(
                    100.0,
                    data["current_score"] / data["target_score"] * 100
                )
                for data in progress_skills.values()
                if data["target_score"] > 0
            ]
            overall_progress = (
                round(sum(target_progress_values) / len(target_progress_values))
                if target_progress_values else 0
            )

            progress_data = {
                "student_email": student["email"],
                "student_name": student.get("name", ""),
                "target_career": selected_career,
                "skills": progress_skills,
                "learning_activities": learning_activities,
                "overall_progress": overall_progress,
                "activity_completion_percent": activity_completion_percent,
                "created_at": now,
                "updated_at": now
            }

            if existing_progress:
                progress_collection.update_one(
                    {"_id": existing_progress["_id"]},
                    {"$set": progress_data}
                )
                save_message = (
                    "Learning plan updated. Existing skill scores and "
                    "completed activities for this career were preserved."
                )
            else:
                progress_collection.insert_one(progress_data)
                save_message = (
                    "Learning plan and initial progress saved successfully!"
                )

            st.success(save_message)

        except Exception as error:
            st.error(f"Unable to save the learning plan: {error}")
