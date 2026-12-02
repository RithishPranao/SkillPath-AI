
import streamlit as st
from datetime import datetime
from pathlib import Path
import altair as alt
import html
import math

import joblib
import pandas as pd

from database import (
    assessments_collection,
    career_results_collection
)


def render_single_progress(value, label=""):
    """Render one custom progress track; avoids Streamlit's nested progress layers."""
    try:
        percentage = max(0.0, min(100.0, float(value) * 100))
    except (TypeError, ValueError):
        percentage = 0.0

    accessible_label = html.escape(label or f"{percentage:.1f}% complete")
    st.markdown(
        f"""
        <div role="group" aria-label="{accessible_label}"
             style="width:100%; margin:9px 0 13px 0;">
            <div style="
                width:100%;
                height:12px;
                background:#263b57;
                border:1px solid #7890ad;
                border-radius:999px;
                overflow:hidden;
                box-sizing:border-box;
                box-shadow:inset 0 1px 3px rgba(0,0,0,.45);">
                <div role="progressbar"
                     aria-valuemin="0"
                     aria-valuemax="100"
                     aria-valuenow="{percentage:.1f}"
                     style="
                        width:{percentage:.1f}%;
                        height:100%;
                        background:linear-gradient(90deg,#818cf8 0%,#22d3ee 100%);
                        border-radius:999px;
                        transition:width .35s ease;">
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# LOAD TRAINED ML MODEL
# =====================================================

MODEL_PATH = Path(__file__).resolve().parent / "career_model.pkl"


@st.cache_resource
def load_career_model():
    """Load and cache the trained career prediction model."""

    if not MODEL_PATH.exists():
        return None

    return joblib.load(MODEL_PATH)


# =====================================================
# CAREER PROFILES
# =====================================================

CAREER_PROFILES = {

    "AI / ML Engineer": {
        "skills": {
            "Python": 85,
            "SQL": 60,
            "DSA": 70,
            "Machine Learning": 90,
            "Problem Solving": 85
        }
    },

    "Data Scientist": {
        "skills": {
            "Python": 80,
            "SQL": 80,
            "DSA": 55,
            "Machine Learning": 90,
            "Problem Solving": 85
        }
    },

    "Data Analyst": {
        "skills": {
            "Python": 60,
            "SQL": 90,
            "DSA": 40,
            "Machine Learning": 55,
            "Problem Solving": 70
        }
    },

    "Python Developer": {
        "skills": {
            "Python": 90,
            "SQL": 60,
            "DSA": 75,
            "Machine Learning": 40,
            "Problem Solving": 85
        }
    },

    "Software Developer": {
        "skills": {
            "Python": 70,
            "SQL": 60,
            "DSA": 90,
            "Machine Learning": 30,
            "Problem Solving": 90
        }
    },

    "Backend Developer": {
        "skills": {
            "Python": 80,
            "SQL": 85,
            "DSA": 70,
            "Machine Learning": 30,
            "Problem Solving": 85
        }
    },

    "Machine Learning Developer": {
        "skills": {
            "Python": 85,
            "SQL": 60,
            "DSA": 70,
            "Machine Learning": 95,
            "Problem Solving": 90
        }
    },

    "Business / Data Intelligence Analyst": {
        "skills": {
            "Python": 55,
            "SQL": 85,
            "DSA": 35,
            "Machine Learning": 50,
            "Problem Solving": 80
        }
    }
}


# =====================================================
# CALCULATE CAREER MATCH
# =====================================================

def calculate_match(student_scores, career_requirements):

    total_difference = 0
    number_of_skills = len(career_requirements)

    if number_of_skills == 0:
        return 0

    for skill, required_score in career_requirements.items():

        student_score = float(
            student_scores.get(skill, 0)
        )

        difference = abs(
            student_score - required_score
        )

        total_difference += difference

    average_difference = (
        total_difference / number_of_skills
    )

    match_percentage = round(
        max(0, 100 - average_difference)
    )

    return match_percentage


# =====================================================
# FIND SKILL GAPS FOR CAREER
# =====================================================

def find_career_gaps(student_scores, career_requirements):

    gaps = []

    for skill, required_score in career_requirements.items():

        student_score = float(
            student_scores.get(skill, 0)
        )

        if student_score < required_score:

            gap = required_score - student_score

            gaps.append({
                "skill": skill,
                "student_score": student_score,
                "required_score": required_score,
                "gap": gap
            })

    gaps.sort(
        key=lambda item: item["gap"],
        reverse=True
    )

    return gaps


# =====================================================
# CAREER MATCHING PAGE
# =====================================================

def career_matching_page():

    # -------------------------------------------------
    # AUTHENTICATION AND LATEST ASSESSMENT
    # -------------------------------------------------

    student = st.session_state.get("student")

    if not student:
        st.warning("Please login first.")
        return

    latest_assessment = assessments_collection.find_one(
        {"student_email": student["email"]},
        sort=[("completed_at", -1)]
    )

    if not latest_assessment:
        st.warning("Please complete the skill assessment first.")
        if st.button(
            "📝 Take Assessment",
            use_container_width=True,
            key="career_guidance_take_assessment"
        ):
            st.session_state["page"] = "assessment"
            st.rerun()
        return

    student_scores = latest_assessment.get("scores", {})

    feature_names = [
        "Python",
        "SQL",
        "DSA",
        "Machine Learning",
        "Problem Solving"
    ]

    input_scores = {}
    for skill in feature_names:
        try:
            score = float(student_scores.get(skill, 0))
        except (TypeError, ValueError):
            score = 0.0
        input_scores[skill] = max(0.0, min(100.0, score))

    overall_score = latest_assessment.get("overall_score", 0)
    try:
        overall_score = float(overall_score or 0)
    except (TypeError, ValueError):
        overall_score = 0.0

    # -------------------------------------------------
    # ML CAREER PREDICTION (UNCHANGED MODEL LOGIC)
    # -------------------------------------------------

    try:
        model = load_career_model()

        if model is None:
            st.error(
                "Career model not found. Please run train_model.py first."
            )
            return

        input_df = pd.DataFrame(
            [input_scores],
            columns=feature_names
        )
        predicted_career = str(model.predict(input_df)[0])

        if predicted_career not in CAREER_PROFILES:
            st.error(
                "The model predicted a career that is not present in "
                "the configured career profiles. Check the dataset labels "
                "and retrain the model."
            )
            return

    except Exception as error:
        st.error(f"Unable to generate the career prediction: {error}")
        return

    # -------------------------------------------------
    # CALCULATE ALL RULE-BASED CAREER MATCHES (UNCHANGED)
    # -------------------------------------------------

    career_matches = []

    for career, profile in CAREER_PROFILES.items():
        match_percentage = calculate_match(
            input_scores,
            profile["skills"]
        )
        gaps = find_career_gaps(
            input_scores,
            profile["skills"]
        )
        strong_skills = [
            skill
            for skill, required_score in profile["skills"].items()
            if input_scores.get(skill, 0) >= required_score
        ]

        career_matches.append({
            "career": career,
            "match": match_percentage,
            "gaps": gaps,
            "strong_skills": strong_skills,
            "is_ml_recommended": career == predicted_career
        })

    career_matches.sort(
        key=lambda item: (
            not item["is_ml_recommended"],
            -item["match"]
        )
    )

    best_match = max(career_matches, key=lambda item: item["match"])
    predicted_match = next(
        item["match"] for item in career_matches
        if item["career"] == predicted_career
    )

    # -------------------------------------------------
    # PREMIUM DARK CAREER GUIDANCE UI
    # -------------------------------------------------

    st.markdown(
        """
        <style>
        .career-hero {
            padding: 28px 30px;
            border-radius: 22px;
            background: linear-gradient(115deg, #182451 0%, #263b83 52%, #087f9b 100%);
            border: 1px solid rgba(125, 211, 252, .30);
            box-shadow: 0 16px 38px rgba(2, 8, 23, .22);
            margin: 4px 0 22px 0;
        }
        .career-eyebrow {
            color: #a5f3fc; font-size: 12px; font-weight: 800;
            letter-spacing: 1.6px; text-transform: uppercase;
        }
        .career-hero h1 {
            color: #f8fafc; font-size: clamp(27px, 3vw, 38px);
            line-height: 1.18; margin: 9px 0 8px 0; font-weight: 800;
        }
        .career-hero p {
            color: #dbeafe; font-size: 14px; margin: 0;
        }
        .career-status {
            display: inline-block; margin-top: 17px; padding: 6px 11px;
            border-radius: 999px; background: rgba(15, 23, 42, .35);
            color: #bbf7d0; font-size: 12px; font-weight: 700;
            border: 1px solid rgba(134, 239, 172, .30);
        }
        .career-section-kicker {
            color: #a5b4fc; font-size: 11px; font-weight: 800;
            letter-spacing: 1.3px; text-transform: uppercase;
            margin: 5px 0 5px 0;
        }
        .career-section-title {
            color: #f8fafc; font-size: 23px; font-weight: 800;
            margin: 0 0 5px 0;
        }
        .career-muted { color: #cbd5e1; font-size: 13px; }
        .career-feature-card {
            height: 100%; padding: 17px 18px; border-radius: 16px;
            background: linear-gradient(145deg, rgba(30, 41, 75, .96), rgba(13, 35, 57, .96));
            border: 1px solid rgba(148, 163, 184, .23);
            box-shadow: 0 8px 22px rgba(2, 8, 23, .13);
        }
        .career-feature-label {
            color: #a5b4fc; font-size: 12px; font-weight: 700;
        }
        .career-feature-value {
            color: #f8fafc; font-size: 25px; font-weight: 850;
            margin-top: 5px; line-height: 1.2;
        }
        .career-feature-sub {
            color: #cbd5e1; font-size: 11px; margin-top: 5px;
        }
        .career-skill-card {
            min-height: 112px; padding: 15px; border-radius: 15px;
            background: linear-gradient(145deg, rgba(30, 41, 75, .95), rgba(15, 39, 61, .95));
            border: 1px solid rgba(148, 163, 184, .22);
        }
        .career-skill-name { color: #cbd5e1; font-size: 12px; font-weight: 700; }
        .career-skill-score { color: #f8fafc; font-size: 27px; font-weight: 850; margin: 5px 0; }
        .career-skill-status { color: #a5f3fc; font-size: 10px; font-weight: 700; }
        .career-recommendation {
            padding: 23px; border-radius: 20px;
            background: linear-gradient(115deg, rgba(49, 46, 129, .96), rgba(8, 105, 132, .96));
            border: 1px solid rgba(103, 232, 249, .38);
            box-shadow: 0 14px 30px rgba(2, 8, 23, .20);
        }
        .career-recommendation-label {
            color: #a5f3fc; font-size: 11px; font-weight: 800;
            letter-spacing: 1.3px; text-transform: uppercase;
        }
        .career-recommendation-name {
            color: #ffffff; font-size: clamp(22px, 2.5vw, 31px);
            font-weight: 850; line-height: 1.25; margin: 8px 0;
            overflow-wrap: anywhere;
        }
        .career-recommendation-copy { color: #e0f2fe; font-size: 13px; }
        .career-pill {
            display: inline-block; padding: 5px 9px; margin: 3px 4px 3px 0;
            border-radius: 999px; background: rgba(99, 102, 241, .18);
            border: 1px solid rgba(165, 180, 252, .28);
            color: #e0e7ff; font-size: 10px; font-weight: 700;
        }
        .career-note {
            padding: 12px 15px; border-radius: 12px;
            background: rgba(30, 64, 115, .42);
            border: 1px solid rgba(96, 165, 250, .22);
            color: #dbeafe; font-size: 12px;
        }
        div[data-testid="stExpander"] {
            border: 1px solid rgba(148, 163, 184, .24);
            border-radius: 13px;
            background: rgba(15, 30, 54, .48);
        }
        div[data-testid="stExpander"] summary {
            color: #f1f5f9 !important;
        }

        /* --------------------------------------------------
           READABILITY + DARK WIDGET OVERRIDES
           Keep the existing page layout and colour palette.
           -------------------------------------------------- */

        .career-hero p,
        .career-muted,
        .career-feature-sub,
        .career-skill-name,
        .career-skill-status,
        .career-recommendation-copy,
        .career-note {
            font-size: 15px !important;
            line-height: 1.55 !important;
        }

        .career-eyebrow,
        .career-section-kicker,
        .career-feature-label,
        .career-recommendation-label {
            font-size: 13px !important;
        }

        .career-section-title {
            font-size: 27px !important;
            line-height: 1.3 !important;
        }

        .career-feature-value {
            font-size: 30px !important;
        }

        .career-skill-score {
            font-size: 31px !important;
        }

        .career-pill {
            font-size: 12px !important;
            padding: 6px 10px !important;
        }

        /* Metric cards: remove Streamlit's default white surface. */
        div[data-testid="stMetric"],
        div[data-testid="metric-container"] {
            background: linear-gradient(145deg, #1e2d50, #102b43) !important;
            border: 1px solid rgba(125, 211, 252, .30) !important;
            border-radius: 15px !important;
            padding: 14px 16px !important;
        }

        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] label *,
        div[data-testid="metric-container"] label,
        div[data-testid="metric-container"] label *,
        div[data-testid="stMetric"] [data-testid="stMetricLabel"],
        div[data-testid="stMetric"] [data-testid="stMetricValue"],
        div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
            color: #e2e8f0 !important;
            font-size: 15px !important;
        }

        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            font-size: 30px !important;
            font-weight: 850 !important;
        }

        /* All page buttons: dark gradient instead of white backgrounds. */
        div[data-testid="stButton"] > button,
        div[data-testid="stDownloadButton"] > button {
            background: linear-gradient(110deg, #3730a3, #087f9b) !important;
            color: #ffffff !important;
            border: 1px solid rgba(125, 211, 252, .45) !important;
            border-radius: 11px !important;
            min-height: 44px !important;
            font-size: 15px !important;
            font-weight: 750 !important;
        }

        div[data-testid="stButton"] > button *,
        div[data-testid="stDownloadButton"] > button * {
            color: #ffffff !important;
            font-size: 15px !important;
        }

        div[data-testid="stButton"] > button:hover,
        div[data-testid="stDownloadButton"] > button:hover {
            background: linear-gradient(110deg, #4f46e5, #0891b2) !important;
            border-color: #67e8f9 !important;
            color: #ffffff !important;
        }

        /* Expander surfaces and labels, including career history. */
        div[data-testid="stExpander"],
        div[data-testid="stExpander"] details,
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] > details > div {
            background: #142642 !important;
            color: #f8fafc !important;
            border-color: rgba(125, 211, 252, .28) !important;
        }

        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] summary *,
        div[data-testid="stExpander"] p,
        div[data-testid="stExpander"] span,
        div[data-testid="stExpander"] label,
        div[data-testid="stExpander"] strong {
            color: #f1f5f9 !important;
            font-size: 15px !important;
            line-height: 1.55 !important;
        }

        /* Select boxes and other input controls. */
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"] > div {
            background: #172b49 !important;
            color: #f8fafc !important;
            border-color: rgba(125, 211, 252, .40) !important;
        }

        div[data-baseweb="select"] *,
        div[data-baseweb="input"] input,
        div[data-baseweb="textarea"] textarea {
            color: #f8fafc !important;
            font-size: 15px !important;
        }

        /* Main page text: larger and high contrast. */
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] label,
        [data-testid="stMain"] .stCaption,
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] {
            color: #e2e8f0;
            font-size: 15px;
            line-height: 1.55;
        }

        [data-testid="stMain"] h1 {
            font-size: 34px !important;
            color: #f8fafc !important;
        }

        [data-testid="stMain"] h2 {
            font-size: 28px !important;
            color: #f8fafc !important;
        }

        [data-testid="stMain"] h3 {
            font-size: 22px !important;
            color: #f8fafc !important;
        }

        /* Keep alert text readable against Streamlit alert backgrounds. */
        div[data-testid="stAlert"] p,
        div[data-testid="stAlert"] span {
            font-size: 15px !important;
            line-height: 1.5 !important;
        }


        /* --------------------------------------------------
           CAREER CARD OUTLINES + VISIBLE PROGRESS BARS
           -------------------------------------------------- */

        /* Career option cards: each option gets its own visible frame. */
        div[class*="st-key-career_option_card_"] {
            background: linear-gradient(145deg, #132b49 0%, #10243d 100%) !important;
            border: 2px solid #38bdf8 !important;
            border-radius: 18px !important;
            padding: 16px !important;
            box-shadow:
                0 0 0 1px rgba(129, 140, 248, .28),
                0 12px 28px rgba(2, 8, 23, .28) !important;
            transition: border-color .18s ease, box-shadow .18s ease !important;
        }

        div[class*="st-key-career_option_card_"]:hover {
            border-color: #67e8f9 !important;
            box-shadow:
                0 0 0 2px rgba(103, 232, 249, .20),
                0 14px 32px rgba(2, 8, 23, .34) !important;
        }

        /* Progress indicators are rendered as single custom HTML tracks. */

        /* The history insight and chart notes need stronger contrast. */
        div[data-testid="stMain"] small,
        div[data-testid="stMain"] [data-testid="stCaptionContainer"] {
            color: #cbd5e1 !important;
            font-size: 13px !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    completed_at = latest_assessment.get("completed_at")
    if isinstance(completed_at, datetime):
        completed_text = completed_at.strftime("%d %b %Y · %I:%M %p")
    else:
        completed_text = "Latest saved assessment"

    st.markdown(
        f"""
        <div class="career-hero">
            <div class="career-eyebrow">SkillPath AI · Career Discovery</div>
            <h1>Discover Your Career Path</h1>
            <p>Explore career opportunities using your assessed skills,
            compare career requirements, and plan your next step.</p>
            <span class="career-status">✓ Assessment available · {html.escape(completed_text)}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Summary metrics
    summary_cols = st.columns(3, gap="medium")
    summary_items = [
        ("Career paths", str(len(career_matches)), "Available career profiles"),
        ("Highest skill match", f"{best_match['match']}%", best_match["career"]),
        ("Overall assessment", f"{overall_score:.1f}%", "Across five skill domains")
    ]
    for col, (label, value, subtext) in zip(summary_cols, summary_items):
        with col:
            st.markdown(
                f"""
                <div class="career-feature-card">
                    <div class="career-feature-label">{html.escape(label)}</div>
                    <div class="career-feature-value">{html.escape(value)}</div>
                    <div class="career-feature-sub">{html.escape(subtext)}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("<br>", unsafe_allow_html=True)

    # ML recommendation hero
    st.markdown(
        f"""
        <div class="career-recommendation">
            <div class="career-recommendation-label">✦ ML model prediction</div>
            <div class="career-recommendation-name">🎓 {html.escape(predicted_career)}</div>
            <div class="career-recommendation-copy">
                Your trained model selected this career from your five assessed skill scores.
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:9px;margin-top:15px;">
                <div style="background:rgba(15,23,42,.30);padding:10px 13px;border-radius:12px;">
                    <div style="color:#bae6fd;font-size:10px;font-weight:700;">SEPARATE SKILL MATCH</div>
                    <div style="color:white;font-size:23px;font-weight:850;">{predicted_match}%</div>
                </div>
                <div style="background:rgba(15,23,42,.30);padding:10px 13px;border-radius:12px;">
                    <div style="color:#bae6fd;font-size:10px;font-weight:700;">BEST RULE-BASED MATCH</div>
                    <div style="color:white;font-size:23px;font-weight:850;">{best_match['match']}%</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.caption(
        "Prototype ML prediction trained on synthetic data; it is not validated "
        "for real-world career guidance. Match percentages are calculated separately "
        "from application-defined skill targets and are not ML confidence scores."
    )

    st.divider()

    # Skill score cards
    st.markdown('<div class="career-section-kicker">Your assessment</div>', unsafe_allow_html=True)
    st.markdown('<div class="career-section-title">Your Skill Performance</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="career-muted">A quick view of your current performance across the five assessed domains.</div>',
        unsafe_allow_html=True
    )

    skill_cols = st.columns(5, gap="small")
    for col, skill in zip(skill_cols, feature_names):
        score = input_scores[skill]
        if score >= 75:
            status = "Strong"
        elif score >= 45:
            status = "Developing"
        else:
            status = "Needs focus"

        with col:
            st.markdown(
                f"""
                <div class="career-skill-card">
                    <div class="career-skill-name">{html.escape(skill)}</div>
                    <div class="career-skill-score">{score:.0f}<span style="font-size:13px;color:#a5b4fc;">%</span></div>
                    <div class="career-skill-status">{status}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            render_single_progress(score / 100)

    # Radar-style SVG chart generated from the five actual assessment scores.
    center_x, center_y, radius = 180, 160, 112
    angles = [-math.pi / 2 + (2 * math.pi * i / len(feature_names))
              for i in range(len(feature_names))]
    outer_points = []
    value_points = []
    for angle, skill in zip(angles, feature_names):
        outer_points.append(
            f"{center_x + radius * math.cos(angle):.1f},{center_y + radius * math.sin(angle):.1f}"
        )
        value_radius = radius * input_scores[skill] / 100
        value_points.append(
            f"{center_x + value_radius * math.cos(angle):.1f},{center_y + value_radius * math.sin(angle):.1f}"
        )

    grid_polygons = []
    for level in (25, 50, 75, 100):
        pts = []
        for angle in angles:
            r = radius * level / 100
            pts.append(
                f"{center_x + r * math.cos(angle):.1f},{center_y + r * math.sin(angle):.1f}"
            )
        grid_polygons.append(
            f'<polygon points="{" ".join(pts)}" fill="none" stroke="#64748b" stroke-opacity=".45" stroke-width="1"/>'
        )

    labels = []
    for angle, skill in zip(angles, feature_names):
        x = center_x + (radius + 27) * math.cos(angle)
        y = center_y + (radius + 27) * math.sin(angle)
        anchor = "middle"
        if x < center_x - 10:
            anchor = "end"
        elif x > center_x + 10:
            anchor = "start"
        labels.append(
            f'<text x="{x:.1f}" y="{y:.1f}" fill="#dbeafe" font-size="10" text-anchor="{anchor}" dominant-baseline="middle">{html.escape(skill)}</text>'
        )

    radar_svg = f"""
    <svg viewBox="0 0 360 320" role="img" aria-label="Radar chart of five assessed skills" style="width:100%;max-width:480px;height:auto;">
      {"".join(grid_polygons)}
      {"".join(f'<line x1="{center_x}" y1="{center_y}" x2="{center_x + radius * math.cos(a):.1f}" y2="{center_y + radius * math.sin(a):.1f}" stroke="#64748b" stroke-opacity=".45"/>' for a in angles)}
      <polygon points="{" ".join(value_points)}" fill="#22d3ee" fill-opacity=".22" stroke="#67e8f9" stroke-width="3"/>
      {"".join(f'<circle cx="{center_x + radius * input_scores[s] / 100 * math.cos(a):.1f}" cy="{center_y + radius * input_scores[s] / 100 * math.sin(a):.1f}" r="4" fill="#a5b4fc" stroke="#fff" stroke-width="1"/>' for a,s in zip(angles, feature_names))}
      {"".join(labels)}
    </svg>
    """

    radar_col, breakdown_col = st.columns([1, 1.15], gap="large")
    with radar_col:
        with st.container(border=True):
            st.markdown("**Skill balance radar**")
            st.markdown(radar_svg, unsafe_allow_html=True)
    with breakdown_col:
        with st.container(border=True):
            st.markdown("**Score breakdown**")
            for skill in feature_names:
                st.markdown(
                    f"**{skill}** · {input_scores[skill]:.1f}%"
                )
                render_single_progress(input_scores[skill] / 100)

    st.divider()

    # Career options cards
    st.markdown('<div class="career-section-kicker">Find your direction</div>', unsafe_allow_html=True)
    st.markdown('<div class="career-section-title">Explore Career Options</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="career-muted">The ML-predicted career is highlighted. Other percentages are separate rule-based skill matches.</div>',
        unsafe_allow_html=True
    )

    for row_start in range(0, len(career_matches), 2):
        card_cols = st.columns(2, gap="medium")
        for col, career_data in zip(card_cols, career_matches[row_start:row_start + 2]):
            career = career_data["career"]
            match = career_data["match"]
            gaps = career_data["gaps"]
            strengths = career_data["strong_skills"]
            is_recommended = career_data["is_ml_recommended"]

            with col:
                with st.container(border=True, key=f"career_option_card_{row_start}_{career}"):
                    if is_recommended:
                        st.markdown("⭐ **ML-PREDICTED CAREER**")
                    else:
                        st.markdown("**CAREER OPTION**")
                    st.markdown(f"### {career}")
                    st.metric("Rule-based skill match", f"{match}%")
                    render_single_progress(max(0, min(100, match)) / 100)

                    if strengths:
                        st.markdown("**Skills meeting profile targets**")
                        chips = "".join(
                            f'<span class="career-pill">✓ {html.escape(skill)}</span>'
                            for skill in strengths[:3]
                        )
                        st.markdown(chips, unsafe_allow_html=True)
                    else:
                        st.caption("No assessed skill currently meets this profile's target.")

                    if gaps:
                        top_gaps = ", ".join(
                            f"{gap['skill']} (+{gap['gap']:.0f})"
                            for gap in gaps[:2]
                        )
                        st.markdown(f"**Priority gaps:** {top_gaps}")
                    else:
                        st.success("All listed profile targets are met.")

                    with st.expander("View career skill details"):
                        st.markdown("**Your strengths**")
                        if strengths:
                            st.write(", ".join(strengths))
                        else:
                            st.write("No listed target met yet.")

                        st.markdown("**Skills to improve**")
                        if gaps:
                            for gap in gaps:
                                st.write(
                                    f"**{gap['skill']}** — current "
                                    f"{gap['student_score']:.1f}% · "
                                    f"target {gap['required_score']}% · "
                                    f"gap {gap['gap']:.1f} points"
                                )
                                render_single_progress(gap["student_score"] / 100)
                        else:
                            st.write("Your scores meet all listed targets.")

                    if st.button(
                        "Use this career in Learning Plan",
                        key=f"career_choose_{row_start}_{career}",
                        use_container_width=True
                    ):
                        st.session_state["recommended_career"] = career
                        st.session_state["learning_career_selector"] = career
                        st.session_state["page"] = "learning"
                        st.rerun()

    st.divider()

    # Interactive two-career comparison
    st.markdown('<div class="career-section-kicker">Make an informed choice</div>', unsafe_allow_html=True)
    st.markdown('<div class="career-section-title">Compare Career Requirements</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="career-muted">Compare your current scores with the application-defined targets for two careers.</div>',
        unsafe_allow_html=True
    )

    career_names = list(CAREER_PROFILES.keys())
    default_left = predicted_career
    default_right = next(
        name for name in career_names if name != default_left
    )
    compare_left_col, compare_right_col = st.columns(2, gap="medium")
    with compare_left_col:
        compare_left = st.selectbox(
            "First career",
            career_names,
            index=career_names.index(default_left),
            key="career_compare_left"
        )
    with compare_right_col:
        compare_right = st.selectbox(
            "Second career",
            career_names,
            index=career_names.index(default_right),
            key="career_compare_right"
        )

    if compare_left == compare_right:
        st.info("Choose two different careers to compare their skill targets.")
    else:
        left_targets = CAREER_PROFILES[compare_left]["skills"]
        right_targets = CAREER_PROFILES[compare_right]["skills"]

        for skill in feature_names:
            current = input_scores[skill]
            left_target = left_targets.get(skill, 0)
            right_target = right_targets.get(skill, 0)
            st.markdown(f"**{skill}** · Your score: {current:.1f}%")
            c1, c2 = st.columns(2, gap="medium")
            with c1:
                st.caption(f"{compare_left} target · {left_target}%")
                render_single_progress(left_target / 100)
            with c2:
                st.caption(f"{compare_right} target · {right_target}%")
                render_single_progress(right_target / 100)

    st.divider()

    # Focused skill gap analysis for the ML-predicted career
    st.markdown('<div class="career-section-kicker">Your next improvement areas</div>', unsafe_allow_html=True)
    st.markdown('<div class="career-section-title">Skill Gap Analysis</div>', unsafe_allow_html=True)
    predicted_gaps = find_career_gaps(
        input_scores,
        CAREER_PROFILES[predicted_career]["skills"]
    )

    if predicted_gaps:
        gap_cols = st.columns(2, gap="medium")
        for index, gap in enumerate(predicted_gaps[:4]):
            with gap_cols[index % 2]:
                with st.container(border=True):
                    st.markdown(f"**{gap['skill']}**")
                    st.markdown(
                        f"<span style='color:#a5f3fc;font-size:23px;font-weight:800;'>+{gap['gap']:.1f} points</span>",
                        unsafe_allow_html=True
                    )
                    st.caption(
                        f"Current {gap['student_score']:.1f}% · "
                        f"Profile target {gap['required_score']}%"
                    )
                    render_single_progress(gap["student_score"] / 100)
    else:
        st.success(
            "Your current scores meet or exceed all targets in the "
            "ML-predicted career profile."
        )

    st.markdown(
        '<div class="career-note">Skill targets are application-defined prototype reference values. '
        'They are useful for comparing assessed scores within this application, but are not validated '
        'industry proficiency standards.</div>',
        unsafe_allow_html=True
    )

    st.divider()

    # -------------------------------------------------
    # SAVE CAREER RESULTS TO MONGODB
    # -------------------------------------------------

    if st.button(
        "💾 Save Career Analysis",
        use_container_width=True,
        key="career_guidance_save_analysis"
    ):

        current_time = datetime.now()

        career_matches_snapshot = [
            {
                "career": item["career"],
                "match_percentage": item["match"],
                "is_ml_recommended": item["is_ml_recommended"],
                "strong_skills": item["strong_skills"],
                "skill_gaps": item["gaps"]
            }
            for item in career_matches
        ]

        # This is the information used to decide whether a NEW
        # history snapshot is necessary.
        history_entry = {
            "predicted_career": predicted_career,
            "student_scores": input_scores,
            "overall_score": overall_score,
            "career_matches": career_matches_snapshot,
            "saved_at": current_time
        }

        career_result_data = {
            "student_email": student["email"],
            "student_name": student.get("name", ""),
            "predicted_career": predicted_career,
            "student_scores": input_scores,
            "overall_score": overall_score,
            "career_matches": career_matches_snapshot,
            "updated_at": current_time
        }

        try:
            # Read the latest saved record and its most recent history item.
            existing_result = career_results_collection.find_one(
                {"student_email": student["email"]},
                {
                    "_id": 0,
                    "career_history": 1,
                    "predicted_career": 1,
                    "student_scores": 1,
                    "overall_score": 1
                }
            )

            existing_history = (
                existing_result.get("career_history", [])
                if existing_result
                else []
            )

            if existing_history:
                previous_snapshot = existing_history[-1]
            elif existing_result:
                # Backward compatibility: older records may have current
                # career data but no career_history array.
                previous_snapshot = existing_result
            else:
                previous_snapshot = None

            def normalize_scores(scores):
                """Normalize score values to make comparisons consistent."""
                normalized = {}

                for skill in feature_names:
                    try:
                        normalized[skill] = round(
                            float((scores or {}).get(skill, 0)), 4
                        )
                    except (TypeError, ValueError):
                        normalized[skill] = 0.0

                return normalized

            has_changed = previous_snapshot is None

            if previous_snapshot is not None:
                previous_career = previous_snapshot.get(
                    "predicted_career"
                )

                previous_scores = normalize_scores(
                    previous_snapshot.get("student_scores", {})
                )
                current_scores = normalize_scores(input_scores)

                try:
                    previous_overall = round(
                        float(previous_snapshot.get("overall_score", 0) or 0),
                        4
                    )
                except (TypeError, ValueError):
                    previous_overall = 0.0

                try:
                    current_overall = round(float(overall_score or 0), 4)
                except (TypeError, ValueError):
                    current_overall = 0.0

                has_changed = (
                    previous_career != predicted_career
                    or previous_scores != current_scores
                    or previous_overall != current_overall
                )

            # Always refresh the current result shown in the application.
            # Add to career_history only for a new or changed analysis.
            update_operation = {
                "$set": career_result_data,
                "$setOnInsert": {
                    "created_at": current_time
                }
            }

            if has_changed:
                update_operation["$push"] = {
                    "career_history": history_entry
                }

            save_result = career_results_collection.update_one(
                {"student_email": student["email"]},
                update_operation,
                upsert=True
            )

            if save_result.upserted_id:
                st.success(
                    "✅ Career analysis saved. Your first career-history "
                    "snapshot has been created."
                )
            elif has_changed:
                st.success(
                    "✅ Career analysis updated. A new history snapshot "
                    "was added because your scores or recommended career changed."
                )
            else:
                st.info(
                    "ℹ️ Your latest career analysis is already up to date. "
                    "No duplicate history snapshot was created."
                )

        except Exception as error:
            st.error(
                f"Unable to save career analysis: {error}"
            )

    # -------------------------------------------------
    # CAREER RECOMMENDATION HISTORY
    # -------------------------------------------------

    st.subheader("🕘 Career Recommendation History")
    st.caption(
        "This section shows career analyses that you explicitly saved. "
        "Each saved snapshot records the predicted career and assessment "
        "scores at that time."
    )

    try:
        saved_career_result = career_results_collection.find_one(
            {"student_email": student["email"]},
            {
                "_id": 0,
                "career_history": 1
            }
        )

        career_history = (
            saved_career_result.get("career_history", [])
            if saved_career_result
            else []
        )

        if career_history:
            # -------------------------------------------------
            # COMPARE THE TWO MOST RECENT SAVED SNAPSHOTS
            # -------------------------------------------------

            st.markdown("### 📈 Compare Previous and Latest Career Analysis")

            if len(career_history) >= 2:
                previous_snapshot = career_history[-2]
                latest_snapshot = career_history[-1]

                previous_scores = previous_snapshot.get("student_scores", {})
                latest_scores = latest_snapshot.get("student_scores", {})

                comparison_skills = [
                    "Python",
                    "SQL",
                    "DSA",
                    "Machine Learning",
                    "Problem Solving"
                ]

                comparison_rows = []

                for skill in comparison_skills:
                    try:
                        previous_score = float(previous_scores.get(skill, 0))
                    except (TypeError, ValueError):
                        previous_score = 0.0

                    try:
                        latest_score = float(latest_scores.get(skill, 0))
                    except (TypeError, ValueError):
                        latest_score = 0.0

                    comparison_rows.append({
                        "Skill": skill,
                        "Previous score": previous_score,
                        "Latest score": latest_score,
                        "Change": latest_score - previous_score
                    })

                previous_overall = float(
                    previous_snapshot.get("overall_score", 0) or 0
                )
                latest_overall = float(
                    latest_snapshot.get("overall_score", 0) or 0
                )
                overall_change = latest_overall - previous_overall

                metric_cols = st.columns(3)

                with metric_cols[0]:
                    st.metric(
                        "Previous overall score",
                        f"{previous_overall:.1f}%"
                    )

                with metric_cols[1]:
                    st.metric(
                        "Latest overall score",
                        f"{latest_overall:.1f}%",
                        delta=f"{overall_change:+.1f} points"
                    )

                with metric_cols[2]:
                    st.metric(
                        "Skills improved",
                        sum(row["Change"] > 0 for row in comparison_rows)
                    )

                previous_career = previous_snapshot.get(
                    "predicted_career", "Not recorded"
                )
                latest_career = latest_snapshot.get(
                    "predicted_career", "Not recorded"
                )

                if previous_career == latest_career:
                    st.info(
                        f"Your ML-recommended career remains **{latest_career}**."
                    )
                else:
                    st.success(
                        f"Your ML-recommended career changed from "
                        f"**{previous_career}** to **{latest_career}**."
                    )

                comparison_df = pd.DataFrame(comparison_rows).set_index("Skill")

                st.markdown("**Skill score comparison**")
                st.dataframe(
                    comparison_df.style.format({
                        "Previous score": "{:.1f}%",
                        "Latest score": "{:.1f}%",
                        "Change": "{:+.1f}"
                    }),
                    use_container_width=True
                )
                st.markdown("**Previous vs latest skill scores**")

                # Match the dark navy / cyan / purple chart style used on
                # the Progress page. Only the chart presentation is changed.
                chart_width, chart_height = 900, 350
                chart_left, chart_right = 58, 22
                chart_top, chart_bottom = 28, 82
                plot_width = chart_width - chart_left - chart_right
                plot_height = chart_height - chart_top - chart_bottom
                skills_for_chart = comparison_df.index.tolist()
                group_width = plot_width / max(1, len(skills_for_chart))
                grid_lines = []
                bars = []
                labels = []

                for tick in range(0, 101, 20):
                    y = chart_top + plot_height * (1 - tick / 100)
                    grid_lines.append(
                        f'<line x1="{chart_left}" y1="{y:.1f}" '
                        f'x2="{chart_width-chart_right}" y2="{y:.1f}" '
                        f'stroke="#34466f" stroke-width="1"/>'
                        f'<text x="{chart_left-10}" y="{y+4:.1f}" '
                        f'text-anchor="end" fill="#aab8d8" '
                        f'font-size="12">{tick}</text>'
                    )

                for index, skill_name in enumerate(skills_for_chart):
                    center = chart_left + group_width * (index + 0.5)
                    bar_width = min(34, group_width * 0.25)
                    previous_value = max(
                        0, min(100, float(comparison_df.loc[skill_name, "Previous score"]))
                    )
                    latest_value = max(
                        0, min(100, float(comparison_df.loc[skill_name, "Latest score"]))
                    )

                    previous_height = plot_height * previous_value / 100
                    latest_height = plot_height * latest_value / 100
                    bars.append(
                        f'<rect x="{center-bar_width-3:.1f}" '
                        f'y="{chart_top+plot_height-previous_height:.1f}" '
                        f'width="{bar_width:.1f}" height="{previous_height:.1f}" '
                        f'rx="5" fill="#a855f7">'
                        f'<title>Previous: {previous_value:.1f}%</title></rect>'
                        f'<rect x="{center+3:.1f}" '
                        f'y="{chart_top+plot_height-latest_height:.1f}" '
                        f'width="{bar_width:.1f}" height="{latest_height:.1f}" '
                        f'rx="5" fill="#16c5e9">'
                        f'<title>Latest: {latest_value:.1f}%</title></rect>'
                    )

                    safe_label = html.escape(str(skill_name))
                    if skill_name == "Machine Learning":
                        labels.append(
                            f'<text x="{center:.1f}" y="{chart_height-37}" '
                            f'text-anchor="middle" fill="#dbe6ff" font-size="12">'
                            f'Machine</text>'
                            f'<text x="{center:.1f}" y="{chart_height-21}" '
                            f'text-anchor="middle" fill="#dbe6ff" font-size="12">'
                            f'Learning</text>'
                        )
                    elif skill_name == "Problem Solving":
                        labels.append(
                            f'<text x="{center:.1f}" y="{chart_height-37}" '
                            f'text-anchor="middle" fill="#dbe6ff" font-size="12">'
                            f'Problem</text>'
                            f'<text x="{center:.1f}" y="{chart_height-21}" '
                            f'text-anchor="middle" fill="#dbe6ff" font-size="12">'
                            f'Solving</text>'
                        )
                    else:
                        labels.append(
                            f'<text x="{center:.1f}" y="{chart_height-21}" '
                            f'text-anchor="middle" fill="#dbe6ff" font-size="12">'
                            f'{safe_label}</text>'
                        )

                legend = (
                    '<rect x="610" y="8" width="12" height="12" rx="2" fill="#a855f7"/>'
                    '<text x="628" y="19" fill="#dbe6ff" font-size="12">Previous score</text>'
                    '<rect x="760" y="8" width="12" height="12" rx="2" fill="#16c5e9"/>'
                    '<text x="778" y="19" fill="#dbe6ff" font-size="12">Latest score</text>'
                )

                comparison_svg = f"""
                <div style="width:100%; padding:12px 10px 4px; border-radius:14px;
                            background:linear-gradient(135deg,#111d3d 0%,#142b49 100%);
                            box-sizing:border-box;">
                  <svg viewBox="0 0 {chart_width} {chart_height}"
                       style="width:100%;height:auto;display:block"
                       role="img"
                       aria-label="Previous and latest assessment scores by skill">
                    {legend}
                    {''.join(grid_lines)}
                    {''.join(bars)}
                    {''.join(labels)}
                    <text x="{chart_width/2}" y="{chart_height-2}"
                          text-anchor="middle" fill="#aab8d8" font-size="12">
                      Skill
                    </text>
                  </svg>
                </div>
                """
                st.markdown(comparison_svg, unsafe_allow_html=True)

                # -------------------------------------------------
                # CAREER PROGRESS INSIGHTS
                # -------------------------------------------------

                st.markdown("### 💡 Career Progress Insights")

                improved_skills = [
                    row for row in comparison_rows
                    if row["Change"] > 0
                ]

                if improved_skills:
                    best_improvement = max(
                        improved_skills,
                        key=lambda row: row["Change"]
                    )
                    st.write(
                        f"- **Most improved skill:** "
                        f"{best_improvement['Skill']} "
                        f"(increased by {best_improvement['Change']:.1f} points)."
                    )
                else:
                    st.write(
                        "- **Most improved skill:** No skill score has increased "
                        "since the previous saved assessment."
                    )

                # Compare current scores with the application's reference
                # targets for the latest ML-recommended career.
                latest_career_targets = CAREER_PROFILES.get(
                    latest_career, {}
                ).get("skills", {})

                career_gaps = []
                for skill in comparison_skills:
                    if skill in latest_career_targets:
                        current_skill_score = next(
                            row["Latest score"]
                            for row in comparison_rows
                            if row["Skill"] == skill
                        )
                        target_score = float(latest_career_targets[skill])
                        career_gaps.append({
                            "Skill": skill,
                            "Current score": current_skill_score,
                            "Profile target": target_score,
                            "Gap": max(0.0, target_score - current_skill_score)
                        })

                if career_gaps:
                    largest_gap = max(
                        career_gaps,
                        key=lambda row: row["Gap"]
                    )
                    if largest_gap["Gap"] > 0:
                        st.write(
                            f"- **Skill to focus on:** {largest_gap['Skill']} "
                            f"(current score: {largest_gap['Current score']:.1f}%; "
                            f"application profile target: "
                            f"{largest_gap['Profile target']:.1f}%)."
                        )
                    else:
                        st.write(
                            "- **Skill to focus on:** Your latest scores meet "
                            "or exceed all targets in the selected career profile."
                        )
                else:
                    st.write(
                        "- **Skill to focus on:** Career profile targets are "
                        "not available for this recommendation."
                    )

                if overall_change > 0:
                    st.write(
                        f"- **Overall progress:** Increased by "
                        f"{overall_change:.1f} points."
                    )
                elif overall_change < 0:
                    st.write(
                        f"- **Overall progress:** Decreased by "
                        f"{abs(overall_change):.1f} points."
                    )
                else:
                    st.write("- **Overall progress:** Unchanged.")

                if previous_career == latest_career:
                    st.write(
                        f"- **Career recommendation:** Remains {latest_career}."
                    )
                else:
                    st.write(
                        f"- **Career recommendation:** Changed from "
                        f"{previous_career} to {latest_career}."
                    )

                st.caption(
                    "Insights compare the two most recent saved snapshots. "
                    "Skill-focus targets come from the application's "
                    "CAREER_PROFILES and are application-defined reference "
                    "values, not validated industry requirements."
                )

                if overall_change > 0:
                    st.success(
                        f"Your overall assessment score increased by "
                        f"{overall_change:.1f} points."
                    )
                elif overall_change < 0:
                    st.warning(
                        f"Your overall assessment score decreased by "
                        f"{abs(overall_change):.1f} points. Review the skill "
                        "comparison to identify where it changed."
                    )
                else:
                    st.info("Your overall assessment score has not changed.")

            else:
                st.info(
                    "Save another career analysis after completing a later "
                    "assessment to compare your previous and latest results."
                )

            st.divider()

            # Newest saved snapshot first.
            for history_index, history_item in enumerate(
                reversed(career_history),
                start=1
            ):
                saved_at = history_item.get("saved_at")
                saved_at_text = (
                    saved_at.strftime("%d %b %Y, %I:%M %p")
                    if isinstance(saved_at, datetime)
                    else "Date unavailable"
                )

                history_title = (
                    f"{saved_at_text} — "
                    f"{history_item.get('predicted_career', 'Career not recorded')}"
                )

                with st.expander(history_title):
                    st.write(
                        "**Overall assessment score:** "
                        f"{float(history_item.get('overall_score', 0)):.1f}%"
                    )

                    st.markdown("**Assessment scores at the time of saving**")

                    saved_scores = history_item.get(
                        "student_scores",
                        {}
                    )

                    for saved_skill, saved_score in saved_scores.items():
                        st.write(
                            f"- {saved_skill}: {float(saved_score):.1f}%"
                        )

                    st.markdown("**Career match results at the time of saving**")

                    for match_item in history_item.get(
                        "career_matches",
                        []
                    ):
                        recommendation_label = (
                            " — ML recommended"
                            if match_item.get("is_ml_recommended")
                            else ""
                        )

                        st.write(
                            f"- {match_item.get('career', 'Unknown career')}: "
                            f"{match_item.get('match_percentage', 0)}%"
                            f"{recommendation_label}"
                        )
        else:
            st.info(
                "No saved career history yet. Click 'Save Career Analysis' "
                "to store your first snapshot."
            )

    except Exception as error:
        st.error(
            f"Unable to load career recommendation history: {error}"
        )

    st.divider()

    # -------------------------------------------------
    # NEXT STEP: LEARNING PLAN
    # -------------------------------------------------

    st.subheader("📚 Next Step")

    st.write(
        "Continue to your learning plan to work on the "
        "skills required for your chosen career."
    )

    if st.button(
        "📚 View Learning Plan",
        use_container_width=True,
        key="career_guidance_view_learning_plan"
    ):
        st.session_state["recommended_career"] = predicted_career

        # Reset the selector to the latest ML recommendation.
        st.session_state["learning_career_selector"] = predicted_career

        st.session_state["page"] = "learning"
        st.rerun()

    st.divider()

    # -------------------------------------------------
    # BACK TO DASHBOARD
    # -------------------------------------------------

    if st.button(
        "⬅️ Back to Dashboard",
        use_container_width=True,
        key="career_guidance_back_dashboard"
    ):

        st.session_state["page"] = "dashboard"

        st.rerun()
