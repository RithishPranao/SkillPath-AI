import streamlit as st

# Compatibility for streamlit-cookies-manager, which still uses the
# removed st.cache decorator in some releases. st.cache_resource is
# the appropriate replacement for its shared cookie-manager resources.
if not hasattr(st, "cache"):
    st.cache = st.cache_resource

import hashlib
import html as html_lib
import importlib
import re
import os
import secrets
from datetime import datetime, timedelta

from streamlit_cookies_manager import EncryptedCookieManager

from database import (
    students_collection,
    parents_collection,
    assessments_collection,
    career_results_collection,
    learning_resources_collection,
    progress_collection,
    auth_sessions_collection,
)

from assessment import (
    skill_assessment_page,
    assessment_instructions_page,
)
from chatbot import render_chatbot


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="SkillPath AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

_cookie_password = os.getenv("COOKIE_PASSWORD")
if not _cookie_password or len(_cookie_password) < 32:
    st.error(
        "COOKIE_PASSWORD is missing or too short. Add a random secret "
        "of at least 32 characters to your .env file."
    )
    st.stop()

cookies = EncryptedCookieManager(
    prefix="skillpath/",
    password=_cookie_password
)
if not cookies.ready():
    st.stop()



# =========================================================
# HTML HELPER
# =========================================================

def html(content):
    st.html(content)


# =========================================================
# GLOBAL CSS
# =========================================================

st.html(
    """
    <style>

    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html, body, [class*="css"] {
        font-family: "Inter", sans-serif;
    }


/* SKILLPATH AI GLOBAL NAVY / PURPLE / CYAN BACKGROUND */

html,
body,
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background-color: #07152F !important;
    background-image:
        radial-gradient(ellipse at 0% 0%, rgba(79, 70, 229, 0.34) 0%, transparent 42%),
        radial-gradient(ellipse at 100% 8%, rgba(6, 182, 212, 0.27) 0%, transparent 38%),
        linear-gradient(125deg, #10133F 0%, #07152F 48%, #063247 100%) !important;
    background-attachment: fixed !important;
}


    [data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu,
    footer {
        visibility: hidden;
    }

    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* SIDEBAR */

    section[data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #0f172a,
                #111827
            );
    }

    section[data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }

    section[data-testid="stSidebar"]
    .stButton > button {
        background: transparent !important;
        border: 1px solid transparent !important;
        color: #e2e8f0 !important;
        text-align: left !important;
    }

    section[data-testid="stSidebar"]
    .stButton > button:hover {
        background: rgba(255,255,255,.08) !important;
    }

    /* BRAND */

    .brand {
        text-align: center;
        padding: 10px 0 18px;
    }

    .brand-icon {
        width: 58px;
        height: 58px;
        margin: 0 auto 10px;
        border-radius: 18px;
        display: flex;
        align-items: center;
        justify-content: center;
        background:
            linear-gradient(
                135deg,
                #6366f1,
                #06b6d4
            );
        font-size: 28px;
    }

    .brand-name {
        font-size: 21px;
        font-weight: 800;
        color: white;
    }

    .brand-subtitle {
        color: #94a3b8 !important;
        font-size: 11px;
        margin-top: 4px;
    }


/* LOGIN PAGE — PREMIUM DESIGN */

.hero {
    position: relative;
    padding: 48px 30px 42px 20px;
    border-radius: 28px;
    background:
        radial-gradient(
            circle at 90% 10%,
            rgba(6, 182, 212, 0.15),
            transparent 32%
        ),
        linear-gradient(
            145deg,
            rgba(255, 255, 255, 0.96),
            rgba(238, 242, 255, 0.92)
        );
    border: 1px solid rgba(99, 102, 241, 0.12);
    box-shadow: 0 22px 55px rgba(30, 41, 59, 0.07);
}

.badge {
    display: inline-block;
    padding: 9px 15px;
    border-radius: 999px;
    background: linear-gradient(135deg, #eef2ff, #ecfeff);
    color: #4f46e5;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.6px;
    margin-bottom: 24px;
    border: 1px solid rgba(99, 102, 241, 0.12);
}

.hero-title {
    font-size: clamp(38px, 4.2vw, 60px);
    line-height: 1.08;
    font-weight: 800;
    letter-spacing: -2px;
    color: #0f172a;
    margin-bottom: 22px;
}

.hero-title span {
    background: linear-gradient(100deg, #4f46e5, #0891b2);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.hero-description {
    max-width: 560px;
    color: #64748b;
    font-size: 15px;
    line-height: 1.85;
    margin-bottom: 30px;
}

.feature-row {
    display: flex;
    flex-wrap: wrap;
    gap: 11px;
}

.feature-chip {
    display: inline-block;
    padding: 12px 15px;
    border: 1px solid #e2e8f0;
    border-radius: 13px;
    background: rgba(255, 255, 255, 0.9);
    color: #334155;
    font-size: 12px;
    font-weight: 700;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.035);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.feature-chip:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(79, 70, 229, 0.09);
    border-color: #c7d2fe;
}

.login-heading {
    color: #0f172a;
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -0.8px;
}

.login-description {
    color: #64748b;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 24px;
}


    /* HERO */

    .dashboard-hero,
    .parent-hero {
        padding: 32px;
        border-radius: 26px;
        color: white;
        background:
            linear-gradient(
                135deg,
                #312e81,
                #4f46e5 55%,
                #0891b2
            );
        box-shadow:
            0 20px 45px
            rgba(79,70,229,.18);
        margin-bottom: 25px;
    }

    .dashboard-title,
    .parent-title {
        font-size: 31px;
        font-weight: 800;
    }

    .dashboard-subtitle,
    .parent-subtitle {
        color: rgba(255,255,255,.82);
        font-size: 14px;
        margin-top: 6px;
    }

    .section-title,
    .parent-section {
        color: #0f172a;
        font-size: 22px;
        font-weight: 800;
        margin: 28px 0 15px;
    }

    .card-title {
        color: #0f172a;
        font-size: 18px;
        font-weight: 800;
    }

    .card-description {
        color: #64748b;
        font-size: 13px;
        line-height: 1.6;
    }

    .score {
        color: #4f46e5;
        font-size: 46px;
        font-weight: 800;
        margin-top: 10px;
    }

    .score-marks {
        color: #64748b;
        font-size: 14px;
        font-weight: 600;
    }

    .profile-name {
        color: #0f172a;
        font-size: 21px;
        font-weight: 800;
    }

    .profile-detail {
        color: #64748b;
        font-size: 12px;
        margin-top: 5px;
    }

    .icon {
        width: 48px;
        height: 48px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #eef2ff;
        font-size: 23px;
        margin-bottom: 14px;
    }


/* CARDS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 22px !important;
    border: 1px solid rgba(148, 163, 184, 0.24) !important;
    background: rgba(255, 255, 255, 0.96);
    box-shadow:
        0 18px 45px rgba(15, 23, 42, 0.07),
        0 3px 10px rgba(79, 70, 229, 0.035);
}

/* LOGIN FORM SPACING */

.login-heading {
    color: #0f172a;
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.8px;
}

.login-description {
    color: #64748b;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 24px;
}

/* INPUT FIELDS */

.stTextInput input {
    min-height: 44px;
    border-radius: 12px !important;
    border: 1px solid #dbe3ef !important;
    background: #ffffff !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.stTextInput input:focus {
    border-color: #818cf8 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.12) !important;
}

/* PRIMARY ACTION BUTTON */

.stButton > button[kind="primary"] {
    min-height: 48px;
    border-radius: 13px !important;
    font-size: 14px !important;
    font-weight: 800 !important;
    box-shadow: 0 6px 16px rgba(79, 70, 229, 0.18);
}


    /* BUTTONS */

    .stButton > button {
        min-height: 44px;
        border-radius: 12px !important;
        font-weight: 700 !important;
        border: 1px solid #e2e8f0 !important;
        transition: all .2s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        border-color: #6366f1 !important;
        color: #4f46e5 !important;
    }


button[kind="primary"] {
    background: linear-gradient(
        135deg,
        #4f46e5,
        #06b6d4
    ) !important;
    color: #ffffff !important;
    border: none !important;
}

button[kind="primary"] p,
button[kind="primary"] span,
button[kind="primary"] div {
    color: #ffffff !important;
}

button[kind="primary"]:hover {
    background: linear-gradient(
        135deg,
        #4338ca,
        #0891b2
    ) !important;
    color: #ffffff !important;
}


    /* INPUTS */

    .stTextInput input,
    div[data-baseweb="select"] > div {
        border-radius: 12px !important;
        border: 1px solid #cbd5e1 !important;
        background: white !important;
    }

    /* METRICS */

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #4f46e5 !important;
        font-weight: 800;
    }

/* STUDENT DASHBOARD SUMMARY CARDS */

[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        #ffffff,
        #f5f6ff
    ) !important;
    border: 1px solid #e0e7ff !important;
    border-radius: 18px !important;
    padding: 18px !important;
    box-shadow: 0 8px 24px rgba(79, 70, 229, 0.07);
    transition: transform 0.2s ease,
                box-shadow 0.2s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(79, 70, 229, 0.12);
}

[data-testid="stMetricLabel"] p {
    color: #64748b !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #4f46e5 !important;
    font-weight: 800 !important;
}


    .status-success {
        padding: 12px 15px;
        border-radius: 12px;
        background: #ecfdf5;
        color: #047857;
        border: 1px solid #a7f3d0;
        font-size: 13px;
        font-weight: 700;
    }

    .status-empty {
        padding: 18px;
        border-radius: 14px;
        background: #f8fafc;
        color: #64748b;
        border: 1px solid #e2e8f0;
        font-size: 14px;
    }

    .history-card {
        padding: 17px;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        margin-bottom: 10px;
        background: white;
    }

    .data-card {
        padding: 20px;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        margin-bottom: 12px;
        background: white;
    }

    .data-title {
        color: #0f172a;
        font-size: 17px;
        font-weight: 800;
        margin-bottom: 7px;
    }

    .data-text {
        color: #64748b;
        font-size: 13px;
        line-height: 1.6;
    }

    .small-label {
        color: #64748b;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: .5px;
    }

    .small-value {
        color: #0f172a;
        font-size: 14px;
        font-weight: 700;
        margin-top: 3px;
    }

    .parent-progress-bar {
        width: 100%;
        height: 12px;
        border-radius: 999px;
        background: #e2e8f0;
        overflow: hidden;
        margin: 8px 0 12px;
    }

    .parent-progress-fill {
        height: 100%;
        border-radius: 999px;
        background:
            linear-gradient(
                90deg,
                #4f46e5,
                #06b6d4
            );
    }


/* LOGIN PAGE LAYOUT IMPROVEMENTS */

@media (min-width: 900px) {
    .block-container:has(.hero) {
        padding-top: 3.5rem;
        padding-bottom: 4rem;
    }

    .hero {
        min-height: 390px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
}

/* Give the login panel its own visual identity */

div[data-testid="stVerticalBlockBorderWrapper"]:has(.login-heading) {
    background:
        linear-gradient(145deg, #ffffff, #f8faff) !important;
    border: 1px solid #dfe5ff !important;
    border-radius: 24px !important;
    box-shadow:
        0 24px 60px rgba(49, 46, 129, 0.09),
        0 5px 16px rgba(79, 70, 229, 0.05) !important;
    padding: 16px 12px;
}


/* Make input fields consistent */
.stTextInput input {
    min-height: 46px;
    border-radius: 12px !important;
    border: 1px solid #dbe3ef !important;
}

/* Keep the primary action prominent */
.stButton > button[kind="primary"] {
    min-height: 48px;
    border-radius: 13px !important;
    font-weight: 800 !important;
}

/* Improve layout on mobile */
@media (max-width: 768px) {
    .hero {
        padding: 28px 20px;
        margin-bottom: 20px;
    }

    .hero-title {
        font-size: 40px;
        letter-spacing: -1.2px;
    }

    .hero-description {
        font-size: 14px;
    }
}


    </style>
    """
)

# =====================================================
# SKILLPATH AI — SHARED HYBRID DESIGN SYSTEM
# =====================================================

st.markdown(
    """
    <style>
    /* ---------- Main application canvas ---------- */

    .stApp {
        background: #07152F !important;
        color: #F8FAFC;
        font-family: "Inter", sans-serif;
    }

    [data-testid="stMain"] {
        background:
            radial-gradient(ellipse at 0% 0%, rgba(79, 70, 229, 0.22), transparent 42%),
            radial-gradient(ellipse at 100% 8%, rgba(6, 182, 212, 0.18), transparent 38%),
            linear-gradient(125deg, #10133F 0%, #07152F 48%, #063247 100%) !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1440px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    /* ---------- Dark navy sidebar ---------- */

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #263247;
    }

    [data-testid="stSidebar"] * {
        color: #E5EAF5;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF;
        letter-spacing: -0.4px;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #B7C2D6;
    }

    [data-testid="stSidebar"] hr {
        border-color: #293449;
        margin: 1.2rem 0;
    }

    /* ---------- Typography ---------- */

    h1, h2, h3 {
        color: #172033;
        letter-spacing: -0.6px;
        font-weight: 700;
    }

    h1 {
        font-size: clamp(1.8rem, 3vw, 2.5rem) !important;
    }

    h2 {
        font-size: 1.55rem !important;
    }

    h3 {
        font-size: 1.15rem !important;
    }

    [data-testid="stCaptionContainer"] {
        color: #64748B;
    }

    /* ---------- Buttons ---------- */

    .stButton > button,
    .stFormSubmitButton > button {
        min-height: 2.75rem;
        border-radius: 10px;
        border: 1px solid #D9E0EE;
        font-weight: 600;
        transition: all 0.18s ease;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: linear-gradient(
            115deg,
            #4F46E5,
            #6366F1
        );
        color: #FFFFFF;
        border: none;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.16);
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        border-color: #818CF8;
        transform: translateY(-1px);
    }

    /* ---------- Metric cards ---------- */

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 3px 12px rgba(15, 23, 42, 0.035);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: #4F46E5;
        font-weight: 750;
    }

    /* ---------- Content containers ---------- */

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #E2E8F0;
        border-radius: 16px;
    }

    [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stProgress"] > div {
        background: #E8ECF5;
        border-radius: 99px;
    }

    [data-testid="stProgress"] [role="progressbar"] {
        background: #4F46E5;
        border-radius: 99px;
    }

    /* ---------- Form fields ---------- */

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input {
        background: #FFFFFF;
        color: #172033;
        border-radius: 10px;
        border-color: #D7DFEC;
    }

    div[data-baseweb="select"] > div {
        background: #FFFFFF;
        border-radius: 10px;
        border-color: #D7DFEC;
    }

    /* ---------- Alerts ---------- */

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* ---------- Tables ---------- */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        overflow: hidden;
    }

    /* ---------- Responsive layout ---------- */

    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1.1rem 1rem 2rem;
        }

        h1 {
            font-size: 1.8rem !important;
        }

        [data-testid="stMetric"] {
            padding: 0.85rem;
        }
    }

/* SKILLPATH AI BRAND HEADER */

.login-brand {
    display: flex;
    align-items: center;
    gap: 14px;
    margin: 0 0 26px 8px;
}

.login-brand-icon {
    width: 54px;
    height: 54px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 16px;
    background: linear-gradient(135deg, #2563eb, #7c3aed);
    border: 1px solid rgba(103, 232, 249, 0.45);
    box-shadow: 0 0 22px rgba(59, 130, 246, 0.25);
    font-size: 28px;
}

.login-brand-name {
    color: #f8fafc;
    font-size: 26px;
    line-height: 1.2;
    font-weight: 800;
    letter-spacing: -0.7px;
}

.login-brand-name span {
    background: linear-gradient(90deg, #38bdf8, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.login-brand-tagline {
    margin-top: 5px;
    color: #aabbd9;
    font-size: 12px;
    line-height: 1.5;
}

/* STUDENT SKILL PROGRESS CARDS */

.student-skill-card {
    background: linear-gradient(
        145deg,
        #ffffff,
        #f7f7ff
    );
    border: 1px solid #e0e7ff;
    border-radius: 18px;
    padding: 20px;
    margin-top: 18px;
    min-height: 175px;
    box-shadow: 0 8px 22px rgba(79, 70, 229, 0.06);
    transition: transform 0.2s ease,
                box-shadow 0.2s ease;
}

.student-skill-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 26px rgba(79, 70, 229, 0.12);
}

.student-skill-top {
    display: flex;
    align-items: center;
    gap: 10px;
}

.student-skill-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: #eef2ff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
}

.student-skill-name {
    color: #334155;
    font-size: 14px;
    font-weight: 700;
}

.student-skill-score {
    color: #4f46e5;
    font-size: 32px;
    font-weight: 800;
    margin-top: 14px;
}

.student-skill-track {
    width: 100%;
    height: 8px;
    background: #e2e8f0;
    border-radius: 20px;
    overflow: hidden;
    margin-top: 10px;
}

.student-skill-fill {
    height: 100%;
    border-radius: 20px;
    transition: width 0.4s ease;
}

.student-skill-bottom {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    color: #64748b;
    font-size: 11px;
    font-weight: 600;
    margin-top: 12px;
}

    </style>
    """,
    unsafe_allow_html=True
)



# =========================================================
# PREMIUM NAVY / INDIGO / CYAN DESIGN OVERRIDES
# =========================================================

st.markdown(
    """
    <style>
    :root {
        --sp-navy: #10182B;
        --sp-navy-2: #17243D;
        --sp-indigo: #4F46E5;
        --sp-indigo-light: #6366F1;
        --sp-cyan: #06B6D4;
        --sp-ink: #172033;
        --sp-muted: #64748B;
        --sp-border: #E3E9F3;
        --sp-surface: #FFFFFF;
        --sp-canvas: #F4F7FC;
    }

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', sans-serif !important;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: var(--sp-canvas) !important;
        color: var(--sp-ink) !important;
    }

    [data-testid="stMain"] {
        background:
            radial-gradient(ellipse at 92% 0%, rgba(6,182,212,.07), transparent 30%),
            radial-gradient(ellipse at 0% 20%, rgba(79,70,229,.055), transparent 32%),
            var(--sp-canvas) !important;
    }

    [data-testid="stHeader"] {
        background: rgba(244,247,252,.88) !important;
        backdrop-filter: blur(12px);
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1460px !important;
        padding-top: 2rem !important;
        padding-bottom: 3.5rem !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {
        background: linear-gradient(180deg, var(--sp-navy), #121F35 72%, #17243D) !important;
        border-right: 1px solid rgba(148,163,184,.14);
    }

    section[data-testid="stSidebar"] * {
        color: #E7EDF8 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #AAB8CE !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: rgba(203,213,225,.16) !important;
    }

    section[data-testid="stSidebar"] .stButton > button {
        min-height: 44px !important;
        text-align: left !important;
        background: rgba(255,255,255,.035) !important;
        border: 1px solid rgba(255,255,255,.055) !important;
        border-radius: 11px !important;
        color: #DCE6F5 !important;
        box-shadow: none !important;
        transition: background .2s ease, border-color .2s ease,
                    transform .2s ease !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(99,102,241,.20) !important;
        border-color: rgba(129,140,248,.42) !important;
        transform: translateX(3px) !important;
        color: #FFFFFF !important;
    }

    /* Highlight only the currently selected sidebar page. */
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background: rgba(255,255,255,.035) !important;
        border: 1px solid rgba(255,255,255,.055) !important;
        color: #DCE6F5 !important;
        box-shadow: none !important;
        transform: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background: rgba(255,255,255,.085) !important;
        border-color: rgba(148,190,220,.24) !important;
        color: #FFFFFF !important;
        transform: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(110deg,#5145e5 0%,#087fae 100%) !important;
        border: 1px solid rgba(64,211,235,.75) !important;
        color: #FFFFFF !important;
        box-shadow: 0 7px 20px rgba(6,182,212,.18) !important;
        transform: none !important;
    }
    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background: linear-gradient(110deg,#6658f3 0%,#0798c2 100%) !important;
        border-color: #75e7f4 !important;
        color: #FFFFFF !important;
        transform: none !important;
    }

    /* Typography and section rhythm */
    h1, h2, h3, h4 {
        color: var(--sp-ink) !important;
        letter-spacing: -.045em !important;
        font-weight: 750 !important;
    }

    h1 { line-height: 1.12 !important; }
    [data-testid="stCaptionContainer"] { color: var(--sp-muted) !important; }

    /* Hero panels */
    .dashboard-hero, .parent-hero {
        position: relative;
        overflow: hidden;
        padding: 34px 36px !important;
        border-radius: 24px !important;
        background:
            radial-gradient(circle at 88% 8%, rgba(34,211,238,.27), transparent 28%),
            linear-gradient(120deg, #111B33 0%, #29358B 58%, #087E9B 115%) !important;
        border: 1px solid rgba(165,180,252,.20);
        box-shadow: 0 18px 42px rgba(17,27,51,.16) !important;
        animation: sp-enter .55s ease both;
    }

    .dashboard-title, .parent-title {
        color: #FFFFFF !important;
        font-size: clamp(26px, 3vw, 36px) !important;
        letter-spacing: -.05em !important;
    }

    .dashboard-subtitle, .parent-subtitle {
        color: #D8E5F5 !important;
        line-height: 1.7;
        max-width: 760px;
    }

    .section-title, .parent-section {
        color: var(--sp-ink) !important;
        font-size: 21px !important;
        font-weight: 750 !important;
        letter-spacing: -.035em;
    }

    /* Cards and metrics */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(255,255,255,.96) !important;
        border: 1px solid var(--sp-border) !important;
        border-radius: 18px !important;
        box-shadow: 0 5px 18px rgba(15,23,42,.035) !important;
        transition: transform .22s ease, box-shadow .22s ease,
                    border-color .22s ease !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: #C9D2F8 !important;
        box-shadow: 0 12px 28px rgba(37,51,91,.075) !important;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #FFFFFF, #F8FAFF) !important;
        border: 1px solid var(--sp-border) !important;
        border-radius: 16px !important;
        padding: 16px 18px !important;
        box-shadow: 0 4px 14px rgba(15,23,42,.035) !important;
        transition: transform .2s ease, box-shadow .2s ease !important;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 22px rgba(79,70,229,.09) !important;
    }

    [data-testid="stMetricLabel"] {
        color: #64748B !important;
        font-weight: 600 !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--sp-indigo) !important;
        font-weight: 800 !important;
        letter-spacing: -.04em;
    }

    .student-skill-card, .data-card, .history-card {
        background: #FFFFFF !important;
        border: 1px solid var(--sp-border) !important;
        border-radius: 17px !important;
        box-shadow: 0 5px 18px rgba(15,23,42,.04) !important;
        transition: transform .22s ease, box-shadow .22s ease,
                    border-color .22s ease !important;
    }

    .student-skill-card:hover, .data-card:hover, .history-card:hover {
        transform: translateY(-4px);
        border-color: #C7D2FE !important;
        box-shadow: 0 13px 28px rgba(79,70,229,.10) !important;
    }

    .student-skill-score, .score {
        color: var(--sp-indigo) !important;
    }

    .student-skill-track, .parent-progress-bar {
        background: #E8EDF6 !important;
        border-radius: 99px !important;
        overflow: hidden;
    }

    .student-skill-fill, .parent-progress-fill {
        background: linear-gradient(90deg, var(--sp-indigo), var(--sp-cyan)) !important;
        border-radius: 99px !important;
        transition: width .9s cubic-bezier(.2,.8,.2,1) !important;
    }


    /* Enhanced dashboard profile and circular performance panels */
    .sp-profile-panel, .sp-performance-panel {
        min-height: 208px;
        height: 100%;
        box-sizing: border-box;
        padding: 23px 25px;
        border-radius: 20px;
        background:
            radial-gradient(circle at 100% 0%, rgba(99,102,241,.10), transparent 38%),
            linear-gradient(145deg, #FFFFFF 0%, #F8FAFF 100%);
        border: 1px solid #DCE4F5;
        box-shadow: 0 9px 26px rgba(30,41,90,.055);
        transition: transform .22s ease, box-shadow .22s ease;
    }
    .sp-profile-panel:hover, .sp-performance-panel:hover {
        transform: translateY(-3px);
        box-shadow: 0 14px 30px rgba(49,46,129,.10);
    }
    .sp-panel-heading {
        display: flex;
        align-items: center;
        gap: 10px;
        color: #172033;
        font-size: 18px;
        font-weight: 750;
        letter-spacing: -.025em;
        margin-bottom: 17px;
    }
    .sp-heading-icon {
        display: inline-flex;
        width: 34px;
        height: 34px;
        align-items: center;
        justify-content: center;
        border-radius: 11px;
        background: #EEF0FF;
        font-size: 18px;
    }
    .sp-profile-content {
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .sp-avatar {
        flex: 0 0 66px;
        width: 66px;
        height: 66px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 20px;
        color: #FFFFFF;
        font-size: 23px;
        font-weight: 800;
        background: linear-gradient(135deg, #4F46E5, #0891B2);
        box-shadow: 0 8px 18px rgba(79,70,229,.20);
    }
    .sp-profile-name {
        color: #172033;
        font-size: 21px;
        font-weight: 800;
        margin-bottom: 6px;
    }
    .sp-profile-detail {
        color: #64748B;
        font-size: 12px;
        line-height: 1.8;
        overflow-wrap: anywhere;
    }
    .sp-profile-foot {
        border-top: 1px solid #E8ECF5;
        margin-top: 16px;
        padding-top: 11px;
        color: #71809A;
        font-size: 11px;
        font-weight: 600;
    }
    .sp-performance-subtitle {
        color: #71809A;
        font-size: 12px;
        margin-top: -10px;
        margin-bottom: 14px;
    }
    .sp-performance-content {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        min-height: 105px;
    }
    .sp-big-score {
        color: #4F46E5;
        font-size: clamp(38px, 4vw, 54px);
        line-height: 1.05;
        font-weight: 850;
        letter-spacing: -.06em;
    }
    .sp-score-caption {
        color: #53627D;
        font-size: 14px;
        font-weight: 700;
        margin-top: 5px;
    }
    .sp-score-status {
        display: inline-block;
        margin-top: 11px;
        padding: 5px 10px;
        border-radius: 99px;
        color: #4F46E5;
        background: #EEF0FF;
        font-size: 10px;
        font-weight: 700;
    }
    .sp-ring-wrap {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 4px;
    }
    .sp-progress-ring {
        --progress: 0%;
        width: 112px;
        height: 112px;
        border-radius: 50%;
        display: grid;
        place-items: center;
        background: conic-gradient(#4F46E5 var(--progress), #E5EAF4 var(--progress));
        box-shadow: 0 5px 16px rgba(79,70,229,.10);
    }
    .sp-ring-inner {
        width: 88px;
        height: 88px;
        border-radius: 50%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        background: #FFFFFF;
        color: #172033;
    }
    .sp-ring-inner span {
        font-size: 19px;
        font-weight: 850;
    }
    .sp-ring-inner small {
        color: #8491A7;
        font-size: 8px;
        font-weight: 800;
        letter-spacing: .12em;
    }
    @media (max-width: 700px) {
        .sp-profile-panel, .sp-performance-panel { padding: 18px; }
        .sp-avatar { width: 54px; height: 54px; flex-basis: 54px; }
        .sp-progress-ring { width: 88px; height: 88px; }
        .sp-ring-inner { width: 69px; height: 69px; }
        .sp-ring-inner span { font-size: 16px; }
    }

    /* Buttons */
    .stButton > button, .stFormSubmitButton > button {
        min-height: 44px !important;
        border-radius: 11px !important;
        font-weight: 650 !important;
        border: 1px solid #DCE3EF !important;
        background: #FFFFFF !important;
        color: #26334A !important;
        transition: transform .18s ease, box-shadow .18s ease,
                    border-color .18s ease, background .18s ease !important;
    }

    .stButton > button:hover, .stFormSubmitButton > button:hover {
        transform: translateY(-2px);
        border-color: #A5B4FC !important;
        box-shadow: 0 7px 17px rgba(79,70,229,.10) !important;
        color: var(--sp-indigo) !important;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        color: #FFFFFF !important;
        background: linear-gradient(110deg, #4F46E5, #0891B2) !important;
        border: none !important;
        box-shadow: 0 7px 18px rgba(79,70,229,.20) !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        color: #FFFFFF !important;
        box-shadow: 0 11px 24px rgba(79,70,229,.25) !important;
    }

    /* Inputs, selects and text areas */
    .stTextInput input, .stTextArea textarea, .stNumberInput input,
    .stDateInput input, div[data-baseweb="select"] > div {
        background: #FFFFFF !important;
        color: var(--sp-ink) !important;
        border: 1px solid #D7DFEC !important;
        border-radius: 11px !important;
        transition: border-color .18s ease, box-shadow .18s ease !important;
    }

    .stTextInput input:focus, .stTextArea textarea:focus,
    .stNumberInput input:focus {
        border-color: #818CF8 !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,.12) !important;
    }

    /* Progress, expanders, tables and alerts */
    [data-testid="stProgress"] > div {
        background: #E8EDF6 !important;
        border-radius: 99px !important;
    }

    [data-testid="stProgress"] [role="progressbar"] {
        background: linear-gradient(90deg, #4F46E5, #06B6D4) !important;
        border-radius: 99px !important;
    }

    [data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1px solid var(--sp-border) !important;
        border-radius: 13px !important;
        overflow: hidden;
    }

    [data-testid="stAlert"] {
        border-radius: 13px !important;
        border-width: 1px !important;
    }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid var(--sp-border) !important;
        border-radius: 13px !important;
        overflow: hidden;
    }

    /* Login */
    .hero {
        background:
            radial-gradient(circle at 90% 10%, rgba(6,182,212,.17), transparent 32%),
            linear-gradient(145deg, #FFFFFF, #F3F6FF) !important;
        border: 1px solid #DCE4F5 !important;
        box-shadow: 0 22px 55px rgba(17,27,51,.08) !important;
        animation: sp-enter .6s ease both;
    }

    .hero-title span {
        background: linear-gradient(100deg, #4F46E5, #0891B2) !important;
        -webkit-background-clip: text !important;
        background-clip: text !important;
    }

    .badge {
        color: #4338CA !important;
        background: linear-gradient(100deg, #EEF2FF, #ECFEFF) !important;
    }

    .brand-icon, .login-brand-icon {
        background: linear-gradient(135deg, #4F46E5, #06B6D4) !important;
        box-shadow: 0 8px 22px rgba(79,70,229,.24);
    }

    /* Subtle entrance motion; respect reduced-motion preference */
    @keyframes sp-enter {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: .01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: .01ms !important;
            scroll-behavior: auto !important;
        }
    }

    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1rem .9rem 2rem !important;
        }
        .dashboard-hero, .parent-hero {
            padding: 24px 20px !important;
            border-radius: 18px !important;
        }
        .dashboard-title, .parent-title {
            font-size: 25px !important;
        }
    }

    /* =====================================================
       SKILLPATH AI — PREMIUM LOGIN & REGISTRATION SCREENS
       ===================================================== */

    /* Left-side welcome / feature panel */
    .hero {
        min-height: 520px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 48px 38px !important;
        overflow: hidden;
        color: #FFFFFF !important;
        border: 1px solid rgba(255,255,255,.12) !important;
        background:
            radial-gradient(circle at 86% 12%, rgba(34,211,238,.30), transparent 28%),
            radial-gradient(circle at 8% 100%, rgba(99,102,241,.28), transparent 34%),
            linear-gradient(140deg, #0B1730 0%, #202B68 52%, #087F9D 100%) !important;
        box-shadow: 0 24px 55px rgba(20,35,85,.20) !important;
    }
    .hero .badge {
        width: fit-content;
        color: #E0F2FE !important;
        background: rgba(255,255,255,.12) !important;
        border: 1px solid rgba(255,255,255,.20) !important;
        backdrop-filter: blur(8px);
    }
    .hero .hero-title,
    .hero .hero-title span {
        color: #FFFFFF !important;
    }
    .hero .hero-title span {
        background: linear-gradient(90deg, #A5B4FC, #67E8F9);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero .hero-description {
        max-width: 560px;
        color: rgba(241,245,249,.86) !important;
        font-size: 15px !important;
        line-height: 1.85 !important;
    }
    .hero .feature-chip {
        color: #F8FAFC !important;
        background: rgba(255,255,255,.10) !important;
        border: 1px solid rgba(255,255,255,.19) !important;
        box-shadow: none !important;
        backdrop-filter: blur(8px);
    }
    .hero .feature-chip:hover {
        background: rgba(255,255,255,.17) !important;
        border-color: rgba(103,232,249,.55) !important;
    }

    /* Login / registration card wrapper */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.login-heading) {
        padding: 28px 28px 24px !important;
        border: 1px solid #DCE4F5 !important;
        border-radius: 24px !important;
        background:
            radial-gradient(circle at 100% 0%, rgba(99,102,241,.07), transparent 34%),
            linear-gradient(145deg, #FFFFFF, #F8FAFF) !important;
        box-shadow: 0 18px 48px rgba(30,41,90,.10) !important;
    }
    .login-heading {
        color: #172554 !important;
        font-size: 30px !important;
        font-weight: 850 !important;
        letter-spacing: -1px !important;
    }
    .login-description {
        color: #64748B !important;
        font-size: 13px !important;
        margin-top: 5px;
        margin-bottom: 22px !important;
    }

    /* Inputs and selectors on authentication screens */
    div[data-testid="stTextInput"] label,
    div[data-testid="stSelectbox"] label,
    div[data-testid="stRadio"] label {
        color: #334155 !important;
        font-weight: 650 !important;
        font-size: 12px !important;
    }
    div[data-testid="stTextInput"] input {
        min-height: 44px !important;
        border: 1px solid #D9E1F0 !important;
        border-radius: 12px !important;
        background: #FFFFFF !important;
        color: #172033 !important;
        transition: border-color .2s ease, box-shadow .2s ease;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,.13) !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        border-radius: 12px !important;
        border-color: #D9E1F0 !important;
        background: #FFFFFF !important;
    }
    div[data-testid="stRadio"] [role="radiogroup"] {
        gap: 8px;
    }
    div[data-testid="stRadio"] [role="radiogroup"] label {
        padding: 8px 13px;
        border: 1px solid #E0E7F4;
        border-radius: 11px;
        background: #F8FAFF;
    }

    /* Auth actions */
    div[data-testid="stButton"] button[kind="primary"] {
        min-height: 46px !important;
        border: 0 !important;
        border-radius: 13px !important;
        color: #FFFFFF !important;
        font-weight: 750 !important;
        background: linear-gradient(105deg, #4F46E5, #2563EB 55%, #0891B2) !important;
        box-shadow: 0 9px 20px rgba(79,70,229,.20) !important;
        transition: transform .2s ease, box-shadow .2s ease;
    }
    div[data-testid="stButton"] button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 13px 25px rgba(79,70,229,.27) !important;
    }

    /* Auth helper text and alerts */
    div[data-testid="stCaptionContainer"] p {
        color: #71809A;
        font-size: 11px;
        line-height: 1.55;
    }
    div[data-testid="stAlert"] {
        border-radius: 12px !important;
    }

    @media (max-width: 900px) {
        .hero {
            min-height: auto;
            padding: 32px 25px !important;
            margin-bottom: 18px;
        }
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.login-heading) {
            padding: 22px 18px !important;
        }
    }


    /* =========================================================
       AUTH EXPERIENCE — MIDNIGHT NAVY + FUTURE TECH
       Scoped to the login screen so dashboard styling is intact.
       ========================================================= */

    /* Full-page midnight canvas */
    .stApp:has(.hero) {
        background:
            radial-gradient(ellipse at 12% 18%, rgba(79,70,229,.25), transparent 34%),
            radial-gradient(ellipse at 88% 78%, rgba(6,182,212,.20), transparent 36%),
            linear-gradient(135deg, #071326 0%, #101B3C 48%, #0B2941 100%) !important;
        min-height: 100vh;
    }
    .stApp:has(.hero) [data-testid="stHeader"] {
        background: transparent !important;
    }
    .stApp:has(.hero) [data-testid="stToolbar"] {
        background: transparent !important;
    }
    .stApp:has(.hero) [data-testid="stMain"] {
        background: transparent !important;
    }
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] {
        max-width: 1440px !important;
        padding-top: clamp(2.5rem, 7vh, 5.5rem) !important;
        padding-bottom: 3rem !important;
    }

    /* Atmospheric lighting behind the two-column login layout */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] > div {
        position: relative;
    }
    .stApp:has(.hero) .hero {
        position: relative;
        isolation: isolate;
        min-height: 570px;
        padding: clamp(36px, 4vw, 58px) !important;
        border-radius: 30px !important;
        overflow: hidden;
        display: flex;
        flex-direction: column;
        justify-content: center;
        border: 1px solid rgba(148,163,255,.22) !important;
        background:
            radial-gradient(circle at 82% 24%, rgba(34,211,238,.28), transparent 27%),
            radial-gradient(circle at 18% 88%, rgba(99,102,241,.34), transparent 34%),
            linear-gradient(145deg, #101A3A 0%, #1C2860 52%, #075B78 100%) !important;
        box-shadow:
            0 28px 80px rgba(0,0,0,.34),
            inset 0 1px 0 rgba(255,255,255,.10) !important;
    }
    .stApp:has(.hero) .hero::before {
        content: "";
        position: absolute;
        z-index: -1;
        width: 390px;
        height: 390px;
        right: -95px;
        top: -95px;
        border-radius: 50%;
        border: 1px solid rgba(103,232,249,.28);
        box-shadow:
            0 0 0 28px rgba(103,232,249,.035),
            0 0 0 58px rgba(129,140,248,.035),
            inset 0 0 55px rgba(34,211,238,.08);
    }
    .stApp:has(.hero) .hero::after {
        content: "✦";
        position: absolute;
        right: 12%;
        bottom: 13%;
        color: rgba(165,243,252,.75);
        font-size: 34px;
        text-shadow: 0 0 28px rgba(34,211,238,.8);
    }
    .stApp:has(.hero) .hero .badge {
        width: fit-content;
        margin-bottom: 30px;
        padding: 10px 16px;
        color: #CFFAFE !important;
        background: rgba(255,255,255,.09) !important;
        border: 1px solid rgba(165,243,252,.24) !important;
        box-shadow: inset 0 1px 0 rgba(255,255,255,.08);
        backdrop-filter: blur(12px);
    }
    .stApp:has(.hero) .hero .hero-title {
        max-width: 620px;
        color: #FFFFFF !important;
        font-size: clamp(42px, 5vw, 66px) !important;
        line-height: 1.04 !important;
        letter-spacing: -2.5px !important;
        text-shadow: 0 8px 32px rgba(0,0,0,.16);
    }
    .stApp:has(.hero) .hero .hero-title span {
        background: linear-gradient(95deg, #818CF8 0%, #38BDF8 52%, #67E8F9 100%);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .stApp:has(.hero) .hero .hero-description {
        max-width: 540px;
        margin-top: 4px;
        color: rgba(226,239,255,.83) !important;
        font-size: 15px !important;
        line-height: 1.9 !important;
    }
    .stApp:has(.hero) .feature-row {
        max-width: 550px;
        gap: 12px;
        margin-top: 10px;
    }
    .stApp:has(.hero) .feature-chip {
        padding: 12px 15px;
        color: #EAFBFF !important;
        background: rgba(255,255,255,.085) !important;
        border: 1px solid rgba(186,230,253,.20) !important;
        border-radius: 13px !important;
        box-shadow: 0 8px 20px rgba(0,0,0,.10);
        backdrop-filter: blur(10px);
    }
    .stApp:has(.hero) .feature-chip:hover {
        background: rgba(34,211,238,.15) !important;
        border-color: rgba(103,232,249,.55) !important;
    }

    /* Right-side authentication card: clean white glass against navy */
    .stApp:has(.hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.login-heading) {
        min-height: 570px;
        display: flex;
        align-items: center;
        padding: clamp(28px, 3vw, 42px) !important;
        border-radius: 28px !important;
        border: 1px solid rgba(255,255,255,.72) !important;
        background: linear-gradient(145deg, rgba(255,255,255,.98), rgba(241,246,255,.97)) !important;
        box-shadow:
            0 28px 75px rgba(0,0,0,.28),
            0 0 0 1px rgba(129,140,248,.12) !important;
    }
    .stApp:has(.hero) .login-heading {
        color: #101A3A !important;
        font-size: clamp(27px, 2.3vw, 34px) !important;
        font-weight: 850 !important;
        letter-spacing: -1.2px !important;
    }
    .stApp:has(.hero) .login-description {
        color: #64748B !important;
        margin-bottom: 25px !important;
    }
    .stApp:has(.hero) div[data-testid="stTextInput"] input {
        min-height: 48px !important;
        border-radius: 12px !important;
        border: 1px solid #D9E2F1 !important;
        background: #FFFFFF !important;
        color: #172033 !important;
    }
    .stApp:has(.hero) div[data-testid="stTextInput"] input:focus {
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,.14) !important;
    }
    .stApp:has(.hero) div[data-testid="stTextInput"] label,
    .stApp:has(.hero) div[data-testid="stSelectbox"] label,
    .stApp:has(.hero) div[data-testid="stRadio"] label {
        color: #34415B !important;
        font-weight: 700 !important;
    }
    .stApp:has(.hero) div[data-testid="stRadio"] [role="radiogroup"] {
        gap: 8px;
    }
    .stApp:has(.hero) div[data-testid="stRadio"] [role="radiogroup"] label {
        padding: 8px 12px;
        border: 1px solid #E0E7F2;
        border-radius: 11px;
        background: #F5F7FF;
    }
    .stApp:has(.hero) div[data-testid="stButton"] button[kind="primary"] {
        min-height: 48px !important;
        border: 0 !important;
        border-radius: 13px !important;
        color: #FFFFFF !important;
        font-weight: 800 !important;
        background: linear-gradient(105deg, #4F46E5 0%, #2563EB 55%, #0891B2 100%) !important;
        box-shadow: 0 10px 24px rgba(79,70,229,.24) !important;
    }
    .stApp:has(.hero) div[data-testid="stButton"] button[kind="primary"]:hover {
        filter: brightness(1.06);
        transform: translateY(-1px);
        box-shadow: 0 14px 28px rgba(79,70,229,.30) !important;
    }
    .stApp:has(.hero) div[data-testid="stCaptionContainer"] p {
        color: #71809A !important;
    }
    .stApp:has(.hero) div[data-testid="stAlert"] {
        border-radius: 12px !important;
    }

    /* Remove unnecessary pale page background and tighten layout on mobile */
    @media (max-width: 900px) {
        .stApp:has(.hero) [data-testid="stMainBlockContainer"] {
            padding: 1.5rem 1rem 2rem !important;
        }
        .stApp:has(.hero) .hero {
            min-height: 390px;
            margin-bottom: 18px;
            padding: 30px 25px !important;
        }
        .stApp:has(.hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.login-heading) {
            min-height: auto;
            padding: 25px 22px !important;
        }
    }


    /* =========================================================
       FIX: FORCE THE ENTIRE LOGIN VIEW TO MIDNIGHT NAVY
       Streamlit paints several nested background layers.
       Override each layer while the login hero is present.
       ========================================================= */
    html:has(.hero),
    body:has(.hero) {
        background: #071326 !important;
        background-color: #071326 !important;
    }

    body:has(.hero) .stApp,
    .stApp:has(.hero),
    .stApp:has(.hero) [data-testid="stAppViewContainer"],
    .stApp:has(.hero) [data-testid="stApp"],
    .stApp:has(.hero) [data-testid="stMain"],
    .stApp:has(.hero) section.main,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"],
    .stApp:has(.hero) [data-testid="stAppViewBlockContainer"] {
        background-color: #071326 !important;
        background-image:
            radial-gradient(ellipse at 12% 18%, rgba(79,70,229,.28) 0%, transparent 36%),
            radial-gradient(ellipse at 88% 78%, rgba(6,182,212,.22) 0%, transparent 38%),
            linear-gradient(135deg, #071326 0%, #101B3C 52%, #0B2941 100%) !important;
        background-attachment: fixed !important;
    }

    /* Streamlit content wrappers must remain transparent */
    .stApp:has(.hero) [data-testid="stMain"] > div,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] > div,
    .stApp:has(.hero) [data-testid="stVerticalBlock"],
    .stApp:has(.hero) [data-testid="stHorizontalBlock"] {
        background-color: transparent !important;
    }

    /* Keep the toolbar/header from creating a pale strip */
    .stApp:has(.hero) header,
    .stApp:has(.hero) [data-testid="stHeader"],
    .stApp:has(.hero) [data-testid="stToolbar"] {
        background: transparent !important;
    }

    /* Give the white login card a little more contrast on the dark canvas */
    .stApp:has(.hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.login-heading) {
        background: linear-gradient(145deg, #FFFFFF 0%, #F2F6FF 100%) !important;
        border: 1px solid rgba(165,180,252,.55) !important;
        box-shadow:
            0 26px 70px rgba(0,0,0,.34),
            0 0 0 1px rgba(103,232,249,.10) !important;
    }


    /* =========================================================
       AUTH TEXT READABILITY — DARK GLASS LOGIN CARD
       ========================================================= */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] {
        background:
            linear-gradient(145deg, rgba(22,36,73,.94), rgba(11,34,61,.94)) !important;
        border: 1px solid rgba(125,211,252,.25) !important;
        border-radius: 24px !important;
        box-shadow:
            0 24px 65px rgba(0,0,0,.30),
            inset 0 1px 0 rgba(255,255,255,.07) !important;
    }

    /* Main auth heading and explanatory text */
    .stApp:has(.hero) .login-heading,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] .login-heading {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 30px !important;
        font-weight: 850 !important;
        letter-spacing: -.8px !important;
    }
    .stApp:has(.hero) .login-description,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] .login-description {
        color: #C7D7F0 !important;
        -webkit-text-fill-color: #C7D7F0 !important;
    }

    /* Labels, captions and ordinary Streamlit text in auth panel */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] label,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] p {
        color: #DCE8FA !important;
        -webkit-text-fill-color: #DCE8FA !important;
    }

    /* Keep radio options as bright, readable pills */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] [role="radiogroup"] label {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        background: #F4F7FF !important;
        border: 1px solid #C7D2FE !important;
        border-radius: 11px !important;
    }
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] [role="radiogroup"] label p,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] [role="radiogroup"] label span {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
    }

    /* Registration subheadings */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] h1,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] h2,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] h3 {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

    /* Inputs remain white with dark entered text */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] input {
        color: #172033 !important;
        -webkit-text-fill-color: #172033 !important;
        background: #FFFFFF !important;
        caret-color: #4F46E5 !important;
    }
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] input::placeholder {
        color: #94A3B8 !important;
        -webkit-text-fill-color: #94A3B8 !important;
    }

    /* Alerts remain legible on the dark card */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stAlert"] p {
        color: inherit !important;
        -webkit-text-fill-color: currentColor !important;
    }


    /* SkillPath AI brand identity on login and registration */
    .stApp:has(.hero) .sp-auth-brand {
        display: flex;
        align-items: center;
        gap: 14px;
        margin-bottom: 38px;
        position: relative;
        z-index: 2;
    }
    .stApp:has(.hero) .sp-auth-brand-mark {
        width: 58px;
        height: 58px;
        flex: 0 0 58px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 18px;
        font-size: 28px;
        background: linear-gradient(135deg, #6366F1 0%, #2563EB 48%, #06B6D4 100%);
        border: 1px solid rgba(255,255,255,.28);
        box-shadow: 0 10px 28px rgba(6,182,212,.22), inset 0 1px 0 rgba(255,255,255,.25);
    }
    .stApp:has(.hero) .sp-auth-brand-name {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 24px;
        font-weight: 850;
        line-height: 1.1;
        letter-spacing: -.7px;
    }
    .stApp:has(.hero) .sp-auth-brand-name span {
        color: #67E8F9 !important;
        -webkit-text-fill-color: #67E8F9 !important;
    }
    .stApp:has(.hero) .sp-auth-brand-tagline {
        margin-top: 5px;
        color: #BBD7EF !important;
        -webkit-text-fill-color: #BBD7EF !important;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: 1.15px;
    }
    @media (max-width: 900px) {
        .stApp:has(.hero) .sp-auth-brand {
            margin-bottom: 25px;
        }
        .stApp:has(.hero) .sp-auth-brand-mark {
            width: 50px;
            height: 50px;
            flex-basis: 50px;
        }
        .stApp:has(.hero) .sp-auth-brand-name {
            font-size: 21px;
        }
    }


    /* FINAL AUTH FORM VISIBILITY FIX — target the actual right column */
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) {
        align-self: stretch !important;
        padding: 30px 30px 26px !important;
        border-radius: 26px !important;
        border: 1px solid rgba(125,211,252,.30) !important;
        background:
            linear-gradient(145deg, rgba(24,39,78,.97), rgba(10,34,61,.97)) !important;
        box-shadow: 0 22px 60px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.08) !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) .login-heading,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) .login-heading * {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 29px !important;
        font-weight: 850 !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) .login-description,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) .login-description * {
        color: #D6E6FA !important;
        -webkit-text-fill-color: #D6E6FA !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stTextInput"] label,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stRadio"] > label,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stSelectbox"] label,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stMarkdownContainer"] p,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stCaptionContainer"] p {
        color: #E2ECFA !important;
        -webkit-text-fill-color: #E2ECFA !important;
        font-weight: 650 !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stRadio"] [role="radiogroup"] label {
        background: #F4F7FF !important;
        border: 1px solid #C7D2FE !important;
        border-radius: 11px !important;
        color: #172554 !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stRadio"] [role="radiogroup"] label p,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stRadio"] [role="radiogroup"] label span {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) input {
        background: #FFFFFF !important;
        color: #172033 !important;
        -webkit-text-fill-color: #172033 !important;
        border: 1px solid #D5DFEF !important;
        border-radius: 11px !important;
        min-height: 46px !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) input::placeholder {
        color: #8795AA !important;
        -webkit-text-fill-color: #8795AA !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) [data-testid="stButton"] button[kind="primary"] {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        background: linear-gradient(105deg, #4F46E5, #2563EB 55%, #0891B2) !important;
        border: 0 !important;
        border-radius: 12px !important;
        font-weight: 800 !important;
        min-height: 47px !important;
    }
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) h1,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) h2,
    .stApp:has(.hero) [data-testid="column"]:has(.login-heading) h3 {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }
    @media (max-width: 900px) {
        .stApp:has(.hero) [data-testid="column"]:has(.login-heading) {
            padding: 23px 20px !important;
            margin-top: 16px;
        }
    }


    /* FINAL FIX: Streamlit widget labels are nested in widget-label wrappers.
       Force readable contrast on Account, Email, Password and other form labels. */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] label,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stTextInput"] label *,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] > label,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] > label *,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stSelectbox"] label,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stSelectbox"] label *,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"],
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"] *,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] label[data-testid="stWidgetLabel"],
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] label[data-testid="stWidgetLabel"] * {
        color: #F8FAFF !important;
        -webkit-text-fill-color: #F8FAFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        text-shadow: 0 1px 2px rgba(0,0,0,.25) !important;
    }

    /* Preserve dark text inside the light Student/Parent and Login/Create Account pills */
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] [role="radiogroup"] label,
    .stApp:has(.hero) [data-testid="stMainBlockContainer"] [data-testid="stRadio"] [role="radiogroup"] label * {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        text-shadow: none !important;
    }


    /* =========================================================
       SKILLPATH AI — DASHBOARD MIDNIGHT NAVY BACKGROUND
       Scoped to the student dashboard hero so other pages
       and the login experience keep their existing styling.
       ========================================================= */
    html:has(.dashboard-hero),
    body:has(.dashboard-hero) {
        background: #071326 !important;
        background-color: #071326 !important;
    }

    body:has(.dashboard-hero) .stApp,
    .stApp:has(.dashboard-hero),
    .stApp:has(.dashboard-hero) [data-testid="stAppViewContainer"],
    .stApp:has(.dashboard-hero) [data-testid="stMain"],
    .stApp:has(.dashboard-hero) section.main,
    .stApp:has(.dashboard-hero) [data-testid="stMainBlockContainer"],
    .stApp:has(.dashboard-hero) [data-testid="stAppViewBlockContainer"] {
        background-color: #071326 !important;
        background-image:
            radial-gradient(ellipse at 10% 12%, rgba(79,70,229,.24) 0%, transparent 34%),
            radial-gradient(ellipse at 92% 78%, rgba(6,182,212,.18) 0%, transparent 36%),
            linear-gradient(135deg, #071326 0%, #101B3C 54%, #0B2941 100%) !important;
        background-attachment: fixed !important;
    }

    .stApp:has(.dashboard-hero) [data-testid="stMain"] > div,
    .stApp:has(.dashboard-hero) [data-testid="stMainBlockContainer"] > div,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlock"],
    .stApp:has(.dashboard-hero) [data-testid="stHorizontalBlock"] {
        background-color: transparent !important;
    }

    .stApp:has(.dashboard-hero) header,
    .stApp:has(.dashboard-hero) [data-testid="stHeader"],
    .stApp:has(.dashboard-hero) [data-testid="stToolbar"] {
        background: transparent !important;
    }

    /* Dashboard headings become readable on the dark canvas */
    .stApp:has(.dashboard-hero) .section-title,
    .stApp:has(.dashboard-hero) .parent-section {
        color: #F8FAFC !important;
    }

    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h1,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h2,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h3 {
        color: #F8FAFC;
    }

    /* Preserve bright white dashboard cards on the dark background */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"],
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] {
        background: linear-gradient(145deg, #FFFFFF 0%, #F4F7FF 100%) !important;
        border: 1px solid rgba(199,210,254,.65) !important;
        box-shadow: 0 12px 30px rgba(0,0,0,.16) !important;
    }

    /* Make the top dashboard welcome panel stand out */
    .stApp:has(.dashboard-hero) .dashboard-hero {
        border: 1px solid rgba(165,180,252,.25);
        box-shadow: 0 22px 48px rgba(0,0,0,.25);
    }

    @media (max-width: 768px) {
        .stApp:has(.dashboard-hero) [data-testid="stMainBlockContainer"] {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
    }


    /* =========================================================
       DASHBOARD READABILITY PASS
       Keep page dark; make headings and descriptions bright.
       Give summary/action panels defined surfaces and contrast.
       ========================================================= */

    .stApp:has(.dashboard-hero) .section-title,
    .stApp:has(.dashboard-hero) .section-title *,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h1,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h2,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h3,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h4 {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
    }

    .stApp:has(.dashboard-hero) .card-description,
    .stApp:has(.dashboard-hero) .card-description *,
    .stApp:has(.dashboard-hero) [data-testid="stCaptionContainer"] p {
        color: #B9C9E2 !important;
        -webkit-text-fill-color: #B9C9E2 !important;
    }

    /* Readiness, career-summary and other bordered metric panels */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, #FFFFFF 0%, #F2F6FF 100%) !important;
        border: 1px solid #CBD8F2 !important;
        border-radius: 17px !important;
        box-shadow: 0 12px 28px rgba(0,0,0,.18) !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"],
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] strong,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] h1,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] h2,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] h3,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] p {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
    }

    /* Streamlit info / warning / success messages */
    .stApp:has(.dashboard-hero) [data-testid="stAlert"] p,
    .stApp:has(.dashboard-hero) [data-testid="stAlert"] span {
        color: #EAF2FF !important;
        -webkit-text-fill-color: #EAF2FF !important;
    }

    /* Quick-action tiles use translucent navy glass with white copy */
    .stApp:has(.dashboard-hero) .card-title,
    .stApp:has(.dashboard-hero) .card-title *,
    .stApp:has(.dashboard-hero) .quick-action-title {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }
    .stApp:has(.dashboard-hero) .quick-action-card,
    .stApp:has(.dashboard-hero) [class*="action-card"] {
        background: linear-gradient(145deg, rgba(30,48,91,.92), rgba(12,55,80,.92)) !important;
        border: 1px solid rgba(125,211,252,.24) !important;
        border-radius: 17px !important;
        box-shadow: 0 12px 28px rgba(0,0,0,.16) !important;
    }

    /* All standard labels on the dark dashboard are bright enough */
    .stApp:has(.dashboard-hero) [data-testid="stMainBlockContainer"] > div > div
    [data-testid="stMarkdownContainer"] p {
        color: #E1EAF8;
    }

    /* Keep table content and selectors readable */
    .stApp:has(.dashboard-hero) [data-testid="stDataFrame"],
    .stApp:has(.dashboard-hero) [data-testid="stTable"] {
        background: #FFFFFF !important;
        border-radius: 12px !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stSelectbox"] label,
    .stApp:has(.dashboard-hero) [data-testid="stDateInput"] label {
        color: #F1F5F9 !important;
        -webkit-text-fill-color: #F1F5F9 !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stSelectbox"] div[data-baseweb="select"] * {
        color: #172033 !important;
    }


    /* =========================================================
       FINAL DASHBOARD CONTRAST FIX
       Fix pale text on white KPI cards, transparent summary
       cards, expanders and white action buttons.
       ========================================================= */

    /* KPI cards: force dark, high-contrast label and value text */
    .stApp:has(.dashboard-hero) [data-testid="stMetric"],
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] > div {
        background: #FFFFFF !important;
        border: 1px solid #C7D2E8 !important;
        border-radius: 15px !important;
        box-shadow: 0 8px 22px rgba(0,0,0,.18) !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] label,
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] label *,
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricLabel"],
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricLabel"] *,
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"],
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"] *,
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricDelta"],
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricDelta"] * {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        opacity: 1 !important;
        visibility: visible !important;
        text-shadow: none !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-weight: 800 !important;
    }

    /* Bordered summary containers: visible white surface and navy copy */
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF !important;
        background-color: #FFFFFF !important;
        border: 1.5px solid #B8C7E3 !important;
        border-radius: 16px !important;
        box-shadow: 0 9px 24px rgba(0,0,0,.16) !important;
    }
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"],
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] *,
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] *,
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] p,
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"] strong {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        opacity: 1 !important;
        text-shadow: none !important;
    }

    /* Keep quick-action cards dark/glass; their text remains white */
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.card-title) {
        background: linear-gradient(145deg, #17264A 0%, #103B56 100%) !important;
        border: 1px solid rgba(103,232,249,.42) !important;
    }
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.card-title) .card-title,
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.card-title) .card-title *,
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.card-title) .card-description,
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.card-title) .card-description * {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
    }
    .stApp:has(.dashboard-hero) div[data-testid="stVerticalBlockBorderWrapper"]:has(.card-title) .card-description {
        color: #C9D8EE !important;
        -webkit-text-fill-color: #C9D8EE !important;
    }

    /* White Streamlit buttons must use dark readable text */
    .stApp:has(.dashboard-hero) [data-testid="stButton"] button,
    .stApp:has(.dashboard-hero) [data-testid="stDownloadButton"] button {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        background: #FFFFFF !important;
        border: 1px solid #AFC0DF !important;
        font-weight: 700 !important;
        opacity: 1 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,.12) !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stButton"] button *,
    .stApp:has(.dashboard-hero) [data-testid="stDownloadButton"] button * {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        opacity: 1 !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stButton"] button:hover,
    .stApp:has(.dashboard-hero) [data-testid="stDownloadButton"] button:hover {
        background: #EAF2FF !important;
        border-color: #6366F1 !important;
    }

    /* Assessment-history expanders: dark text on white summary bars */
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1px solid #B8C7E3 !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] summary,
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] summary *,
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] [data-testid="stMarkdownContainer"],
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] [data-testid="stMarkdownContainer"] * {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        opacity: 1 !important;
    }

    /* Readability for labels and small text on the dark page canvas */
    .stApp:has(.dashboard-hero) [data-testid="stMainBlockContainer"] > div
    > [data-testid="stVerticalBlock"] > [data-testid="stMarkdownContainer"] p,
    .stApp:has(.dashboard-hero) [data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"] p {
        color: #D7E4F7 !important;
        -webkit-text-fill-color: #D7E4F7 !important;
        opacity: 1 !important;
    }

    /* The chart's own white canvas and labels remain unchanged. */


    /* =========================================================
       SKILLPATH AI DASHBOARD — VISIBLE CARD SYSTEM
       Robust Streamlit selectors: no dependency on :has() inside
       embedded HTML components.
       ========================================================= */

    /* All bordered Streamlit containers become visible glass cards */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(145deg, rgba(24,39,78,.97), rgba(13,53,78,.97)) !important;
        background-color: #14264A !important;
        border: 1.5px solid #3B82F6 !important;
        border-radius: 16px !important;
        box-shadow:
            0 10px 26px rgba(0,0,0,.22),
            inset 0 1px 0 rgba(255,255,255,.08) !important;
        padding: 14px !important;
        overflow: visible !important;
    }

    /* Target the actual inner content wrapper too */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] > div {
        background: transparent !important;
        border-color: transparent !important;
    }

    /* Readiness and career-summary card copy */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"],
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] strong,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] h1,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] h2,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] h3,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] p,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] label {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
        opacity: 1 !important;
        text-shadow: none !important;
    }

    /* Markdown headings inside the cards are crisp and bright */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] h1,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] h2,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] h3 {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 800 !important;
    }

    /* Native Streamlit metrics: dark glass tile, white label/value */
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] {
        background: linear-gradient(145deg, #18274E, #10435F) !important;
        border: 1.5px solid #3B82F6 !important;
        border-radius: 16px !important;
        padding: 16px !important;
        box-shadow: 0 10px 24px rgba(0,0,0,.20) !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] *,
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] label,
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"],
    .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricLabel"] {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
    }

    /* Quick action card iframe titles stay as authored; outline their host containers */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] button {
        background: #FFFFFF !important;
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        border: 1px solid #A5B4FC !important;
        border-radius: 10px !important;
        font-weight: 750 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,.15) !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] button * {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
    }

    /* Keep tables and chart canvas white for data readability */
    .stApp:has(.dashboard-hero) [data-testid="stDataFrame"],
    .stApp:has(.dashboard-hero) [data-testid="stTable"] {
        background: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 12px !important;
    }

    /* Assessment history expanders: visible outline with readable summary */
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] {
        background: #FFFFFF !important;
        border: 1.5px solid #94A3B8 !important;
        border-radius: 12px !important;
    }
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] summary,
    .stApp:has(.dashboard-hero) [data-testid="stExpander"] summary * {
        color: #172554 !important;
        -webkit-text-fill-color: #172554 !important;
        opacity: 1 !important;
    }

    /* Ensure all non-card dashboard headings/descriptions remain readable */
    .stApp:has(.dashboard-hero) .section-title,
    .stApp:has(.dashboard-hero) .section-title *,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h1,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h2,
    .stApp:has(.dashboard-hero) [data-testid="stMarkdownContainer"] h3 {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
    }
    .stApp:has(.dashboard-hero) .card-description,
    .stApp:has(.dashboard-hero) .card-description * {
        color: #C8D7ED !important;
        -webkit-text-fill-color: #C8D7ED !important;
    }


    /* REMOVE THE UNWANTED INNER WHITE METRIC PANEL.
       Keep the outer navy card and its blue outline. */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"],
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] > div,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] [data-testid="stMetricLabel"],
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] [data-testid="stMetricValue"] {
        background: transparent !important;
        background-color: transparent !important;
        border: 0 !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        outline: 0 !important;
    }

    /* Remove inset pseudo-elements that can look like a second border */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"]::before,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"]::after,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] > div::before,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] > div::after {
        content: none !important;
        display: none !important;
        border: 0 !important;
        box-shadow: none !important;
    }

    /* Keep metric text visible on the single navy card surface */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] *,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetric"] label {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        opacity: 1 !important;
    }


    /* Explicit outlined cards for Career Readiness and Career Progress Summary */
    .stApp:has(.dashboard-hero) .st-key-readiness_average_card,
    .stApp:has(.dashboard-hero) .st-key-readiness_strongest_card,
    .stApp:has(.dashboard-hero) .st-key-readiness_lowest_card,
    .stApp:has(.dashboard-hero) .st-key-readiness_change_card,
    .stApp:has(.dashboard-hero) .st-key-career_latest_card,
    .stApp:has(.dashboard-hero) .st-key-career_snapshots_card,
    .stApp:has(.dashboard-hero) .st-key-career_score_change_card {
        background: linear-gradient(145deg, rgba(25,43,83,.98), rgba(13,57,82,.98)) !important;
        border: 1.5px solid #3B82F6 !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 22px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.07) !important;
        padding: 14px !important;
        min-height: 118px !important;
    }

    .stApp:has(.dashboard-hero) .st-key-readiness_average_card *,
    .stApp:has(.dashboard-hero) .st-key-readiness_strongest_card *,
    .stApp:has(.dashboard-hero) .st-key-readiness_lowest_card *,
    .stApp:has(.dashboard-hero) .st-key-readiness_change_card *,
    .stApp:has(.dashboard-hero) .st-key-career_latest_card *,
    .stApp:has(.dashboard-hero) .st-key-career_snapshots_card *,
    .stApp:has(.dashboard-hero) .st-key-career_score_change_card * {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
        opacity: 1 !important;
    }

    .stApp:has(.dashboard-hero) .st-key-readiness_average_card [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) .st-key-readiness_strongest_card [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) .st-key-readiness_lowest_card [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) .st-key-readiness_change_card [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) .st-key-career_latest_card [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) .st-key-career_snapshots_card [data-testid="stCaptionContainer"],
    .stApp:has(.dashboard-hero) .st-key-career_score_change_card [data-testid="stCaptionContainer"] {
        color: #BBD0EA !important;
        -webkit-text-fill-color: #BBD0EA !important;
    }


    /* Single-layer Overall Score Change card: no nested white panel */
    .stApp:has(.dashboard-hero) .career-score-change-card {
        box-sizing: border-box !important;
        width: 100% !important;
        min-height: 118px !important;
        padding: 16px !important;
        border: 1.5px solid #3B82F6 !important;
        border-radius: 16px !important;
        background: linear-gradient(145deg, rgba(25,43,83,.98), rgba(13,57,82,.98)) !important;
        box-shadow: 0 8px 22px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.07) !important;
    }
    .stApp:has(.dashboard-hero) .career-score-change-label {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
        font-size: 14px !important;
        font-weight: 700 !important;
        margin-bottom: 14px !important;
    }
    .stApp:has(.dashboard-hero) .career-score-change-value {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 27px !important;
        line-height: 1.2 !important;
        font-weight: 800 !important;
        margin-bottom: 7px !important;
    }
    .stApp:has(.dashboard-hero) .career-score-change-caption {
        color: #BBD0EA !important;
        -webkit-text-fill-color: #BBD0EA !important;
        font-size: 11px !important;
    }


    /* OVERALL SCORE CHANGE: eliminate every nested/default white surface */
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"]:has(.career-score-change-card),
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"]:has(.career-score-change-card) > div,
    .stApp:has(.dashboard-hero) [data-testid="stVerticalBlock"]:has(> .career-score-change-card),
    .stApp:has(.dashboard-hero) .career-score-change-card,
    .stApp:has(.dashboard-hero) .career-score-change-card > div {
        background: linear-gradient(145deg, #192B53 0%, #0D3952 100%) !important;
        background-color: #192B53 !important;
        border: 0 !important;
        outline: 0 !important;
        box-shadow: none !important;
    }
    .stApp:has(.dashboard-hero) .career-score-change-card {
        box-sizing: border-box !important;
        width: 100% !important;
        min-height: 118px !important;
        padding: 16px !important;
        border: 1.5px solid #3B82F6 !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 22px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.07) !important;
    }

    /* CONTINUE YOUR JOURNEY: matching navy cards with a clear blue outer outline */
    .stApp:has(.dashboard-hero) .st-key-journey_assessment_card,
    .stApp:has(.dashboard-hero) .st-key-journey_career_card,
    .stApp:has(.dashboard-hero) .st-key-journey_skills_card,
    .stApp:has(.dashboard-hero) .st-key-journey_learning_card {
        box-sizing: border-box !important;
        min-height: 180px !important;
        height: 100% !important;
        padding: 16px !important;
        background: linear-gradient(145deg, #192B53 0%, #0D3952 100%) !important;
        background-color: #192B53 !important;
        border: 1.5px solid #3B82F6 !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 22px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.07) !important;
        overflow: visible !important;
    }
    .stApp:has(.dashboard-hero) .st-key-journey_assessment_card *,
    .stApp:has(.dashboard-hero) .st-key-journey_career_card *,
    .stApp:has(.dashboard-hero) .st-key-journey_skills_card *,
    .stApp:has(.dashboard-hero) .st-key-journey_learning_card * {
        color: #F8FAFC !important;
        -webkit-text-fill-color: #F8FAFC !important;
    }
    .stApp:has(.dashboard-hero) .st-key-journey_assessment_card .card-description,
    .stApp:has(.dashboard-hero) .st-key-journey_career_card .card-description,
    .stApp:has(.dashboard-hero) .st-key-journey_skills_card .card-description,
    .stApp:has(.dashboard-hero) .st-key-journey_learning_card .card-description {
        color: #C8D7ED !important;
        -webkit-text-fill-color: #C8D7ED !important;
    }


    /* FINAL STUDENT DASHBOARD OVERRIDES */
    .stApp:has(.dashboard-hero) .icon {
        background: linear-gradient(145deg, #263B70 0%, #123D59 100%) !important;
        border: 1px solid rgba(99,102,241,.75) !important;
        color: #F8FAFC !important;
        box-shadow: 0 5px 14px rgba(0,0,0,.22) !important;
    }
    .stApp:has(.dashboard-hero) .icon * { background: transparent !important; }
    .stApp:has(.dashboard-hero) .student-history-table-wrap {
        width: 100%; overflow-x: auto;
        border: 1px solid #6366F1; border-radius: 13px;
        background: linear-gradient(145deg, #17264A 0%, #103B56 100%);
        box-shadow: 0 8px 22px rgba(0,0,0,.20);
    }
    .stApp:has(.dashboard-hero) .student-history-table {
        width: 100%; border-collapse: separate; border-spacing: 0;
        background: transparent !important; color: #EAF2FF !important;
        font-size: 14px;
    }
    .stApp:has(.dashboard-hero) .student-history-table thead th {
        background: #263B70 !important; color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        text-align: left; font-weight: 700; padding: 13px 14px;
        border-bottom: 1px solid #536A9D; white-space: nowrap;
    }
    .stApp:has(.dashboard-hero) .student-history-table tbody td {
        background: rgba(23,38,74,.92) !important; color: #EAF2FF !important;
        -webkit-text-fill-color: #EAF2FF !important;
        padding: 12px 14px; border-bottom: 1px solid #30466F;
    }
    .stApp:has(.dashboard-hero) .student-history-table tbody tr:nth-child(even) td {
        background: rgba(30,49,91,.96) !important;
    }
    .stApp:has(.dashboard-hero) .student-history-table tbody tr:last-child td {
        border-bottom: 0;
    }
    .stApp:has(.dashboard-hero) .student-history-table tbody tr:hover td {
        background: rgba(49,70,125,.98) !important;
    }
</style>
    """,
    unsafe_allow_html=True
)

# =========================================================
# PASSWORD HASH
# =========================================================

def hash_password(password):
    """Hash new passwords with PBKDF2-HMAC-SHA256 and a unique salt."""
    salt = secrets.token_bytes(16)
    iterations = 260000
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password, stored_hash):
    """Verify new PBKDF2 hashes and legacy SHA-256 account hashes."""
    if not stored_hash:
        return False
    if stored_hash.startswith("pbkdf2_sha256$"):
        try:
            _, iterations_text, salt_hex, digest_hex = stored_hash.split("$")
            actual = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"),
                bytes.fromhex(salt_hex), int(iterations_text)
            )
            return secrets.compare_digest(actual, bytes.fromhex(digest_hex))
        except (ValueError, TypeError):
            return False
    legacy = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return secrets.compare_digest(legacy, stored_hash)


def is_strong_password(password):
    return bool(
        len(password) >= 12
        and re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"\d", password)
        and re.search(r"[^A-Za-z0-9]", password)
    )


def phone_is_valid(phone):
    return bool(re.fullmatch(r"[0-9]{10}", (phone or "").strip()))


def create_persistent_login(user_type, user_document):
    token = secrets.token_urlsafe(32)
    now = datetime.utcnow()
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    auth_sessions_collection.insert_one({
        "token_hash": token_hash,
        "user_type": user_type,
        "email": user_document.get("email", "").lower().strip(),
        "current_page": "dashboard" if user_type == "student" else "parent_dashboard",
        "created_at": now,
        "expires_at": now + timedelta(days=30)
    })
    cookies["skillpath_auth"] = token
    cookies.save()


def restore_persistent_login():
    if st.session_state.get("logged_in"):
        return
    token = cookies.get("skillpath_auth")
    if not token:
        return

    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    session_record = auth_sessions_collection.find_one({
        "token_hash": token_hash,
        "expires_at": {"$gt": datetime.utcnow()}
    })
    if not session_record:
        cookies["skillpath_auth"] = ""
        cookies.save()
        return

    if session_record.get("user_type") == "student":
        account = students_collection.find_one({"email": session_record["email"]})
        account_key, destination = "student", "dashboard"
    else:
        account = parents_collection.find_one({"email": session_record["email"]})
        account_key, destination = "parent", "parent_dashboard"

    if not account:
        auth_sessions_collection.delete_one({"token_hash": token_hash})
        cookies["skillpath_auth"] = ""
        cookies.save()
        return

    st.session_state["logged_in"] = True
    st.session_state["user_type"] = session_record["user_type"]
    st.session_state[account_key] = account

    # Restore the last page saved for this authenticated session.
    saved_page = session_record.get("current_page")
    allowed_pages = (
        {"dashboard", "assessment_intro", "assessment", "career",
         "skills", "learning", "progress"}
        if session_record["user_type"] == "student"
        else {"parent_dashboard", "parent_student", "parent_assessment",
              "parent_career", "parent_learning", "parent_progress"}
    )
    st.session_state["page"] = (
        saved_page if saved_page in allowed_pages else destination
    )




def clear_persistent_login():
    token = cookies.get("skillpath_auth")
    if token:
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        auth_sessions_collection.delete_one({"token_hash": token_hash})
    cookies["skillpath_auth"] = ""
    cookies.save()


# =========================================================
# EMAIL VALIDATION
# =========================================================

def is_valid_email(email):
    """
    Checks whether the entered value has a valid
    basic email format.

    Examples:
    example@gmail.com       -> Valid
    student@college.edu     -> Valid
    studentgmail.com        -> Invalid
    student@                -> Invalid
    student@gmail           -> Invalid
    """

    if not email:
        return False

    email = email.strip()

    pattern = (
        r"^[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+"
        r"\.[A-Za-z]{2,}$"
    )

    return bool(
        re.match(
            pattern,
            email
        )
    )


# =========================================================
# NAVIGATION
# =========================================================

def go_to(page):
    st.session_state["page"] = page

    # Persist the selected page against the authenticated browser session.
    # This allows a browser refresh to reopen the same page.
    token = cookies.get("skillpath_auth")
    if token and st.session_state.get("logged_in"):
        token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        auth_sessions_collection.update_one(
            {
                "token_hash": token_hash,
                "expires_at": {"$gt": datetime.utcnow()}
            },
            {"$set": {"current_page": page}}
        )

    st.rerun()


def logout():
    clear_persistent_login()
    st.session_state.clear()
    st.rerun()


def open_assessment_instructions():
    st.session_state["page"] = "assessment_intro"
    st.rerun()


# =========================================================
# MODULE LOADER
# =========================================================

def load_page_function(
    module_name,
    function_names
):

    try:
        module = importlib.import_module(
            module_name
        )
    except Exception:
        return None

    for function_name in function_names:

        function = getattr(
            module,
            function_name,
            None
        )

        if callable(function):
            return function

    return None


# =========================================================
# DATABASE HELPERS
# =========================================================

def load_latest_assessment(student_email):

    if not student_email:
        return None

    try:

        return assessments_collection.find_one(
            {
                "student_email":
                    student_email
            },
            sort=[
                (
                    "completed_at",
                    -1
                )
            ]
        )

    except Exception:

        return None


def load_assessment_history(student_email):

    if not student_email:
        return []

    try:

        return list(
            assessments_collection.find(
                {
                    "student_email":
                        student_email
                }
            ).sort(
                "completed_at",
                -1
            )
        )

    except Exception:

        return []


def load_career_results(student_email):

    if not student_email:
        return []

    try:

        return list(
            career_results_collection.find(
                {
                    "student_email":
                        student_email
                }
            ).sort(
                "created_at",
                -1
            )
        )

    except Exception:

        return []


def load_learning_resources(student_email):

    if not student_email:
        return []

    try:

        return list(
            learning_resources_collection.find(
                {
                    "student_email":
                        student_email
                }
            ).sort(
                "created_at",
                -1
            )
        )

    except Exception:

        return []


def load_progress_records(student_email):

    if not student_email:
        return []

    try:

        return list(
            progress_collection.find(
                {
                    "student_email":
                        student_email
                }
            ).sort(
                "_id",
                -1
            )
        )

    except Exception:
        return []


# =========================================================
# GENERAL HELPERS
# =========================================================

def first_value(
    document,
    keys,
    default="-"
):

    if not isinstance(
        document,
        dict
    ):
        return default

    for key in keys:

        if key in document:

            value = document.get(
                key
            )

            if (
                value is not None
                and value != ""
            ):
                return value

    return default


def format_date(value):

    if not value:
        return "-"

    if isinstance(
        value,
        datetime
    ):

        return value.strftime(
            "%d %b %Y, %I:%M %p"
        )

    return str(value)


def safe_percentage(value):

    try:

        value = float(value)

        if value <= 1:
            value *= 100

        return max(
            0,
            min(
                100,
                value
            )
        )

    except Exception:

        return 0


# =========================================================
# STUDENT SCORE
# =========================================================

def get_student_score(student_email):

    latest = load_latest_assessment(
        student_email
    )

    if not latest:

        return (
            {},
            {},
            0,
            0,
            None
        )

    scores = latest.get(
        "scores",
        {}
    )

    marks = latest.get(
        "skill_marks",
        {}
    )

    percentage = latest.get(
        "overall_score",
        latest.get(
            "overall_percentage",
            0
        )
    )

    overall_marks = latest.get(
        "overall_marks",
        latest.get(
            "obtained_marks",
            0
        )
    )

    return (
        scores,
        marks,
        safe_percentage(
            percentage
        ),
        overall_marks,
        latest
    )


# =========================================================
# STUDENT SIDEBAR
# =========================================================

def show_student_sidebar():

    student = st.session_state.get(
        "student",
        {}
    )

    name = student.get(
        "name",
        "Student"
    )

    with st.sidebar:

        html(
            """
            <div class="brand">

                <div class="brand-icon">
                    🎓
                </div>

                <div class="brand-name">
                    SkillPath AI
                </div>

                <div class="brand-subtitle">
                    Skill Assessment & Career Guidance
                </div>

            </div>
            """
        )

        st.divider()

        st.markdown(
            f"### 👋 {name}"
        )

        st.caption(
            student.get(
                "branch",
                "Student"
            )
        )

        st.divider()

        navigation = [

            (
                "🏠 Dashboard",
                "dashboard"
            ),

            (
                "📝 Skill Assessment",
                "assessment"
            ),

            (
                "🎯 Career Guidance",
                "career"
            ),

            (
                "📊 Skill Analysis",
                "skills"
            ),

            (
                "📚 Learning Plan",
                "learning"
            ),

            (
                "📈 Progress",
                "progress"
            ),

        ]

        for label, page in navigation:

            if st.button(
                label,
                key=f"student_nav_{page}",
                use_container_width=True,
                type="primary" if st.session_state.get("page") == page else "secondary"
            ):

                if page == "assessment":

                    open_assessment_instructions()

                else:

                    go_to(page)

        st.divider()

        if st.button(
            "🚪 Logout",
            key="student_logout",
            use_container_width=True
        ):

            logout()




# =========================================================
# PARENT SIDEBAR
# =========================================================

def show_parent_sidebar():

    parent = st.session_state.get(
        "parent",
        {}
    )

    parent_name = parent.get(
        "name",
        "Parent"
    )

    with st.sidebar:

        html(
            """
            <div class="brand">

                <div class="brand-icon">
                    🎓
                </div>

                <div class="brand-name">
                    SkillPath AI
                </div>

                <div class="brand-subtitle">
                    Parent Portal
                </div>

            </div>
            """
        )

        st.divider()

        st.markdown(
            f"### 👋 {parent_name}"
        )

        st.caption(
            "Parent Account"
        )

        st.divider()

        navigation = [

            (
                "🏠 Dashboard",
                "parent_dashboard"
            ),

            (
                "👨‍🎓 Student Profile",
                "parent_student"
            ),

            (
                "📊 Assessment",
                "parent_assessment"
            ),

            (
                "🎯 Career Guidance",
                "parent_career"
            ),

            (
                "📚 Learning Plan",
                "parent_learning"
            ),

            (
                "📈 Progress",
                "parent_progress"
            ),

        ]

        for label, page in navigation:

            if st.button(
                label,
                key=f"parent_nav_{page}",
                use_container_width=True,
                type="primary" if st.session_state.get("page") == page else "secondary"
            ):

                go_to(page)

        st.divider()

        if st.button(
            "🔄 Refresh Data",
            key="parent_refresh",
            use_container_width=True
        ):

            st.rerun()

        if st.button(
            "🚪 Logout",
            key="parent_logout",
            use_container_width=True
        ):

            logout()


# =========================================================
# SIDEBAR ROUTER
# =========================================================

def show_sidebar():

    if st.session_state.get(
        "user_type"
    ) == "parent":

        show_parent_sidebar()

    else:

        show_student_sidebar()


# =========================================================
# STUDENT DASHBOARD
# =========================================================

def student_dashboard():

    student = st.session_state.get(
        "student",
        {}
    )

    email = student.get(
        "email"
    )

    (
        scores,
        marks,
        percentage,
        overall_marks,
        latest
    ) = get_student_score(
        email
    )

    name = student.get(
        "name",
        "Student"
    )

    first_name = (
        name.split()[0]
        if name
        else "Student"
    )

    html(
        f"""
        <div class="dashboard-hero dashboard-hero-branded">
            <div class="dashboard-hero-copy">
                <div class="dashboard-title">
                    Welcome back, {html_lib.escape(str(first_name))} 👋
                </div>
                <div class="dashboard-subtitle">
                    Continue building your skills and discover
                    the career path that matches your strengths.
                </div>
            </div>
            <div class="dashboard-brand-logo" aria-label="SkillPath AI logo">
                <div class="dashboard-logo-chart"><span></span><span></span><span></span></div>
                <div class="dashboard-logo-cap">🎓</div>
            </div>
        </div>
        <style>
        /* Student Dashboard-only theme overrides. Parent Portal is not affected. */
        .stApp:has(.dashboard-hero) .dashboard-hero-branded {{
            display:flex; align-items:center; justify-content:space-between; gap:24px;
            min-height:124px; padding:28px 30px !important;
            background:linear-gradient(112deg,#24145F 0%,#263A91 58%,#07516B 100%) !important;
            border:1px solid rgba(167,139,250,.65) !important;
            box-shadow:0 18px 42px rgba(0,0,0,.24) !important;
        }}
        .stApp:has(.dashboard-hero) .dashboard-hero-copy {{ min-width:0; }}
        .stApp:has(.dashboard-hero) .dashboard-brand-logo {{
            flex:0 0 auto; display:flex; align-items:center; gap:12px;
            padding:10px 14px; border-radius:18px;
            background:rgba(8,19,52,.22); border:1px solid rgba(125,211,252,.28);
        }}
        .stApp:has(.dashboard-hero) .dashboard-logo-chart {{
            width:68px; height:54px; display:flex; align-items:flex-end; justify-content:center;
            gap:7px; padding:9px 10px; box-sizing:border-box;
            border:3px solid #22D3EE; border-radius:11px;
            background:rgba(30,64,175,.38); transform:skew(-8deg);
            box-shadow:0 0 18px rgba(34,211,238,.34);
        }}
        .stApp:has(.dashboard-hero) .dashboard-logo-chart span {{
            display:block; width:8px; border-radius:3px 3px 1px 1px;
            background:linear-gradient(180deg,#C084FC,#38BDF8);
        }}
        .stApp:has(.dashboard-hero) .dashboard-logo-chart span:nth-child(1){{height:13px}}
        .stApp:has(.dashboard-hero) .dashboard-logo-chart span:nth-child(2){{height:22px}}
        .stApp:has(.dashboard-hero) .dashboard-logo-chart span:nth-child(3){{height:30px}}
        .stApp:has(.dashboard-hero) .dashboard-logo-cap {{font-size:38px; filter:drop-shadow(0 4px 7px rgba(0,0,0,.28));}}
        /* All dashboard cards use the app's navy / indigo / cyan glass theme. */
        .stApp:has(.dashboard-hero) [data-testid="stMetric"],
        .stApp:has(.dashboard-hero) [data-testid="stVerticalBlockBorderWrapper"],
        .stApp:has(.dashboard-hero) .student-skill-card,
        .stApp:has(.dashboard-hero) .sp-profile-panel,
        .stApp:has(.dashboard-hero) .sp-performance-panel,
        .stApp:has(.dashboard-hero) .st-key-readiness_average_card,
        .stApp:has(.dashboard-hero) .st-key-readiness_strongest_card,
        .stApp:has(.dashboard-hero) .st-key-readiness_lowest_card,
        .stApp:has(.dashboard-hero) .st-key-readiness_change_card {{
            background:linear-gradient(145deg,rgba(25,39,82,.98),rgba(12,54,78,.98)) !important;
            background-color:#17264A !important;
            border:1.4px solid rgba(99,102,241,.82) !important;
            border-radius:17px !important;
            box-shadow:0 10px 26px rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.06) !important;
        }}
        .stApp:has(.dashboard-hero) .sp-profile-panel,
        .stApp:has(.dashboard-hero) .sp-performance-panel {{ border-color:rgba(139,92,246,.8) !important; }}
        .stApp:has(.dashboard-hero) .sp-panel-heading,
        .stApp:has(.dashboard-hero) .sp-profile-name,
        .stApp:has(.dashboard-hero) .sp-profile-detail,
        .stApp:has(.dashboard-hero) .sp-profile-foot,
        .stApp:has(.dashboard-hero) .sp-performance-subtitle,
        .stApp:has(.dashboard-hero) .sp-score-caption {{ color:#E6EEFF !important; }}
        .stApp:has(.dashboard-hero) .student-skill-name,
        .stApp:has(.dashboard-hero) .student-skill-score,
        .stApp:has(.dashboard-hero) .student-skill-bottom {{ color:#F8FAFC !important; }}
        .stApp:has(.dashboard-hero) .student-skill-track {{ background:#344A7D !important; }}
        /* Chart container and chart canvas match the dark theme. */
        .stApp:has(.dashboard-hero) [data-testid="stVegaLiteChart"],
        .stApp:has(.dashboard-hero) [data-testid="stVegaLiteChart"] > div,
        .stApp:has(.dashboard-hero) [data-testid="stVegaLiteChart"] canvas,
        .stApp:has(.dashboard-hero) [data-testid="stVegaLiteChart"] svg {{
            background:transparent !important;
        }}
        /* Assessment history table: dark glass surface and high-contrast text. */
        .stApp:has(.dashboard-hero) [data-testid="stDataFrame"],
        .stApp:has(.dashboard-hero) [data-testid="stTable"] {{
            background:linear-gradient(145deg,#17264A,#103B56) !important;
            border:1px solid #6366F1 !important; border-radius:13px !important;
            overflow:hidden !important;
        }}
        .stApp:has(.dashboard-hero) [data-testid="stDataFrame"] * {{
            color:#EAF2FF !important;
        }}
        /* Bottom journey buttons use the same purple-to-cyan app gradient. */
        .stApp:has(.dashboard-hero) [data-testid="stButton"] button {{
            background:linear-gradient(100deg,#5145E5 0%,#0789A8 100%) !important;
            color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important;
            border:1px solid rgba(103,232,249,.65) !important;
            border-radius:11px !important; font-weight:750 !important;
            box-shadow:0 6px 16px rgba(3,12,36,.25) !important;
        }}
        .stApp:has(.dashboard-hero) [data-testid="stButton"] button * {{
            color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important;
        }}
        .stApp:has(.dashboard-hero) [data-testid="stButton"] button:hover {{
            background:linear-gradient(100deg,#6257F2 0%,#06A4C4 100%) !important;
            border-color:#67E8F9 !important; transform:translateY(-1px);
        }}
        /* FINAL STUDENT DASHBOARD POLISH: themed icons and clean KPI cards. */
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] {{
            background:linear-gradient(135deg,#1B2B59 0%,#123B59 100%) !important;
            background-color:#17264A !important;
            border:0 !important;
            outline:0 !important;
            box-shadow:0 9px 24px rgba(0,0,0,.20) !important;
            border-radius:16px !important;
        }}
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] > div,
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricLabel"],
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"],
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] label {{
            background:transparent !important;
            border:0 !important;
            outline:0 !important;
            box-shadow:none !important;
        }}
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] label,
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] label *,
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricLabel"],
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricLabel"] *,
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"],
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] [data-testid="stMetricValue"] * {{
            color:#F1F5FF !important;
            -webkit-text-fill-color:#F1F5FF !important;
        }}
        /* Replace pale/white icon tiles throughout the Student Dashboard. */
        .stApp:has(.dashboard-hero) .icon,
        .stApp:has(.dashboard-hero) .sp-heading-icon,
        .stApp:has(.dashboard-hero) .student-skill-icon {{
            background:linear-gradient(145deg,#303B91 0%,#07516B 100%) !important;
            border:1px solid rgba(103,232,249,.48) !important;
            color:#DDF7FF !important;
            box-shadow:0 5px 14px rgba(3,12,36,.24),0 0 12px rgba(99,102,241,.16) !important;
        }}
        .stApp:has(.dashboard-hero) .icon {{
            border-radius:13px !important;
        }}
        .stApp:has(.dashboard-hero) .sp-heading-icon {{
            border-radius:11px !important;
        }}
        .stApp:has(.dashboard-hero) .student-skill-icon {{
            border-radius:12px !important;
        }}
        .stApp:has(.dashboard-hero) .dashboard-logo-cap {{
            color:#E0F2FE !important;
            filter:drop-shadow(0 3px 8px rgba(34,211,238,.32)) !important;
        }}
        /* Remove any nested/inner outline on the four top overview cards. */
        .stApp:has(.dashboard-hero) [data-testid="stMetric"] * {{
            outline:none !important;
        }}

        @media(max-width:700px){{
            .stApp:has(.dashboard-hero) .dashboard-hero-branded{{align-items:flex-start;padding:22px !important}}
            .stApp:has(.dashboard-hero) .dashboard-brand-logo{{gap:6px;padding:7px}}
            .stApp:has(.dashboard-hero) .dashboard-logo-chart{{width:48px;height:42px}}
            .stApp:has(.dashboard-hero) .dashboard-logo-cap{{font-size:27px}}
        }}
        </style>
        """
    )

    # STUDENT OVERVIEW CARDS

    st.markdown(
        """
        <div class="section-title" style="margin-top: 10px;">
            Your Learning Overview
        </div>
        """,
        unsafe_allow_html=True
    )

    summary1, summary2, summary3, summary4 = st.columns(4)

    skills_list = [
        "Python",
        "SQL",
        "DSA",
        "Machine Learning",
        "Problem Solving"
    ]

    skills_assessed = sum(
        1 for skill in skills_list
        if skill in scores or skill in marks
    ) if latest else 0

    with summary1:
        st.metric(
            "🎯 Assessment Score",
            f"{percentage:.0f}%" if latest else "--"
        )

    with summary2:
        st.metric(
            "📚 Skills Assessed",
            f"{skills_assessed}/5" if latest else "0/5"
        )

    with summary3:
        st.metric(
            "📝 Marks Obtained",
            f"{int(overall_marks)}/20" if latest else "--"
        )

    with summary4:
        st.metric(
            "🚀 Assessment Status",
            "Completed" if latest else "Not Started"
        )


    # Premium profile and assessment performance panels
    col1, col2 = st.columns(
        [1, 1.2],
        gap="large"
    )

    initials = "".join(
        part[0] for part in str(name).split()[:2] if part
    ).upper() or "S"

    profile_email = student.get("email", "-")
    profile_branch = student.get("branch", "-")
    profile_semester = student.get("semester", "-")
    display_percentage = percentage if latest else 0
    performance_label = f"{percentage:.0f}%" if latest else "--"
    performance_marks = (
        f"{int(overall_marks)} / 20 marks"
        if latest
        else "Complete the assessment to see your score."
    )

    with col1:
        html(
            f"""
            <div class="sp-profile-panel">
                <div class="sp-panel-heading">
                    <span class="sp-heading-icon">👤</span>
                    <span>My Profile</span>
                </div>
                <div class="sp-profile-content">
                    <div class="sp-avatar">{initials}</div>
                    <div class="sp-profile-copy">
                        <div class="sp-profile-name">{name}</div>
                        <div class="sp-profile-detail">✉️ {profile_email}</div>
                        <div class="sp-profile-detail">🎓 {profile_branch}</div>
                        <div class="sp-profile-detail">📅 Semester {profile_semester}</div>
                    </div>
                </div>
                <div class="sp-profile-foot">Your learning journey starts here</div>
            </div>
            """
        )

    with col2:
        html(
            f"""
            <div class="sp-performance-panel">
                <div class="sp-panel-heading">
                    <span class="sp-heading-icon">📈</span>
                    <span>Your Assessment Performance</span>
                </div>
                <div class="sp-performance-subtitle">
                    Your latest skill assessment result.
                </div>
                <div class="sp-performance-content">
                    <div class="sp-performance-score">
                        <div class="sp-big-score">{performance_label}</div>
                        <div class="sp-score-caption">{performance_marks}</div>
                        <div class="sp-score-status">
                            {"Assessment completed" if latest else "Assessment pending"}
                        </div>
                    </div>
                    <div class="sp-ring-wrap">
                        <div class="sp-progress-ring"
                             style="--progress: {display_percentage:.1f}%;">
                            <div class="sp-ring-inner">
                                <span>{performance_label}</span>
                                <small> SCORE</small>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            """
        )


    # STUDENT SKILL CARDS

    html(
        """
        <div class="section-title">
            Your Skills & Progress
        </div>
        <div class="card-description">
            Track your current performance across five core technical skills.
        </div>
        """
    )

    skills = [
        ("Python", "🐍"),
        ("SQL", "🗄️"),
        ("DSA", "🧩"),
        ("Machine Learning", "🤖"),
        ("Problem Solving", "💡")
    ]

    skill_columns = st.columns(3, gap="medium")

    for index, (skill, emoji) in enumerate(skills):

        with skill_columns[index % 3]:

            value = safe_percentage(
                scores.get(skill, 0)
            )

            skill_mark = int(
                marks.get(skill, 0) or 0
            )

            if not latest:
                level = "Not assessed"
                bar_color = "#94a3b8"
            elif value < 40:
                level = "Needs practice"
                bar_color = "#f59e0b"
            elif value < 70:
                level = "Developing"
                bar_color = "#6366f1"
            else:
                level = "Strong"
                bar_color = "#10b981"

            html(
                f"""
                <div class="student-skill-card">

                    <div class="student-skill-top">
                        <div class="student-skill-icon">
                            {emoji}
                        </div>

                        <div class="student-skill-name">
                            {skill}
                        </div>
                    </div>

                    <div class="student-skill-score">
                        {f"{value:.0f}%" if latest else "--"}
                    </div>

                    <div class="student-skill-track">
                        <div class="student-skill-fill"
                             style="width: {value if latest else 0}%;
                                    background: {bar_color};">
                        </div>
                    </div>

                    <div class="student-skill-bottom">
                        <span>{level}</span>
                        <span>{skill_mark}/4 marks</span>
                    </div>

                </div>
                """
            )


    # CAREER READINESS SUMMARY

    html(
        """
        <div class="section-title">
            🎯 Your Career Readiness
        </div>
        <div class="card-description">
            Understand your current strengths and choose your next learning goal.
        </div>
        """
    )

    assessed_values = {
        skill: safe_percentage(scores.get(skill, 0))
        for skill, emoji in skills
    }

    average_skill_score = (
        sum(assessed_values.values()) / len(assessed_values)
        if latest and assessed_values
        else 0
    )

    strongest_skill = max(
        assessed_values,
        key=assessed_values.get
    )

    weakest_skill = min(
        assessed_values,
        key=assessed_values.get
    )


    # Career snapshot data is also used by the readiness summary and chart.
    saved_career_results = load_career_results(email)
    latest_career_result = saved_career_results[0] if saved_career_results else None
    career_history = (
        latest_career_result.get("career_history", [])
        if latest_career_result else []
    )

    overall_score_change = None
    if len(career_history) >= 2:
        try:
            previous_overall = float(career_history[-2].get("overall_score", 0))
            latest_overall = float(career_history[-1].get("overall_score", 0))
            overall_score_change = latest_overall - previous_overall
        except (TypeError, ValueError):
            overall_score_change = None

    readiness1, readiness2, readiness3, readiness4 = st.columns(4, gap="medium")

    with readiness1:
        with st.container(border=True, key="readiness_average_card"):
            st.markdown("**📊 Average Skill Score**")
            st.markdown(f"## {average_skill_score:.0f}%" if latest else "## --")
            st.caption("Across five technical skills")

    with readiness2:
        with st.container(border=True, key="readiness_strongest_card"):
            st.markdown("**🏆 Strongest Skill**")
            st.markdown(f"## {strongest_skill}" if latest else "## Not assessed")
            st.caption(
                f"{assessed_values[strongest_skill]:.0f}% score"
                if latest else "Complete your assessment first"
            )

    with readiness3:
        with st.container(border=True, key="readiness_lowest_card"):
            st.markdown("**💡 Lowest Scoring Skill**")
            st.markdown(f"## {weakest_skill}" if latest else "## Not assessed")
            st.caption(
                f"{assessed_values[weakest_skill]:.0f}% score"
                if latest else "Complete your assessment first"
            )

    with readiness4:
        with st.container(border=True, key="readiness_change_card"):
            st.markdown("**📈 Overall Score Change**")
            st.markdown(
                f"## {overall_score_change:+.1f} points"
                if overall_score_change is not None else "## --"
            )
            st.caption(
                "Compared with the previous saved snapshot"
                if overall_score_change is not None
                else "Save another career snapshot to compare progress"
            )

    if latest:
        st.caption(
            f"Suggested next step: practise {weakest_skill}, your lowest-scoring skill, "
            "and take another assessment to track your progress."
        )
    else:
        st.info("Complete your first skill assessment to see your career readiness summary.")

    # SKILL PROGRESS OVER TIME
    st.markdown("## 📈 Skill Progress Over Time")

    if len(career_history) >= 2:
        skill_names = [
            "Python", "SQL", "DSA", "Machine Learning", "Problem Solving"
        ]
        chart_rows = []
        for snapshot_number, snapshot in enumerate(career_history, start=1):
            snapshot_scores = snapshot.get("student_scores", {}) or {}
            saved_at = snapshot.get("saved_at")
            date_label = (
                saved_at.strftime("%d %b %Y")
                if hasattr(saved_at, "strftime")
                else f"Snapshot {snapshot_number}"
            )
            row = {"Snapshot": f"{snapshot_number}. {date_label}"}
            has_any_score = False
            for skill_name in skill_names:
                try:
                    row[skill_name] = float(snapshot_scores[skill_name])
                    has_any_score = True
                except (KeyError, TypeError, ValueError):
                    row[skill_name] = None
            if has_any_score:
                chart_rows.append(row)

        if len(chart_rows) >= 2:
            import pandas as pd
            import altair as alt

            chart_df = pd.DataFrame(chart_rows)
            chart_long_df = chart_df.melt(
                id_vars="Snapshot",
                value_vars=skill_names,
                var_name="Skill",
                value_name="Score"
            ).dropna(subset=["Score"])
            progress_chart = (
                alt.Chart(chart_long_df)
                .mark_line(point=True)
                .encode(
                    x=alt.X(
                        "Snapshot:N",
                        title="Saved assessment snapshot",
                        sort=list(chart_df["Snapshot"])
                    ),
                    y=alt.Y(
                        "Score:Q",
                        title="Assessment Score (%)",
                        scale=alt.Scale(domain=[0, 100])
                    ),
                    color=alt.Color("Skill:N", title="Skill"),
                    tooltip=[
                        alt.Tooltip("Snapshot:N", title="Snapshot"),
                        alt.Tooltip("Skill:N", title="Skill"),
                        alt.Tooltip("Score:Q", title="Score", format=".1f")
                    ]
                )
                .properties(height=360)
                .configure(
                    background="#101D3B",
                    padding={"left": 12, "right": 18, "top": 12, "bottom": 8}
                )
                .configure_view(
                    stroke="#334A78",
                    strokeWidth=1
                )
                .configure_axis(
                    labelColor="#DCE8FA",
                    titleColor="#C7D7F2",
                    gridColor="#33466F",
                    domainColor="#52658F",
                    tickColor="#52658F"
                )
                .configure_legend(
                    labelColor="#EAF2FF",
                    titleColor="#EAF2FF"
                )
            )
            st.altair_chart(progress_chart, use_container_width=True)
            st.caption(
                "Each point represents a saved career-analysis snapshot. "
                "Only changed assessment scores or recommendations are included."
            )
        else:
            st.info("There is not enough valid skill-score history to draw the progress chart yet.")
    else:
        st.info("Your skill progress chart will appear after at least two career-analysis snapshots have been saved.")

    # LATEST FIVE ASSESSMENTS
    st.markdown("## 📝 Latest 5 Assessment History")
    assessment_history = load_assessment_history(email)

    if assessment_history:
        import pandas as pd

        latest_five = assessment_history[:5]
        history_rows = []
        total_records = len(assessment_history)
        for index, record in enumerate(latest_five):
            completed_at = record.get("completed_at")
            date_text = (
                completed_at.strftime("%d %b %Y, %I:%M %p")
                if hasattr(completed_at, "strftime")
                else "Date unavailable"
            )
            try:
                score_text = f"{float(record.get('overall_score', 0)):.1f}%"
            except (TypeError, ValueError):
                score_text = "N/A"
            marks_value = record.get(
                "obtained_marks",
                record.get("overall_marks", "N/A")
            )
            history_rows.append({
                "Attempt": total_records - index,
                "Completed": date_text,
                "Assessment Score": score_text,
                "Marks": marks_value
            })

        # HTML table ensures the dark project theme applies to every cell.
        table_rows_html = "".join(
            f"""
            <tr>
                <td>{row['Attempt']}</td>
                <td>{row['Completed']}</td>
                <td>{row['Assessment Score']}</td>
                <td>{row['Marks']}</td>
            </tr>
            """
            for row in history_rows
        )
        st.markdown(
            f"""
            <div class="student-history-table-wrap">
                <table class="student-history-table">
                    <thead><tr><th>Attempt</th><th>Completed</th>
                    <th>Assessment Score</th><th>Marks</th></tr></thead>
                    <tbody>{table_rows_html}</tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:
        st.info("No completed assessments were found yet. Complete your first skill assessment to start building your history.")

    # QUICK ACTIONS

    html(
        """
        <div class="section-title">
            Continue Your Journey
        </div>
        <div class="card-description">
            Pick your next step toward your career goals.
        </div>
        """
    )

    action1, action2, action3, action4 = st.columns(4, gap="medium")

    with action1:
        with st.container(border=True, key="journey_assessment_card"):
            html("""
                <div class="icon">📝</div>
                <div class="card-title">Skill Assessment</div>
                <div class="card-description">
                    Test your technical knowledge and update your scores.
                </div>
            """)

            if st.button("Start Assessment →", key="student_quick_assessment", use_container_width=True):
                open_assessment_instructions()


    with action2:
        with st.container(border=True, key="journey_career_card"):
            html("""
                <div class="icon">🎯</div>
                <div class="card-title">Career Guidance</div>
                <div class="card-description">
                    Explore career options that match your skills.
                </div>
            """)

            if st.button("Explore Careers →", key="student_quick_career", use_container_width=True):
                go_to("career")


    with action3:
        with st.container(border=True, key="journey_skills_card"):
            html("""
                <div class="icon">📊</div>
                <div class="card-title">Skill Analysis</div>
                <div class="card-description">
                    Review your strengths and skills to improve.
                </div>
            """)

            if st.button("View Skills →", key="student_quick_skills", use_container_width=True):
                go_to("skills")

    with action4:
        with st.container(border=True, key="journey_learning_card"):
            html("""
                <div class="icon">📚</div>
                <div class="card-title">Learning Plan</div>
                <div class="card-description">
                    Find learning resources for your career goals.
                </div>
            """)

            if st.button("Open Plan →", key="student_quick_plan", use_container_width=True):
                go_to("learning")





# =========================================================
# PARENT HERO
# =========================================================

def parent_hero(
    title,
    subtitle
):

    html(
        f"""
        <div class="parent-hero">

            <div class="parent-title">
                {title}
            </div>

            <div class="parent-subtitle">
                {subtitle}
            </div>

        </div>
        """
    )


# =========================================================
# GET CONNECTED STUDENT
# =========================================================

def get_connected_student():

    parent = st.session_state.get(
        "parent",
        {}
    )

    student_email = parent.get(
        "student_email",
        ""
    )

    if not student_email:
        return None

    try:

        return students_collection.find_one(
            {
                "email":
                    student_email.lower().strip()
            }
        )

    except Exception:

        return None



# =========================================================
# PARENT STUDENT PROFILE — MATCHING REFERENCE DESIGN
# =========================================================

def parent_student_profile():

    student = get_connected_student()

    # Scope every visual override to this page only. Other parent and
    # student modules retain their existing appearance and behaviour.
    st.html("""
    <style>
      .sp-profile-hero {
        padding: 22px 30px;
        border: 1px solid rgba(129,140,248,.48);
        border-radius: 19px;
        background: linear-gradient(105deg,#111b3b 0%,#292c91 48%,#0796b4 100%);
        box-shadow: 0 12px 30px rgba(0,0,0,.20);
        margin-bottom: 18px;
      }
      .sp-profile-hero h1 {
        color: #fff !important; font-size: 29px; font-weight: 800;
        letter-spacing: -.6px; margin: 0 0 5px 0; line-height: 1.25;
      }
      .sp-profile-hero p {
        color: #e4edff !important; margin: 0; font-size: 13px;
      }
      .sp-profile-identity {
        display:flex; align-items:center; gap:22px; flex-wrap:wrap;
        padding:18px 28px; margin-bottom:18px; border-radius:19px;
        color:#fff; background:linear-gradient(105deg,#5630cf 0%,#414be0 52%,#079eb7 100%);
        box-shadow:0 12px 28px rgba(0,0,0,.18);
      }
      .sp-profile-avatar {
        width:96px; height:96px; flex:0 0 96px; display:flex;
        align-items:center; justify-content:center; border-radius:50%;
        background:linear-gradient(135deg,#a855f7,#0ea5e9);
        border:1px solid rgba(255,255,255,.25); color:#fff;
        font-size:34px; font-weight:800;
      }
      .sp-profile-identity-main {
        flex:1; min-width:220px; border-left:2px solid rgba(255,255,255,.72);
        padding-left:28px;
      }
      .sp-profile-identity-main h2 {
        color:#fff !important; margin:0 0 7px 0; font-size:27px; font-weight:800;
      }
      .sp-profile-identity-main p {
        color:#f4f7ff !important; margin:4px 0; font-size:14px;
      }
      .sp-profile-connected {
        min-width:230px; text-align:center; padding:11px 17px;
        border-radius:999px; background:rgba(5,150,105,.82);
        border:1px solid #5eead4; color:#fff; font-weight:800;
        box-shadow:0 0 14px rgba(45,212,191,.25);
      }
      .sp-profile-section {
        color:#f8fbff; font-size:21px; font-weight:800;
        margin:12px 0 2px 0; letter-spacing:-.25px;
      }
      .sp-profile-subtitle {
        color:#c5d4ed; font-size:12px; margin:0 0 12px 0;
      }
      .sp-profile-summary {
        height:82px; display:flex; align-items:center; gap:14px;
        padding:12px 17px; border-radius:16px;
        background:linear-gradient(145deg,#1b2d57,#1b3151);
        border:1px solid #435d9c; box-shadow:0 7px 18px rgba(0,0,0,.14);
      }
      .sp-profile-summary-icon {
        width:50px; height:50px; flex:0 0 50px; display:flex;
        align-items:center; justify-content:center; border-radius:12px;
        background:linear-gradient(145deg,#5b43c9,#087fae); font-size:25px;
      }
      .sp-profile-summary-label {
        color:#bcd7ff; font-size:12px; font-weight:700; margin-bottom:5px;
      }
      .sp-profile-summary-value {
        color:#fff; font-size:16px; font-weight:800; line-height:1.25;
      }
      .sp-profile-info-card {
        min-height:168px; padding:14px 18px; border-radius:17px;
        background:linear-gradient(145deg,#192b53,#20285b);
        border:1px solid #485fa0; box-shadow:0 8px 20px rgba(0,0,0,.16);
      }
      .sp-profile-info-title {
        color:#fff; font-size:17px; font-weight:800; margin-bottom:10px;
      }
      .sp-profile-info-row {
        display:grid; grid-template-columns: minmax(125px, 36%) 1fr;
        gap:10px; padding:8px 2px; border-bottom:1px solid rgba(148,163,184,.27);
        font-size:13px;
      }
      .sp-profile-info-row:last-child { border-bottom:0; }
      .sp-profile-info-label {
        color:#b9d7ff; font-weight:700;
      }
      .sp-profile-info-value {
        color:#fff; font-weight:500; overflow-wrap:anywhere;
      }
      .sp-profile-connection {
        display:flex; align-items:center; gap:20px; flex-wrap:wrap;
        padding:12px 20px; margin-top:14px; border-radius:16px;
        background:linear-gradient(100deg,#0d344d,#075064);
        border:1px solid #08c6c5; color:#fff;
      }
      .sp-profile-connection-title {
        min-width:205px; padding-right:20px; border-right:1px solid #9bd9e7;
        font-size:15px; font-weight:800;
      }
      .sp-profile-status {
        padding:8px 15px; border-radius:999px; background:rgba(5,150,105,.28);
        border:1px solid rgba(16,185,129,.7); color:#4ade80; font-weight:800;
        font-size:13px;
      }
      .sp-profile-connection-note {
        color:#e5f5ff; font-size:12px;
      }
      .sp-profile-about {
        display:flex; align-items:center; gap:14px; flex-wrap:wrap;
        padding:12px 18px; margin-top:12px; border-radius:15px;
        background:linear-gradient(100deg,#234c91,#155a8b);
        color:#f3f8ff; font-size:12px;
      }
      .sp-profile-about strong {
        font-size:14px; white-space:nowrap; padding-right:15px;
        border-right:1px solid rgba(255,255,255,.65);
      }
      /* Theme the Student Profile back buttons without affecting other pages. */
      .st-key-parent_profile_back_dashboard button,
      .st-key-parent_profile_missing_back button {
        background:linear-gradient(100deg,#5145e5 0%,#087fae 100%) !important;
        color:#ffffff !important;
        border:1px solid rgba(64,211,235,.75) !important;
        border-radius:12px !important;
        font-weight:800 !important;
        box-shadow:0 7px 18px rgba(5,150,190,.22) !important;
        transition:all .18s ease-in-out;
      }
      .st-key-parent_profile_back_dashboard button:hover,
      .st-key-parent_profile_missing_back button:hover {
        background:linear-gradient(100deg,#6658f3 0%,#0798c2 100%) !important;
        color:#ffffff !important;
        border-color:#75e7f4 !important;
        box-shadow:0 0 0 2px rgba(34,211,238,.15),0 9px 22px rgba(5,150,190,.30) !important;
      }
      .st-key-parent_profile_back_dashboard button p,
      .st-key-parent_profile_missing_back button p {
        color:#ffffff !important;
        font-weight:800 !important;
      }
      @media (max-width: 800px) {
        .sp-profile-identity-main {
          border-left:0; padding-left:0;
        }
        .sp-profile-connected { width:100%; }
        .sp-profile-connection-title {
          border-right:0; padding-right:0;
        }
      }
    </style>
    """)

    if not student:
        st.warning(
            "The connected student account could not be found. "
            "Please check the Parent Dashboard."
        )
        if st.button(
            "← Back to Parent Dashboard",
            key="parent_profile_missing_back",
            use_container_width=True
        ):
            go_to("parent_dashboard")
        return

    student_name = str(student.get("name") or "Student")
    student_email = str(student.get("email") or "Not provided")
    student_phone = str(student.get("phone") or "Not provided")
    student_branch = str(student.get("branch") or "Not provided")
    student_semester = student.get("semester")

    semester_display = (
        f"Semester {student_semester}"
        if student_semester not in (None, "")
        else "Not provided"
    )

    # Escape database values before inserting them into HTML.
    name_html = html_lib.escape(student_name)
    email_html = html_lib.escape(student_email)
    phone_html = html_lib.escape(student_phone)
    branch_html = html_lib.escape(student_branch)
    semester_html = html_lib.escape(semester_display)
    initials = "".join(part[0] for part in student_name.split()[:2]).upper() or "ST"
    initials_html = html_lib.escape(initials)

    st.html(f"""
      <section class="sp-profile-hero">
        <h1>🎓 Student Profile</h1>
        <p>A complete view of your student's academic information and account details.</p>
      </section>
      <section class="sp-profile-identity">
        <div class="sp-profile-avatar">{initials_html}</div>
        <div class="sp-profile-identity-main">
          <h2>{name_html}</h2>
          <p>🎓 &nbsp; {branch_html}</p>
          <p>▦ &nbsp; {semester_html}</p>
        </div>
        <div class="sp-profile-connected">✓ &nbsp; Student account connected</div>
      </section>
      <div class="sp-profile-section">📋 &nbsp; Profile Overview</div>
      <div class="sp-profile-subtitle">A quick overview of the student's registered details.</div>
    """)

    summary_columns = st.columns(3, gap="medium")
    summary_items = [
        ("👤", "Student Name", name_html),
        ("🎓", "Academic Branch", branch_html),
        ("📚", "Current Semester", semester_html),
    ]
    for column, (icon, label, value) in zip(summary_columns, summary_items):
        with column:
            st.html(f"""
              <div class="sp-profile-summary">
                <div class="sp-profile-summary-icon">{icon}</div>
                <div>
                  <div class="sp-profile-summary-label">{label}</div>
                  <div class="sp-profile-summary-value">{value}</div>
                </div>
              </div>
            """)

    st.html("""
      <div class="sp-profile-section">📁 &nbsp; Student Information</div>
      <div class="sp-profile-subtitle">Detailed information from the student's account.</div>
    """)

    personal_column, academic_column = st.columns([1, 1.08], gap="medium")
    with personal_column:
        st.html(f"""
          <div class="sp-profile-info-card">
            <div class="sp-profile-info-title">👤 &nbsp; Personal Information</div>
            <div class="sp-profile-info-row"><span class="sp-profile-info-label">Full Name</span><span class="sp-profile-info-value">{name_html}</span></div>
            <div class="sp-profile-info-row"><span class="sp-profile-info-label">Email Address</span><span class="sp-profile-info-value">{email_html}</span></div>
            <div class="sp-profile-info-row"><span class="sp-profile-info-label">Phone Number</span><span class="sp-profile-info-value">{phone_html}</span></div>
          </div>
        """)
    with academic_column:
        st.html(f"""
          <div class="sp-profile-info-card">
            <div class="sp-profile-info-title">🎓 &nbsp; Academic Information</div>
            <div class="sp-profile-info-row"><span class="sp-profile-info-label">Branch / Course</span><span class="sp-profile-info-value">{branch_html}</span></div>
            <div class="sp-profile-info-row"><span class="sp-profile-info-label">Semester</span><span class="sp-profile-info-value">{semester_html}</span></div>
          </div>
        """)

    st.html("""
      <div class="sp-profile-connection">
        <div class="sp-profile-connection-title">🔗 &nbsp; Account Connection</div>
        <div class="sp-profile-status">🟢 &nbsp; Student account connected</div>
        <div class="sp-profile-connection-note">Student information is loaded from the connected account.</div>
      </div>
      <div class="sp-profile-about">
        <strong>ℹ️ &nbsp; About This Profile</strong>
        <span>This page displays the student details currently stored in the connected account. To update any information, use the appropriate student account settings if available.</span>
      </div>
    """)

    st.write("")
    if st.button(
        "↶  Back to Parent Dashboard",
        key="parent_profile_back_dashboard",
        use_container_width=True
    ):
        go_to("parent_dashboard")



# =========================================================
# PARENT ASSESSMENT — REDESIGNED UI
# =========================================================

def parent_assessment_page():
    """Parent Portal assessment page; all visual styles are locally scoped."""
    # Apply the dark gradient only while the Parent Portal Assessment page is rendered.
    # The :has() page marker prevents this background from affecting other modules.
    st.markdown(
        """
        <style>
        html:has(.st-key-parent_assessment_page),
        body:has(.st-key-parent_assessment_page),
        .stApp:has(.st-key-parent_assessment_page),
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stAppViewContainer"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMain"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMainBlockContainer"] {
            background-color: #07152F !important;
            background-image:
                radial-gradient(circle at 8% 8%, rgba(79, 70, 229, .32) 0, transparent 36%),
                radial-gradient(circle at 92% 18%, rgba(6, 182, 212, .25) 0, transparent 34%),
                linear-gradient(135deg, #081426 0%, #111B3A 52%, #082B3B 100%) !important;
            background-attachment: fixed !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stHeader"] {
            background: rgba(7, 21, 47, .92) !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMainBlockContainer"] {
            background-color: transparent !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    parent = st.session_state.get("parent", {})
    student_email = parent.get("student_email")

    # Keep every style inside this uniquely keyed page container.
    with st.container(key="parent_assessment_page"):
        st.markdown("""
        <style>
        .st-key-parent_assessment_page {
            color: #f4f7ff;
        }
        .st-key-parent_assessment_page .assessment-hero {
            background: linear-gradient(112deg, #17244c 0%, #293bc0 52%, #087f9c 100%);
            border: 1px solid rgba(107, 220, 255, .42);
            border-radius: 22px;
            padding: 28px 32px;
            margin: 2px 0 24px;
            box-shadow: 0 12px 32px rgba(0,0,0,.18);
        }
        .st-key-parent_assessment_page .assessment-eyebrow {
            color: #8ff5ff; font-size: 11px; font-weight: 800;
            letter-spacing: 2px; margin-bottom: 8px;
        }
        .st-key-parent_assessment_page .assessment-hero h1 {
            color: #fff; font-size: clamp(26px, 3vw, 36px);
            font-weight: 800; margin: 0 0 8px;
        }
        .st-key-parent_assessment_page .assessment-hero p {
            color: #e4edff; margin: 0; font-size: 14px;
        }
        .st-key-parent_assessment_page .assessment-section-title {
            color: #f7f9ff !important; font-size: 21px; font-weight: 800;
            margin: 18px 0 3px;
        }
        /* Strong, page-scoped contrast for Streamlit-rendered text and widgets. */
        .stApp:has(.st-key-parent_assessment_page) .stMarkdown,
        .stApp:has(.st-key-parent_assessment_page) .stMarkdown p,
        .stApp:has(.st-key-parent_assessment_page) .stMarkdown h1,
        .stApp:has(.st-key-parent_assessment_page) .stMarkdown h2,
        .stApp:has(.st-key-parent_assessment_page) .stMarkdown h3,
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stCaptionContainer"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMetricLabel"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMetricValue"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stExpander"] summary {
            color: #f4f7ff !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMetric"] {
            background: linear-gradient(145deg, #1b3262, #10294e) !important;
            border: 1px solid rgba(105,181,255,.72) !important;
            border-radius: 15px !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMetricLabel"] p {
            color: #cbdaf5 !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stMetricValue"] div {
            color: #ffffff !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stVegaLiteChart"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stArrowVegaLiteChart"],
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stVegaLiteChart"] > div {
            background: #10264b !important;
            border-radius: 14px !important;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stDataFrame"] {
            background: #10264b !important;
            border: 1px solid rgba(116,177,255,.7) !important;
            border-radius: 14px !important;
            overflow: hidden;
        }
        .stApp:has(.st-key-parent_assessment_page) [data-testid="stExpander"] {
            background: linear-gradient(135deg, #172f5b, #10264b) !important;
            border: 1px solid rgba(116,177,255,.7) !important;
        }
        .stApp:has(.st-key-parent_assessment_page) .stButton > button {
            background: linear-gradient(95deg, #743cff, #176dff, #00cdbb) !important;
            color: #ffffff !important;
            border: 1px solid rgba(154,220,255,.75) !important;
            border-radius: 13px !important;
            font-weight: 800 !important;
        }
        .st-key-parent_assessment_page .assessment-history-table-wrap {
            width: 100%;
            overflow-x: auto;
            border: 1px solid rgba(116,177,255,.72);
            border-radius: 14px;
            background: linear-gradient(145deg, #142d57, #0b2142);
            box-shadow: 0 8px 22px rgba(0,0,0,.16);
        }
        .st-key-parent_assessment_page .assessment-history-table {
            width: 100%;
            border-collapse: collapse;
            color: #f3f7ff;
            background: transparent;
            font-size: 16px;
        }
        .st-key-parent_assessment_page .assessment-history-table thead th {
            background: linear-gradient(90deg, #294c91, #243b80);
            color: #ffffff;
            font-weight: 800;
            text-align: left;
            padding: 16px 18px;
            font-size: 16px;
            border: 1px solid rgba(130,177,255,.35);
        }
        .st-key-parent_assessment_page .assessment-history-table tbody td {
            background: rgba(15,39,76,.96);
            color: #edf4ff;
            padding: 15px 18px;
            font-size: 16px;
            line-height: 1.45;
            border: 1px solid rgba(116,159,218,.25);
        }
        .st-key-parent_assessment_page .assessment-history-table tbody tr:nth-child(even) td {
            background: rgba(25,53,96,.96);
        }
        .st-key-parent_assessment_page .assessment-history-table tbody tr:hover td {
            background: rgba(44,75,133,.98);
            color: #ffffff;
        }
        .st-key-parent_assessment_page .assessment-subtitle {
            color: #aebfe0; font-size: 12px; margin: 0 0 14px;
        }
        .st-key-parent_assessment_page .assessment-panel {
            background: linear-gradient(145deg, rgba(25,48,94,.96), rgba(13,37,75,.96));
            border: 1px solid rgba(139,170,255,.72);
            border-radius: 18px; padding: 18px 20px;
            box-shadow: 0 8px 22px rgba(0,0,0,.13);
            min-height: 100%;
        }
        .st-key-parent_assessment_page .assessment-panel h3 {
            color: #f6f8ff; font-size: 17px; font-weight: 800;
            margin: 0 0 4px;
        }
        .st-key-parent_assessment_page .assessment-panel p {
            color: #b9c9e7; font-size: 12px;
        }
        .st-key-parent_assessment_page [data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(31,57,111,.98), rgba(19,43,84,.98));
            border: 1px solid rgba(105,181,255,.75);
            border-radius: 15px; padding: 14px 16px;
            box-shadow: 0 6px 18px rgba(0,0,0,.12);
        }
        .st-key-parent_assessment_page [data-testid="stMetricLabel"] p {
            color: #c5d4f2 !important; font-weight: 700;
        }
        .st-key-parent_assessment_page [data-testid="stMetricValue"] {
            color: #fff !important; font-weight: 800;
        }
        .st-key-parent_assessment_page [data-testid="stMetricDelta"] {
            color: #8cf4dc !important;
        }
        .st-key-parent_assessment_page .skill-line {
            display: flex; align-items: center; gap: 10px;
            padding: 10px 0; border-bottom: 1px solid rgba(157,184,230,.18);
            color: #f5f8ff; font-size: 13px;
        }
        .st-key-parent_assessment_page .skill-line:last-child { border-bottom: 0; }
        .st-key-parent_assessment_page .skill-name { flex: 1; font-weight: 700; }
        .st-key-parent_assessment_page .skill-value { width: 48px; text-align: right; font-weight: 800; }
        .st-key-parent_assessment_page .skill-track {
            width: 31%; height: 9px; border-radius: 20px;
            background: #526989; overflow: hidden;
        }
        .st-key-parent_assessment_page .skill-fill {
            height: 100%; border-radius: 20px;
            background: linear-gradient(90deg, #8a3ffc, #00d8d0);
        }
        .st-key-parent_assessment_page .skill-marks {
            width: 82px; text-align: right; color: #c8d7f2; font-size: 11px;
        }
        .st-key-parent_assessment_page [data-testid="stDataFrame"] {
            border: 1px solid rgba(116,177,255,.6);
            border-radius: 14px; overflow: hidden;
        }
        .st-key-parent_assessment_page [data-testid="stExpander"] {
            background: rgba(20,43,83,.88);
            border: 1px solid rgba(116,177,255,.62);
            border-radius: 13px;
        }
        .st-key-parent_assessment_page [data-testid="stExpander"] summary,
        .st-key-parent_assessment_page [data-testid="stExpander"] p {
            color: #f3f7ff !important;
        }
        .st-key-parent_assessment_page .stButton > button {
            background: linear-gradient(95deg, #743cff, #176dff, #00cdbb);
            color: white; border: 1px solid rgba(154,220,255,.7);
            border-radius: 13px; font-weight: 800; min-height: 46px;
        }
        .st-key-parent_assessment_page .stButton > button:hover {
            border-color: #a9ffff; color: white;
            box-shadow: 0 0 18px rgba(0,214,220,.22);
        }
        </style>
        <div class="assessment-hero">
          <div class="assessment-eyebrow">SKILLPATH AI · PARENT PORTAL</div>
          <h1>📊 Assessment Performance</h1>
          <p>Review assessment results, skill scores, and performance history.</p>
        </div>
        """, unsafe_allow_html=True)

        (
            scores,
            marks,
            percentage,
            overall_marks,
            latest
        ) = get_student_score(student_email)
        history = load_assessment_history(student_email)

        if not history and not latest:
            st.info(
                "The student has not completed an assessment yet. "
                "Assessment results will appear here after completion."
            )
            return

        ordered_history = list(reversed(history))

        def assessment_score(record):
            number = None
            for field in ("overall_score", "overall_percentage", "percentage", "score"):
                value = record.get(field)
                if value is not None:
                    try:
                        number = float(value)
                        break
                    except (TypeError, ValueError):
                        continue
            if number is None:
                raw_marks = record.get("overall_marks", record.get("obtained_marks"))
                if raw_marks is not None:
                    try:
                        number = float(raw_marks) / 20 * 100
                    except (TypeError, ValueError):
                        return None
            if number is None:
                return None
            if 0 < number <= 1:
                number *= 100
            return max(0.0, min(100.0, number))

        score_rows = []
        for index, record in enumerate(ordered_history, start=1):
            score_value = assessment_score(record)
            if score_value is None:
                continue
            score_rows.append({
                "Attempt": index,
                "Score (%)": score_value,
                "Marks": record.get("overall_marks", record.get("obtained_marks", 0)),
                "Completed": format_date(record.get("completed_at")),
                "_date": record.get("completed_at"),
            })

        recorded_scores = [row["Score (%)"] for row in score_rows]
        latest_score = recorded_scores[-1] if recorded_scores else safe_percentage(percentage)
        best_score = max(recorded_scores) if recorded_scores else latest_score
        average_score = sum(recorded_scores) / len(recorded_scores) if recorded_scores else latest_score
        latest_marks = (
            latest.get("overall_marks", latest.get("obtained_marks", overall_marks))
            if latest else overall_marks
        )
        total_attempts = len(history) if history else (1 if latest else 0)

        st.markdown('<div class="assessment-section-title">📈 Performance Overview</div>', unsafe_allow_html=True)
        st.markdown('<div class="assessment-subtitle">A summary of the student\'s recorded assessment performance.</div>', unsafe_allow_html=True)
        metric_columns = st.columns(4, gap="medium")
        metric_values = [
            ("🗓️ Latest Score", f"{latest_score:.0f}%"),
            ("🏆 Best Score", f"{best_score:.0f}%"),
            ("📊 Average Score", f"{average_score:.1f}%"),
            ("🎯 Total Attempts", str(total_attempts)),
        ]
        for column, (label, value) in zip(metric_columns, metric_values):
            with column:
                st.metric(label, value)
        if latest:
            st.caption(f"Latest recorded marks: {latest_marks} / 20")

        st.markdown('<div class="assessment-section-title">📉 Assessment Insights</div>', unsafe_allow_html=True)
        st.markdown('<div class="assessment-subtitle">Track assessment trends and review the latest scores across five skill areas.</div>', unsafe_allow_html=True)
        trend_col, skills_col = st.columns([1.15, 1], gap="medium")

        with trend_col:
            st.markdown('<div class="assessment-panel"><h3>📈 Assessment History Trend</h3><p>Follow the change in assessment scores across attempts.</p></div>', unsafe_allow_html=True)
            if score_rows:
                import pandas as pd
                trend_data = pd.DataFrame([
                    {"Attempt": f"Attempt {index}", "Score (%)": row["Score (%)"]}
                    for index, row in enumerate(score_rows, start=1)
                ])
                try:
                    import plotly.express as px
                    chart_fig = px.line(
                        trend_data, x="Attempt", y="Score (%)", markers=True,
                        color_discrete_sequence=["#20d9e8"]
                    )
                    chart_fig.update_traces(line=dict(width=3), marker=dict(size=7, color="#20d9e8"))
                    chart_fig.update_layout(
                        height=285, paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(10,28,58,0.96)",
                        font=dict(color="#eaf2ff", size=11),
                        margin=dict(l=18, r=18, t=18, b=55),
                        xaxis=dict(title=None, gridcolor="rgba(160,190,235,.16)", tickangle=-45),
                        yaxis=dict(title="Score (%)", range=[0, 100], gridcolor="rgba(160,190,235,.18)"),
                        showlegend=False,
                    )
                    st.plotly_chart(chart_fig, use_container_width=True, config={"displayModeBar": False})
                except ImportError:
                    st.line_chart(
                        trend_data.set_index("Attempt"), y="Score (%)",
                        height=285, use_container_width=True, color="#18d9e8"
                    )
                first_score = score_rows[0]["Score (%)"]
                difference = latest_score - first_score
                trend_metrics = st.columns(3)
                for col, label, value in zip(
                    trend_metrics,
                    ("First Attempt", "Latest Attempt", "Change"),
                    (f"{first_score:.0f}%", f"{latest_score:.0f}%", f"{difference:+.0f} pp")
                ):
                    with col:
                        st.metric(label, value)
            else:
                st.info("Assessment history exists, but usable scores could not be identified.")

        with skills_col:
            st.markdown('<div class="assessment-panel"><h3>🧠 Skill-wise Performance</h3><p>Review the latest recorded scores across the core skill areas.</p></div>', unsafe_allow_html=True)
            skill_icons = {
                "Python": "🐍", "SQL": "🗄️", "DSA": "⌨️",
                "Machine Learning": "🧠", "Problem Solving": "💡"
            }
            skill_html = []
            for skill in ("Python", "SQL", "DSA", "Machine Learning", "Problem Solving"):
                skill_percentage = max(0, min(100, safe_percentage(scores.get(skill, 0))))
                skill_mark = marks.get(skill, 0) or 0
                skill_html.append(
                    f'<div class="skill-line">'
                    f'<span>{skill_icons[skill]}</span>'
                    f'<span class="skill-name">{html_lib.escape(skill)}</span>'
                    f'<span class="skill-value">{skill_percentage:.0f}%</span>'
                    f'<span class="skill-track"><span class="skill-fill" style="display:block;width:{skill_percentage:.1f}%"></span></span>'
                    f'<span class="skill-marks">{html_lib.escape(str(skill_mark))} / 4</span>'
                    f'</div>'
                )
            st.markdown('<div class="assessment-panel">' + ''.join(skill_html) + '</div>', unsafe_allow_html=True)

        st.markdown('<div class="assessment-section-title">📝 Assessment History</div>', unsafe_allow_html=True)
        st.markdown('<div class="assessment-subtitle">Assessment records are shown from oldest to newest.</div>', unsafe_allow_html=True)
        if score_rows:
            # Render as HTML rather than st.dataframe: Streamlit's dataframe uses
            # an isolated grid whose white theme cannot be reliably overridden by page CSS.
            table_rows = []
            for row in score_rows:
                table_rows.append(
                    "<tr>"
                    f"<td>{html_lib.escape(str(row['Attempt']))}</td>"
                    f"<td>{html_lib.escape(str(row['Marks']))}</td>"
                    f"<td>{row['Score (%)']:.0f}%</td>"
                    f"<td>{html_lib.escape(str(row['Completed']))}</td>"
                    "</tr>"
                )
            history_table_html = (
                '<div class="assessment-history-table-wrap">'
                '<table class="assessment-history-table">'
                '<thead><tr><th>Attempt</th><th>Marks</th><th>Percentage</th><th>Completed</th></tr></thead>'
                '<tbody>' + ''.join(table_rows) + '</tbody>'
                '</table></div>'
            )
            st.markdown(history_table_html, unsafe_allow_html=True)

        else:
            st.info("No assessment records are available to display.")

        st.write("")
        if st.button("🔄  Back to Parent Dashboard", use_container_width=True, key="parent_assessment_back_dashboard"):
            go_to("parent_dashboard")


# =========================================================
# PARENT CAREER GUIDANCE — ENHANCED UI
# =========================================================

def parent_career_guidance():

    from html import escape as _escape

    parent = st.session_state.get("parent", {})
    student_email = parent.get("student_email")

    st.markdown("""
    <style>
    .parent-cg-hero{
        display:flex;align-items:center;justify-content:space-between;gap:26px;
        min-height:154px;padding:25px 34px;margin:4px 0 25px;
        border-radius:24px;border:1px solid rgba(65,184,226,.35);
        background:linear-gradient(105deg,#211c62 0%,#263c91 48%,#087eaa 100%);
        box-shadow:0 12px 30px rgba(0,0,0,.16);overflow:hidden;
    }
    .parent-cg-hero-copy{flex:1;min-width:0}
    .parent-cg-hero-title{font-size:34px!important;line-height:1.15;font-weight:900;color:#fff!important;margin:0 0 10px}
    .parent-cg-hero-sub{font-size:16px!important;line-height:1.55;color:#edf6ff!important;margin:0;max-width:760px}
    .parent-cg-hero-art{width:205px;min-width:170px;height:125px;display:flex;align-items:center;justify-content:center}
    .parent-cg-hero-art svg{width:100%;height:100%;filter:drop-shadow(0 8px 12px rgba(0,0,0,.2))}
    @media(max-width:700px){.parent-cg-hero{padding:20px;min-height:130px}.parent-cg-hero-title{font-size:27px!important}.parent-cg-hero-sub{font-size:14px!important}.parent-cg-hero-art{width:115px;min-width:100px;height:95px}}
    .parent-cg-section-title{color:#f7fbff!important;font-size:25px!important;font-weight:900;margin:27px 0 7px}
    .parent-cg-subtitle{color:#d4e3f5!important;font-size:15px!important;line-height:1.5;margin-bottom:16px}
    .parent-cg-panel h3,.parent-cg-panel h3 *{font-size:22px!important;color:#ffffff!important;font-weight:900!important}
    .parent-cg-panel p,.parent-cg-panel .parent-cg-option-label{font-size:14px!important;color:#dce9f8!important;line-height:1.55}
    .parent-cg-label{font-size:14px!important;color:#d7e7f8!important;font-weight:800}
    .parent-cg-value{font-size:30px!important;font-weight:900;color:#fff!important;margin-top:8px}
    .parent-cg-highlight strong{font-size:21px!important;color:#fff!important}
    .parent-cg-options .parent-cg-option-num{font-size:30px!important;color:#fff!important}
    .parent-cg-skill-table{font-size:14px!important}
    .parent-cg-skill-table th{font-size:14px!important;color:#fff!important;padding:14px!important}
    .parent-cg-skill-table td{font-size:14px!important;color:#f0f6ff!important;padding:14px!important}
    .parent-cg-gap{font-size:13px!important;color:#ffe9f6!important}
    .parent-cg-takeaway{font-size:14px!important;color:#f0f6ff!important;line-height:1.6;margin:17px 0}
    .parent-cg-other{font-size:15px!important;color:#f5f8ff!important;padding:17px 18px}
    .parent-cg-other summary{font-size:16px!important;color:#fff!important}
    .parent-cg-other p{font-size:14px!important;color:#e1edfa!important}
    </style>
    <div class="parent-cg-hero">
      <div class="parent-cg-hero-copy">
        <div class="parent-cg-hero-title">🎯 Career Guidance</div>
        <p class="parent-cg-hero-sub">Explore suitable careers, analyse skill gaps, and understand the next steps for your child.</p>
      </div>
      <div class="parent-cg-hero-art" aria-hidden="true">
        <svg viewBox="0 0 240 150" xmlns="http://www.w3.org/2000/svg">
          <circle cx="182" cy="73" r="57" fill="#ffffff" opacity=".10"/>
          <circle cx="182" cy="73" r="39" fill="none" stroke="#d9f7ff" stroke-width="5" opacity=".95"/>
          <circle cx="182" cy="73" r="24" fill="none" stroke="#8de8f4" stroke-width="5"/>
          <circle cx="182" cy="73" r="9" fill="#a855f7"/>
          <path d="M112 31 L182 73 L154 84 Z" fill="#f8fbff" opacity=".95"/>
          <path d="M112 31 L127 68 L154 84" fill="none" stroke="#d8f4ff" stroke-width="3"/>
          <path d="M112 31 L105 49 L127 68" fill="#22d3ee"/>
          <rect x="16" y="82" width="83" height="49" rx="10" fill="#102b59" stroke="#8ddff2" stroke-width="2"/>
          <rect x="25" y="92" width="28" height="28" rx="7" fill="#6d5dfc"/>
          <path d="M32 113 L39 99 L46 113" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
          <rect x="60" y="95" width="30" height="5" rx="2.5" fill="#eaf6ff"/>
          <rect x="60" y="105" width="23" height="4" rx="2" fill="#7edced"/>
          <rect x="60" y="114" width="27" height="4" rx="2" fill="#a78bfa"/>
          <path d="M145 119 C153 105 167 105 175 119" fill="none" stroke="#f7fbff" stroke-width="5" stroke-linecap="round"/>
          <circle cx="160" cy="103" r="10" fill="#ffd5b8"/>
          <path d="M150 101 C150 86 171 86 171 101" fill="#192b58"/>
        </svg>
      </div>
    </div>
    """, unsafe_allow_html=True)

    results = load_career_results(student_email)
    if not results:
        html("""
        <div class="status-empty">
            <h3>🎯 No Career Recommendations Yet</h3>
            <p>The student needs to complete the skill assessment and generate career guidance before recommendations appear here.</p>
        </div>
        """)
        return

    result = results[0]
    career_matches = result.get("career_matches", [])
    student_scores = result.get("student_scores", {})
    valid_matches = [item for item in career_matches if isinstance(item, dict)]

    def pct(value):
        try:
            return max(0.0, min(100.0, safe_percentage(value)))
        except (TypeError, ValueError):
            return 0.0

    normalized_scores = {
        str(skill): pct(score) for skill, score in student_scores.items()
    } if isinstance(student_scores, dict) else {}

    st.markdown("""
    <style>
    .parent-cg-section-title{color:#f7fbff!important;font-size:22px;font-weight:850;margin:24px 0 5px}
    .parent-cg-subtitle{color:#b9cce4!important;font-size:12px;margin-bottom:14px}
    .parent-cg-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:14px 0 22px}
    .parent-cg-metric{background:linear-gradient(120deg,#18345d,#0c344e);border:1px solid #14567a;border-radius:17px;padding:17px 19px;color:#f6f9ff;min-height:85px}
    .parent-cg-label{font-size:12px;color:#b9cce4;font-weight:750}.parent-cg-value{font-size:27px;font-weight:850;color:#fff;margin-top:7px}
    .parent-cg-two{display:grid;grid-template-columns:1.35fr .95fr;gap:14px;margin:18px 0}
    .parent-cg-panel{background:linear-gradient(120deg,#202d72,#0d405b);border:1px solid #2754a1;border-radius:18px;padding:18px 20px;color:#f7fbff}
    .parent-cg-panel.alt{background:linear-gradient(120deg,#18345d,#0c344e);border-color:#14567a}
    .parent-cg-panel h3{font-size:19px;color:#fff;margin:0 0 7px;font-weight:850}
    .parent-cg-panel p{font-size:12px;color:#bfd0e6;margin:0 0 12px}
    .parent-cg-highlight{background:rgba(8,31,66,.55);border:1px solid #5b45c8;border-radius:14px;padding:14px;margin-top:12px}
    .parent-cg-highlight strong{font-size:18px;color:#fff}
    .parent-cg-track{height:9px;background:#344b73;border-radius:20px;overflow:hidden;margin-top:10px}
    .parent-cg-fill{height:100%;background:linear-gradient(90deg,#8a35f5,#00cbd0);border-radius:20px}
    .parent-cg-options{display:grid;grid-template-columns:1fr 1fr;gap:12px;text-align:center;margin-top:28px}
    .parent-cg-option-num{font-size:27px;font-weight:850;color:#fff}.parent-cg-option-label{font-size:12px;color:#bfd0e6}
    .parent-cg-skill-table{width:100%;border-collapse:collapse;border-radius:12px;overflow:hidden;font-size:12px}
    .parent-cg-skill-table th{background:#203d70;color:#f5f8ff;text-align:left;padding:12px}
    .parent-cg-skill-table td{background:#112e50;color:#dce9f8;padding:12px;border-bottom:1px solid #234568}
    .parent-cg-gap{display:inline-block;background:#56385f;color:#ffe2f3;border-radius:18px;padding:6px 11px;font-weight:750;white-space:nowrap}
    .parent-cg-takeaway{display:flex;gap:9px;color:#dce9f8;font-size:12px;line-height:1.5;margin:15px 0}
    .parent-cg-other{background:linear-gradient(120deg,#18345d,#0c344e);border:1px solid #1b5b7d;border-radius:14px;padding:14px 16px;margin:10px 0;color:#f5f8ff}
    .parent-cg-other summary{font-weight:800;cursor:pointer;color:#f5f8ff}
    .parent-cg-other p{color:#d1e0f2;font-size:12px}
    @media(max-width:850px){.parent-cg-grid{grid-template-columns:1fr}.parent-cg-two{grid-template-columns:1fr}.parent-cg-options{margin-top:15px}}
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="parent-cg-section-title">📊 Student Skill Overview</div><div class="parent-cg-subtitle">A quick summary of your child’s overall skill performance.</div>', unsafe_allow_html=True)

    if normalized_scores:
        avg = sum(normalized_scores.values()) / len(normalized_scores)
        strongest = max(normalized_scores, key=normalized_scores.get)
        priority = min(normalized_scores, key=normalized_scores.get)
        metric_html = f"""
        <div class="parent-cg-grid">
          <div class="parent-cg-metric"><div class="parent-cg-label">⭐ Average Skill Score</div><div class="parent-cg-value">{avg:.1f}%</div></div>
          <div class="parent-cg-metric"><div class="parent-cg-label">🏆 Highest Scoring Skill</div><div class="parent-cg-value">{_escape(strongest)}</div><div class="parent-cg-label">↑ {normalized_scores[strongest]:.0f}%</div></div>
          <div class="parent-cg-metric"><div class="parent-cg-label">📈 Priority for Practice</div><div class="parent-cg-value">{_escape(priority)}</div><div class="parent-cg-label">↑ {normalized_scores[priority]:.0f}%</div></div>
        </div>
        """
        st.markdown(metric_html, unsafe_allow_html=True)
    else:
        st.info("No student skill scores were saved with this career guidance result.")

    if not valid_matches:
        st.info("No career recommendations are available yet.")
        return

    best = max(valid_matches, key=lambda item: pct(item.get("match_percentage", 0)))
    best_name = str(best.get("career", "Career Recommendation"))
    best_match = pct(best.get("match_percentage", 0))
    gaps = [g for g in best.get("skill_gaps", []) if isinstance(g, dict)]

    st.markdown(f"""
    <div class="parent-cg-two">
      <div class="parent-cg-panel">
        <h3>🏅 Recommended Career</h3>
        <p>The most suitable career based on the current skill profile.</p>
        <div class="parent-cg-highlight">
          <strong>💻 {_escape(best_name)}</strong>
          <div style="margin-top:8px"><span style="background:linear-gradient(90deg,#873cf5,#00cbd0);padding:6px 12px;border-radius:18px;font-size:11px;font-weight:800">🎯 {best_match:.0f}% Match</span></div>
          <div class="parent-cg-track"><div class="parent-cg-fill" style="width:{best_match:.1f}%"></div></div>
        </div>
      </div>
      <div class="parent-cg-panel alt">
        <h3>💠 Career Options Overview</h3>
        <p>A summary of other potential career paths.</p>
        <div class="parent-cg-options">
          <div><div style="font-size:28px">👥</div><div class="parent-cg-option-num">{len(valid_matches)}</div><div class="parent-cg-option-label">Career Options</div></div>
          <div><div style="font-size:28px">⭐</div><div class="parent-cg-option-num">{best_match:.0f}%</div><div class="parent-cg-option-label">Highest Match</div></div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Current skill scores and best-career targets/gaps.
    gap_by_skill = {str(g.get("skill", "Skill")): g for g in gaps}
    skill_names = list(dict.fromkeys(list(normalized_scores.keys()) + list(gap_by_skill.keys())))
    rows = []
    takeaways = []
    if normalized_scores:
        strongest_skill = max(normalized_scores, key=normalized_scores.get)
        takeaways.append(f"Strongest area: {strongest_skill} ({normalized_scores[strongest_skill]:.0f}% recorded).")
    for skill in skill_names:
        current = normalized_scores.get(skill, pct(gap_by_skill.get(skill, {}).get("student_score", 0)))
        gap = gap_by_skill.get(skill, {})
        target = pct(gap.get("required_score", current))
        raw_gap = gap.get("gap")
        gap_value = max(0, pct(raw_gap)) if raw_gap is not None else max(0, target-current)
        rows.append((skill,current,target,gap_value))
    if rows:
        priority_row = max(rows, key=lambda row: row[3])
        takeaways.append(f"Focus on {priority_row[0]} ({priority_row[3]:.0f} points gap) to improve alignment.")
        smallest = min(rows, key=lambda row: row[3])
        takeaways.append(f"{smallest[0]} has the smallest recorded gap at {smallest[3]:.0f} points.")
    takeaways.append(f"{best_name} currently has the highest recorded match at {best_match:.0f}%.")

    table_rows = ''.join(
        f'<tr><td>{_escape(skill)}</td><td><b>{current:.0f}%</b></td><td>{target:.0f}%</td><td><span class="parent-cg-gap">{gap_value:.0f} points</span></td></tr>'
        for skill,current,target,gap_value in rows
    )
    takeaway_html = ''.join(f'<div class="parent-cg-takeaway"><span style="color:#15d84d">🟢</span><span>{_escape(item)}</span></div>' for item in takeaways)

    st.markdown(f"""
    <div class="parent-cg-two">
      <div class="parent-cg-panel alt">
        <h3>📊 Skill-wise Analysis</h3>
        <p>Compare current scores with the target for the recommended career.</p>
        <table class="parent-cg-skill-table"><thead><tr><th>Skill</th><th>Your Score</th><th>Target Score</th><th>Skill Gap</th></tr></thead><tbody>{table_rows}</tbody></table>
      </div>
      <div class="parent-cg-panel alt">
        <h3>🎯 Key Takeaways</h3>
        <p>Important insights for your child’s career development.</p>
        {takeaway_html}
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="parent-cg-section-title">🧭 Other Career Options</div><div class="parent-cg-subtitle">Open a career to review its match and skill requirements.</div>', unsafe_allow_html=True)
    for career in valid_matches:
        if career is best:
            continue
        name = str(career.get("career", "Career"))
        match = pct(career.get("match_percentage", 0))
        details = [g for g in career.get("skill_gaps", []) if isinstance(g, dict)]
        detail_html = ''.join(
            f'<p><b>{_escape(str(g.get("skill","Skill")))}</b> — {pct(g.get("student_score",0)):.0f}% current · {pct(g.get("required_score",0)):.0f}% target · {max(0,pct(g.get("gap",0))):.0f} point gap</p>'
            for g in details
        )
        st.markdown(
            f'<details class="parent-cg-other"><summary>🎯 {_escape(name)} — {match:.0f}% match</summary><p>Career match: {match:.0f}%</p><div class="parent-cg-track"><div class="parent-cg-fill" style="width:{match:.1f}%"></div></div>{detail_html}</details>',
            unsafe_allow_html=True
        )

    st.caption("Career matches are guidance based on saved assessment results. They do not guarantee career success or employment.")



# =========================================================
# PARENT LEARNING PLAN — ENHANCED UI
# =========================================================

def parent_learning_plan():

    from html import escape as _escape

    parent = st.session_state.get("parent", {})
    student_email = parent.get("student_email")

    parent_hero(
        "📚 Learning Plan",
        "Explore the student's learning roadmap, skill priorities, "
        "and recommended development schedule."
    )

    # Styles are deliberately scoped to this page so other portals
    # and pages retain their existing appearance.
    html("""
    <style>
      .parent-lp-overview-grid {
        display:grid; grid-template-columns:1fr 1fr; gap:22px;
        margin:22px 0 28px;
      }
      .parent-lp-overview, .parent-lp-skill, .parent-lp-focus {
        background:linear-gradient(125deg,rgba(27,54,104,.78),rgba(9,39,67,.88));
        border:1px solid rgba(67,190,221,.48); border-left-color:rgba(116,91,255,.65);
        border-radius:20px; box-shadow:0 8px 24px rgba(0,0,0,.13);
        color:#f7fbff;
      }
      .parent-lp-overview { padding:20px 24px; min-height:100px; }
      .parent-lp-overview-label {font-size:14px;font-weight:700;color:#f1f6ff;margin-bottom:7px;}
      .parent-lp-overview-value {font-size:clamp(21px,2vw,28px);font-weight:800;line-height:1.2;color:#fff;}
      .parent-lp-overview-note {font-size:12px;color:#d7e7fa;margin-top:10px;}
      .parent-lp-section-title {font-size:22px;font-weight:800;color:#f8fbff;margin:4px 0 5px;}
      .parent-lp-section-note {font-size:13px;color:#d7e7fa;margin-bottom:18px;}
      .parent-lp-skills-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:14px 0 24px;}
      .parent-lp-skill {padding:16px 16px 14px;min-width:0;}
      .parent-lp-skill-head {display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:12px;}
      .parent-lp-skill-name {font-size:16px;font-weight:800;color:#fff;overflow-wrap:anywhere;}
      .parent-lp-priority {font-size:11px;font-weight:800;white-space:nowrap;padding:5px 10px;border-radius:20px;color:white;}
      .parent-lp-high {background:linear-gradient(90deg,#d41454,#a90e43);border:1px solid #f04b83;}
      .parent-lp-medium {background:linear-gradient(90deg,#bd7900,#926000);border:1px solid #e7a526;}
      .parent-lp-low {background:linear-gradient(90deg,#008b42,#006c35);border:1px solid #18bd67;}
      .parent-lp-score-label {font-size:12px;color:#e4efff;margin-bottom:9px;}
      .parent-lp-progress-row {display:flex;align-items:center;gap:10px;margin-bottom:15px;}
      .parent-lp-progress {height:14px;flex:1;background:rgba(150,178,215,.34);border-radius:20px;overflow:hidden;}
      .parent-lp-progress-fill {height:100%;border-radius:20px;background:linear-gradient(90deg,#713bff,#00c4d7);}
      .parent-lp-progress-value {font-size:12px;font-weight:800;color:#fff;min-width:30px;text-align:right;}
      .parent-lp-metrics {display:grid;grid-template-columns:1fr 1fr;gap:10px;}
      .parent-lp-metric {background:rgba(91,133,190,.16);border:1px solid rgba(126,177,225,.25);border-radius:12px;padding:9px 10px;}
      .parent-lp-metric-label {font-size:11px;font-weight:700;color:#dceaff;}
      .parent-lp-metric-value {font-size:19px;font-weight:800;color:#fff;margin-top:2px;}
      .parent-lp-focus {padding:17px 18px;margin-top:20px;}
      .parent-lp-focus-layout {display:grid;grid-template-columns:minmax(210px,1.1fr) 2fr;gap:18px;align-items:center;}
      .parent-lp-focus-title {font-size:19px;font-weight:800;color:#fff;margin-bottom:5px;}
      .parent-lp-focus-note {font-size:12px;color:#dceaff;line-height:1.5;}
      .parent-lp-focus-items {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;}
      .parent-lp-focus-item {display:flex;align-items:center;gap:10px;padding:11px;border-radius:13px;background:rgba(92,130,190,.22);border:1px solid rgba(115,156,218,.35);min-width:0;}
      .parent-lp-focus-number {width:30px;height:30px;flex:0 0 30px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:white;font-weight:900;background:linear-gradient(135deg,#803cff,#00b9d2);}
      .parent-lp-focus-name {font-size:12px;font-weight:800;color:#fff;overflow-wrap:anywhere;}
      .parent-lp-focus-score {font-size:11px;color:#e1edff;margin-top:3px;}
      .parent-lp-empty {padding:24px;border:1px solid rgba(91,163,214,.4);border-radius:18px;background:rgba(22,53,91,.55);color:#f5f9ff;}
      @media(max-width:900px){.parent-lp-skills-grid{grid-template-columns:repeat(2,minmax(0,1fr));}.parent-lp-focus-layout{grid-template-columns:1fr;}}
      @media(max-width:600px){.parent-lp-overview-grid,.parent-lp-skills-grid,.parent-lp-focus-items{grid-template-columns:1fr;}.parent-lp-overview{padding:17px;}}
    </style>
    """)

    resources = load_learning_resources(student_email)

    if not resources:
        html("""
        <div class="parent-lp-empty">
          <h3>📚 No Learning Plan Yet</h3>
          <p>Complete the student's assessment and generate a learning plan to view recommended skill development.</p>
        </div>
        """)
        return

    plan = resources[0]
    target_career = plan.get("target_career", "Career Development")
    total_weeks = plan.get("total_weeks", "-")
    created_at = plan.get("created_at")

    def find_skill_plan(data):
        if isinstance(data, list):
            valid_items = [
                item for item in data
                if isinstance(item, dict)
                and "skill" in item
                and any(field in item for field in ("score", "priority", "weeks"))
            ]
            if valid_items:
                return valid_items
            for item in data:
                result = find_skill_plan(item)
                if result:
                    return result
        elif isinstance(data, dict):
            possible_fields = [
                "skill_plan", "skills", "skill_development_plan", "learning_plan",
                "plan", "skill_development", "resources"
            ]
            for field in possible_fields:
                if field in data:
                    result = find_skill_plan(data[field])
                    if result:
                        return result
            for key, value in data.items():
                if key in ("_id", "student_email", "target_career", "created_at", "total_weeks"):
                    continue
                result = find_skill_plan(value)
                if result:
                    return result
        return []

    skill_plan = find_skill_plan(plan)

    html(f"""
      <div class="parent-lp-overview-grid">
        <div class="parent-lp-overview">
          <div class="parent-lp-overview-label">🎯 &nbsp; Target Career</div>
          <div class="parent-lp-overview-value">{_escape(str(target_career))}</div>
          <div class="parent-lp-overview-note">Career goal associated with this learning plan.</div>
        </div>
        <div class="parent-lp-overview">
          <div class="parent-lp-overview-label">🗓️ &nbsp; Planned Duration</div>
          <div class="parent-lp-overview-value">{_escape(str(total_weeks))} weeks</div>
          <div class="parent-lp-overview-note">Duration stored in the learning plan.</div>
        </div>
      </div>
    """)

    if created_at:
        st.caption(f"📅 Plan generated: {format_date(created_at)}")

    html("""
      <div class="parent-lp-section-title">🧠 Skill Development Summary</div>
      <div class="parent-lp-section-note">Review each skill's recorded score and the planned learning duration.</div>
    """)

    valid_skills = [item for item in skill_plan if isinstance(item, dict)]
    if not valid_skills:
        html("""<div class="parent-lp-empty"><b>📚 No skill details available</b><p>The learning plan exists, but no recognizable skill-development entries were found.</p></div>""")
        return

    def normalized_score(item):
        return max(0, min(100, safe_percentage(item.get("score", 0))))

    def priority_rank(item):
        priority = str(item.get("priority", "Medium")).strip().lower()
        return {"high": 0, "medium": 1, "low": 2}.get(priority, 3), normalized_score(item)

    skill_icons = {
        "problem solving": "🧠", "python": "🐍", "sql": "🛢️",
        "machine learning": "⚙️", "dsa": "⚛️",
        "data structures and algorithms": "⚛️"
    }

    cards = []
    for item in valid_skills:
        skill = str(item.get("skill", "Skill"))
        score = normalized_score(item)
        priority = str(item.get("priority", "Medium")).strip()
        priority_key = priority.lower()
        badge_class = "parent-lp-high" if priority_key == "high" else ("parent-lp-low" if priority_key == "low" else "parent-lp-medium")
        weeks = item.get("weeks", "-")
        icon = skill_icons.get(skill.lower(), "🧠")
        cards.append(f"""
          <div class="parent-lp-skill">
            <div class="parent-lp-skill-head">
              <div class="parent-lp-skill-name">{icon} &nbsp;{_escape(skill)}</div>
              <span class="parent-lp-priority {badge_class}">Priority: {_escape(priority.title())}</span>
            </div>
            <div class="parent-lp-score-label">Recorded skill score: {score:.0f}%</div>
            <div class="parent-lp-progress-row">
              <div class="parent-lp-progress"><div class="parent-lp-progress-fill" style="width:{score:.0f}%"></div></div>
              <div class="parent-lp-progress-value">{score:.0f}%</div>
            </div>
            <div class="parent-lp-metrics">
              <div class="parent-lp-metric"><div class="parent-lp-metric-label">Current Score</div><div class="parent-lp-metric-value">{score:.0f}%</div></div>
              <div class="parent-lp-metric"><div class="parent-lp-metric-label">Planned Duration</div><div class="parent-lp-metric-value">{_escape(str(weeks))} weeks</div></div>
            </div>
          </div>
        """)

    html('<div class="parent-lp-skills-grid">' + ''.join(cards) + '</div>')

    ranked_skills = sorted(valid_skills, key=priority_rank)[:3]
    focus_items = []
    for index, item in enumerate(ranked_skills, start=1):
        skill = str(item.get("skill", "Skill"))
        score = normalized_score(item)
        focus_items.append(f"""
          <div class="parent-lp-focus-item">
            <div class="parent-lp-focus-number">{index}</div>
            <div><div class="parent-lp-focus-name">{_escape(skill)}</div><div class="parent-lp-focus-score">({score:.0f}%)</div></div>
          </div>
        """)

    html("""
      <div class="parent-lp-focus">
        <div class="parent-lp-focus-layout">
          <div>
            <div class="parent-lp-focus-title">💡 Recommended Focus Areas</div>
            <div class="parent-lp-focus-note">The following list prioritizes the skills to focus on, based on the student's recorded scores and career goal.</div>
          </div>
          <div class="parent-lp-focus-items">
    """ + ''.join(focus_items) + """
          </div>
        </div>
      </div>
    """)

    st.caption(
        "This page displays the saved learning plan. Scores are recorded values, "
        "not verified measures of mastery. The layout does not create new learning "
        "resources or change the saved schedule."
    )




# ==========================================
# PARENT PROGRESS — REDESIGNED UI
# ==========================================

def parent_progress():
    # Escape dynamic text inserted into the page HTML.
    from html import escape as _escape

    """Parent-facing progress dashboard with a polished, page-scoped UI."""

    parent_hero(
        "📈 Student Learning Progress",
        "A clear view of assessment performance, skill growth, and learning momentum."
    )

    student = get_connected_student()
    if not student:
        st.warning(
            "The connected student account could not be found. "
            "Please check the Parent Dashboard."
        )
        return

    student_email = student.get("email")
    if not student_email:
        st.warning("The connected student's email was not found.")
        return

    try:
        history = load_assessment_history(student_email)
    except Exception as error:
        st.error(f"Could not load assessment history: {error}")
        history = []

    try:
        progress_records = load_progress_records(student_email)
    except Exception as error:
        st.error(f"Could not load skill progress: {error}")
        progress_records = []

    latest_record = progress_records[0] if progress_records else {}

    def progress_score(value):
        try:
            return max(0.0, min(100.0, float(value)))
        except (TypeError, ValueError):
            return None

    def assessment_percentage(record):
        number = None
        for field in (
            "overall_score", "overall_percentage", "total_percentage",
            "percentage", "score", "final_score"
        ):
            value = record.get(field)
            if value is not None:
                try:
                    number = float(value)
                    break
                except (TypeError, ValueError):
                    pass

        if number is None:
            for field in (
                "overall_marks", "obtained_marks", "marks_obtained", "marks"
            ):
                value = record.get(field)
                if value is not None:
                    try:
                        number = float(value) / 20 * 100
                        break
                    except (TypeError, ValueError):
                        pass

        if number is None:
            return None
        if 0 < number <= 1:
            number *= 100
        return max(0.0, min(100.0, number))

    student_name = student.get("name", "Student")
    target_career = latest_record.get("target_career", "Not specified")
    skills_data = latest_record.get("skills", {})
    if not isinstance(skills_data, dict):
        skills_data = {}

    valid_skills = {}
    for skill_name, skill_data in skills_data.items():
        if not isinstance(skill_data, dict):
            continue
        initial = progress_score(skill_data.get("initial_score"))
        current = progress_score(skill_data.get("current_score"))
        if initial is not None or current is not None:
            valid_skills[skill_name] = {
                **skill_data,
                "initial_score": initial,
                "current_score": current if current is not None else initial,
            }

    current_scores = [
        item["current_score"] for item in valid_skills.values()
        if item["current_score"] is not None
    ]
    average_score = (
        sum(current_scores) / len(current_scores) if current_scores else None
    )
    score_history = [
        score for score in
        (assessment_percentage(record) for record in reversed(history))
        if score is not None
    ]
    latest_assessment = score_history[-1] if score_history else None
    first_assessment = score_history[0] if score_history else None
    assessment_change = (
        latest_assessment - first_assessment
        if latest_assessment is not None and first_assessment is not None
        else None
    )

    # Page-scoped styles: no global CSS, navigation, or other page is changed.
    import plotly.graph_objects as go

    st.markdown("""
    <style>
    .parent-progress-hero{padding:18px 25px;border-radius:21px;margin:4px 0 18px;background:linear-gradient(105deg,#302078,#174caa 55%,#04a9c8);border:1px solid #16c8e5;color:white}
    .parent-progress-hero-title{font-size:29px;font-weight:850}.parent-progress-hero-sub{font-size:14px;margin-top:5px;color:#edf7ff}
    .parent-progress-metric{min-height:88px;padding:13px;border-radius:16px;border:1px solid #2679b7;background:linear-gradient(135deg,#203b70,#0d3154);display:flex;align-items:center;gap:12px;color:white}
    .parent-progress-icon{font-size:27px;background:#343b8a;border-radius:13px;padding:10px}.parent-progress-label{font-size:13px;font-weight:750}.parent-progress-value{font-size:27px;font-weight:850}
    .parent-progress-panel{height:100%;padding:15px 17px;border-radius:18px;border:1px solid #258dd0;background:linear-gradient(145deg,#172f59,#082846);color:white}
    .parent-progress-title{font-size:20px;font-weight:850}.parent-progress-sub{font-size:12px;color:#e4efff;margin-bottom:10px}
    .parent-progress-skill{display:grid;grid-template-columns:26px 1fr 1.7fr 40px 58px;gap:8px;align-items:center;margin:13px 0;font-size:12px;font-weight:700;color:white}
    .parent-progress-track{height:14px;border-radius:20px;background:#365e83;overflow:hidden}.parent-progress-fill{height:100%;border-radius:20px;background:linear-gradient(90deg,#914cf6,#08d4e9)}
    .parent-progress-delta{font-size:10px;color:#66f2c3;background:#075c4d;border-radius:20px;padding:4px;text-align:center;white-space:nowrap}
    .parent-progress-insight{min-height:80px;padding:12px;border-radius:15px;display:flex;gap:10px;align-items:center;color:white}
    .parent-progress-insight-title{font-weight:850;font-size:15px}.parent-progress-insight-copy{font-size:12px;line-height:1.35}
    @media(max-width:900px){.parent-progress-skill{grid-template-columns:24px 1fr 1.2fr 38px}.parent-progress-delta{display:none}}
    .st-key-parent_progress_back button{
        background:linear-gradient(105deg,#5142e8 0%,#147fae 55%,#08a9bd 100%) !important;
        color:#ffffff !important;
        border:1px solid rgba(87,220,242,.55) !important;
        border-radius:12px !important;
        font-weight:800 !important;
        box-shadow:0 5px 16px rgba(4,174,205,.18) !important;
    }
    .st-key-parent_progress_back button:hover{
        background:linear-gradient(105deg,#6254f5 0%,#168fbd 55%,#10bfd0 100%) !important;
        color:#ffffff !important;
        border-color:#65e7f5 !important;
    }
    .st-key-parent_progress_back button:focus{
        color:#ffffff !important;
        border-color:#65e7f5 !important;
        box-shadow:0 0 0 2px rgba(34,199,232,.28) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="parent-progress-hero"><div class="parent-progress-hero-title">📈 Student Learning Progress</div>'
        '<div class="parent-progress-hero-sub">A clear view of assessment performance, skill growth, and learning momentum.</div></div>',
        unsafe_allow_html=True
    )

    improvement_text = f"{assessment_change:+.1f} pp" if assessment_change is not None else "—"
    metrics = [
        ("📋", "Total Assessments", str(len(history))),
        ("💠", "Skills Tracked", str(len(valid_skills))),
        ("🎯", "Average Score", f"{average_score:.1f}%" if average_score is not None else "—"),
        ("📈", "Overall Improvement", improvement_text),
    ]
    metric_cols = st.columns(4, gap="small")
    for col, (icon, label, value) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f'<div class="parent-progress-metric"><div class="parent-progress-icon">{icon}</div>'
                f'<div><div class="parent-progress-label">{label}</div><div class="parent-progress-value">{_escape(value)}</div></div></div>',
                unsafe_allow_html=True
            )

    st.write("")
    left, right = st.columns([1, 1], gap="medium")
    with left:
        st.markdown('<div class="parent-progress-panel"><div class="parent-progress-title">📈 Assessment Performance</div><div class="parent-progress-sub">Trend of the student’s overall score across assessments.</div>', unsafe_allow_html=True)
        if score_history:
            assessment_fig = go.Figure()
            assessment_fig.add_trace(go.Scatter(
                x=[f"A{i}" for i in range(1, len(score_history) + 1)],
                y=score_history,
                mode="lines+markers",
                name="Assessment Score",
                line=dict(color="#22c7e8", width=3, shape="spline"),
                marker=dict(size=8, color="#a855f7", line=dict(color="#f7fbff", width=1)),
                hovertemplate="%{x}<br>Score: %{y:.1f}%<extra></extra>",
            ))
            assessment_fig.update_layout(
                height=250,
                margin=dict(l=12, r=12, t=14, b=28),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(5,20,43,0.38)",
                font=dict(color="#dce9f8", family="Arial"),
                showlegend=False,
                xaxis=dict(
                    title=None, color="#c4d5eb",
                    showgrid=False, zeroline=False,
                    linecolor="rgba(135,170,210,.35)"
                ),
                yaxis=dict(
                    title="Score (%)", range=[0, 100], color="#c4d5eb",
                    gridcolor="rgba(151,180,215,.18)", zeroline=False,
                    ticksuffix="%"
                ),
                hoverlabel=dict(
                    bgcolor="#102d50", bordercolor="#22c7e8",
                    font=dict(color="#f7fbff")
                ),
            )
            st.plotly_chart(
                assessment_fig,
                use_container_width=True,
                config={"displayModeBar": False, "responsive": True},
            )
        else:
            st.caption("No assessment scores are available yet.")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="parent-progress-panel"><div class="parent-progress-title">🧠 Skill Development</div><div class="parent-progress-sub">Current progress for each skill based on saved assessments.</div>', unsafe_allow_html=True)
        skill_icons = {"Python":"🐍", "SQL":"🗄️", "DSA":"💻", "Machine Learning":"⚙️", "Problem Solving":"🧩"}
        if valid_skills:
            for name, data in valid_skills.items():
                current = data["current_score"] if data["current_score"] is not None else 0
                initial = data["initial_score"]
                delta = current - initial if initial is not None else 0
                st.markdown(
                    f'<div class="parent-progress-skill"><div>{skill_icons.get(name, "🔹")}</div>'
                    f'<div>{_escape(name)}</div><div class="parent-progress-track"><div class="parent-progress-fill" style="width:{current:.1f}%"></div></div>'
                    f'<div>{current:.0f}%</div><div class="parent-progress-delta">▲ {delta:+.0f} pp</div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.caption("Skill scores will appear here after progress is saved.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="parent-progress-panel"><div class="parent-progress-title">📊 Skill Progress Overview</div><div class="parent-progress-sub">Compare the student’s current skill scores with the selected career targets.</div>', unsafe_allow_html=True)
    target_skills = {
        name: data for name, data in valid_skills.items()
        if data.get("target_score") is not None
    }
    if target_skills:
        comparison_fig = go.Figure()
        skill_labels = list(target_skills.keys())
        current_values = [
            target_skills[name]["current_score"] or 0
            for name in skill_labels
        ]
        target_values = [
            progress_score(target_skills[name].get("target_score")) or 0
            for name in skill_labels
        ]
        comparison_fig.add_trace(go.Bar(
            name="Current Score",
            x=skill_labels,
            y=current_values,
            marker=dict(
                color="#16c5e5",
                line=dict(color="#58e0f2", width=1),
            ),
            hovertemplate="%{x}<br>Current Score: %{y:.0f}%<extra></extra>",
        ))
        comparison_fig.add_trace(go.Bar(
            name="Career Target",
            x=skill_labels,
            y=target_values,
            marker=dict(
                color="#a855f7",
                line=dict(color="#c084fc", width=1),
            ),
            hovertemplate="%{x}<br>Career Target: %{y:.0f}%<extra></extra>",
        ))
        comparison_fig.update_layout(
            barmode="group",
            height=360,
            margin=dict(l=18, r=18, t=22, b=70),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(5,20,43,0.38)",
            font=dict(color="#dce9f8", family="Arial"),
            legend=dict(
                orientation="h",
                yanchor="bottom", y=1.02,
                xanchor="center", x=0.5,
                font=dict(color="#eaf3ff", size=12),
            ),
            xaxis=dict(
                title=None, color="#dce9f8",
                showgrid=False, tickangle=0,
                linecolor="rgba(135,170,210,.35)"
            ),
            yaxis=dict(
                title="Score (%)", range=[0, 100],
                color="#c4d5eb", ticksuffix="%",
                gridcolor="rgba(151,180,215,.18)",
                zeroline=False,
            ),
            bargap=0.28,
            bargroupgap=0.12,
            hoverlabel=dict(
                bgcolor="#102d50", bordercolor="#22c7e8",
                font=dict(color="#f7fbff")
            ),
        )
        st.plotly_chart(
            comparison_fig,
            use_container_width=True,
            config={"displayModeBar": False, "responsive": True},
        )
    elif valid_skills:
        st.info(
            "Career target scores are not saved for these skills yet. "
            "Add target scores to the progress records to compare current scores with career targets."
        )
    else:
        st.caption("There are no saved skill scores to compare yet.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="parent-progress-panel"><div class="parent-progress-title">🚀 Learning Momentum</div><div class="parent-progress-sub">Key insights from the student’s learning journey.</div>', unsafe_allow_html=True)
    if valid_skills:
        ranked = sorted(valid_skills.items(), key=lambda item: item[1]["current_score"] or 0, reverse=True)
        strongest = " and ".join(name for name, _ in ranked[:2])
        weakest = " and ".join(name for name, _ in ranked[-2:])
        strength_text = f"{strongest} currently have the highest recorded scores."
        attention_text = f"Focus on {weakest} to strengthen the overall skill profile."
    else:
        strength_text = "Complete assessments to identify the student’s strongest skills."
        attention_text = "More saved skill scores are needed to identify focus areas."
    change_text = (
        f"Overall assessment performance changed by {assessment_change:+.1f} percentage points."
        if assessment_change is not None
        else "Save more assessment results to measure performance improvement."
    )
    insights = [
        ("🏆", "Strengths", strength_text, "border:1px solid #35d69a;background:rgba(15,111,91,.28)"),
        ("📈", "Improvements", change_text, "border:1px solid #08b8f0;background:rgba(5,95,145,.28)"),
        ("⚠️", "Needs Attention", attention_text, "border:1px solid #f5ad28;background:rgba(123,81,20,.28)"),
    ]
    insight_cols = st.columns(3, gap="small")
    for col, (icon, title, copy, style) in zip(insight_cols, insights):
        with col:
            st.markdown(
                f'<div class="parent-progress-insight" style="{style}"><div style="font-size:27px">{icon}</div>'
                f'<div><div class="parent-progress-insight-title">{title}</div><div class="parent-progress-insight-copy">{_escape(copy)}</div></div></div>',
                unsafe_allow_html=True
            )
    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    if st.button("⬅️ Back to Parent Dashboard", use_container_width=True, key="parent_progress_back"):
        go_to("parent_dashboard")





# =========================================================
# PARENT DASHBOARD — ENHANCED UI
# =========================================================

def parent_dashboard():
    """Parent dashboard redesigned to match the supplied visual reference."""

    from html import escape as _escape

    parent = st.session_state.get("parent", {})
    parent_name = parent.get("name", "Parent") or "Parent"
    student = get_connected_student()

    if not student:
        parent_hero(
            f"Welcome, {parent_name.split()[0]} 👋",
            "Track your child's learning progress, skill development and career preparation."
        )
        st.warning("The connected student account could not be found.")
        return

    student_email = student.get("email")
    student_name = student.get("name", "Student")

    scores, marks, percentage, overall_marks, latest = get_student_score(student_email)
    history = load_assessment_history(student_email) if student_email else []
    progress_records = load_progress_records(student_email) if student_email else []
    learning_resources = load_learning_resources(student_email) if student_email else []
    career_results = load_career_results(student_email) if student_email else []

    # Use the latest saved assessment/progress data only.
    skills = ["Python", "SQL", "DSA", "Machine Learning", "Problem Solving"]
    latest_progress = progress_records[0] if progress_records else {}
    progress_skills = latest_progress.get("skills", {})
    if not isinstance(progress_skills, dict):
        progress_skills = {}

    skill_values = {}
    for skill in skills:
        raw_value = scores.get(skill)
        if raw_value is None and isinstance(progress_skills.get(skill), dict):
            raw_value = progress_skills[skill].get(
                "current_score", progress_skills[skill].get("initial_score", 0)
            )
        skill_values[skill] = max(0, min(100, safe_percentage(raw_value or 0)))

    average_skill = (
        sum(skill_values.values()) / len(skill_values) if skill_values else 0
    )
    strongest_skill = max(skill_values, key=skill_values.get)
    priority_skill = min(skill_values, key=skill_values.get)

    latest_date = "No assessment yet"
    if latest:
        for date_field in ("created_at", "submitted_at", "completed_at", "date", "timestamp"):
            date_value = latest.get(date_field)
            if date_value:
                try:
                    latest_date = format_date(date_value)
                except Exception:
                    latest_date = str(date_value)
                break

    assessment_count = len(history)
    progress_status = "In Progress" if (learning_resources or progress_records) else (
        "Assessment Needed" if not latest else "Ready to Start"
    )

    # Latest saved career recommendation, when one exists.
    best_career = None
    best_match = None
    if career_results:
        latest_career_result = career_results[0]
        career_matches = latest_career_result.get("career_matches", [])
        valid_matches = [item for item in career_matches if isinstance(item, dict)]
        if valid_matches:
            def match_value(item):
                try:
                    return max(0, min(100, float(item.get("match_percentage", 0))))
                except (TypeError, ValueError):
                    return 0
            best_career = max(valid_matches, key=match_value)
            best_match = match_value(best_career)

    recommended_name = (
        str(best_career.get("career", "Career recommendation"))
        if best_career else
        (str(learning_resources[0].get("target_career")) if learning_resources and learning_resources[0].get("target_career") else "No recommendation yet")
    )
    focus_skills = skills

    # Page-scoped styling: no global theme or sidebar styles are changed.
    st.markdown("""
    <style>
    .parent-dash-hero{display:flex;align-items:center;justify-content:space-between;gap:22px;min-height:130px;padding:25px 30px;margin:4px 0 22px;border-radius:22px;border:1px solid rgba(48,170,220,.32);background:linear-gradient(105deg,#211b5b 0%,#263c91 52%,#087eaa 100%);box-shadow:0 12px 28px rgba(0,0,0,.16);overflow:hidden}
    .parent-dash-hero-title{font-size:32px!important;line-height:1.16;font-weight:900;color:#fff!important;margin:0 0 9px}
    .parent-dash-hero-sub{font-size:14px!important;line-height:1.5;color:#edf6ff!important;margin:0}
    .parent-dash-hero-art{width:170px;min-width:135px;height:105px;display:flex;align-items:center;justify-content:center}
    .parent-dash-hero-art svg{width:100%;height:100%;filter:drop-shadow(0 8px 12px rgba(0,0,0,.2))}
    .parent-dash-kpi{height:82px;padding:13px 15px;border-radius:16px;border:1px solid rgba(50,143,210,.48);background:linear-gradient(135deg,rgba(27,53,99,.96),rgba(13,43,75,.96));display:flex;align-items:center;gap:12px;color:#fff}
    .parent-dash-kpi-icon{width:46px;height:46px;flex:0 0 46px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:29px;background:linear-gradient(135deg,#743dd2,#4b38b6)}
    .parent-dash-kpi-label{font-size:17px;font-weight:850;color:#e5f0ff;margin-bottom:6px}
    .parent-dash-kpi-value{font-size:31px;line-height:1.2;font-weight:900;color:#fff;overflow-wrap:anywhere}
    .parent-dash-kpi-value.small{font-size:19px;line-height:1.3}
    .parent-dash-kpi.success{background:linear-gradient(135deg,rgba(8,91,89,.9),rgba(11,62,75,.96));border-color:rgba(18,183,160,.4)}
    .parent-dash-kpi.success .parent-dash-kpi-icon{background:#087e78}
    .parent-dash-kpi.success .parent-dash-kpi-value{color:#69f0c4}
    .parent-dash-panel{height:100%;padding:16px 17px;border-radius:18px;border:1px solid rgba(48,133,202,.42);background:linear-gradient(145deg,rgba(24,48,87,.96),rgba(13,43,72,.96));color:#fff}
    .parent-dash-panel-title{font-size:23px;font-weight:900;color:#fff;margin:0 0 5px}
    .parent-dash-panel-sub{font-size:15px;color:#c9d9ee;line-height:1.45;margin-bottom:14px}
    .parent-dash-skill{display:grid;grid-template-columns:128px minmax(80px,1fr) 36px;gap:10px;align-items:center;margin:14px 0;color:#f5f8ff;font-size:12px;font-weight:750}
    .parent-dash-track{height:13px;border-radius:20px;background:#345b80;overflow:hidden}
    .parent-dash-fill{height:100%;border-radius:20px;background:linear-gradient(90deg,#19c9e5,#9850f3)}
    .parent-dash-skill-value{text-align:right;font-weight:900;font-size:16px}
    .parent-dash-career{display:flex;align-items:center;gap:14px;padding:16px;border-radius:15px;border:1px solid rgba(143,75,240,.6);background:linear-gradient(110deg,rgba(66,35,137,.72),rgba(20,54,103,.92));margin:8px 0 13px}
    .parent-dash-career-icon{font-size:30px;color:#16d5ec}
    .parent-dash-career-name{font-size:23px;font-weight:900;color:#fff;line-height:1.25}
    .parent-dash-pill{display:inline-block;margin-top:8px;padding:5px 12px;border-radius:20px;background:linear-gradient(90deg,#8745ed,#6240cb);font-size:10px;font-weight:850;color:white}
    .parent-dash-chip{display:inline-block;padding:8px 13px;margin:4px 4px 0 0;border:1px solid rgba(35,174,221,.48);border-radius:20px;background:rgba(13,68,107,.45);font-size:13px;font-weight:800;color:#e7f5ff}
    .parent-dash-learning{display:flex;align-items:center;gap:18px;min-height:120px}
    .parent-dash-donut{width:116px;height:116px;flex:0 0 116px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:conic-gradient(#18c9e2 0 {score}%,#6e42c7 {score}% 100%)}
    .parent-dash-donut-inner{width:88px;height:88px;border-radius:50%;background:#142e55;display:flex;flex-direction:column;align-items:center;justify-content:center;color:white}
    .parent-dash-donut-value{font-size:24px;font-weight:900}
    .parent-dash-donut-label{font-size:10px;color:#d9e8fb;font-weight:700}
    .parent-dash-learning-stat{border-left:2px solid #188cb8;padding-left:15px;color:#fff}
    .parent-dash-learning-stat strong{display:block;font-size:20px;color:#fff}
    .parent-dash-learning-stat span{font-size:11px;color:#cbdcf0}
    .parent-dash-activity{display:flex;align-items:center;gap:12px;padding:10px 0;border-top:1px solid rgba(155,185,222,.15);color:#fff}
    .parent-dash-activity-icon{width:40px;height:40px;flex:0 0 40px;border-radius:50%;background:rgba(66,111,167,.45);display:flex;align-items:center;justify-content:center;font-size:19px}
    .parent-dash-activity-title{font-size:16px;font-weight:850;color:#fff}
    .parent-dash-activity-copy{font-size:14px;color:#cbdcf0;margin-top:3px}
    .parent-dash-activity-time{margin-left:auto;font-size:12px;font-weight:750;color:#e0edff;background:rgba(84,126,177,.32);border:1px solid rgba(147,184,225,.22);border-radius:18px;padding:7px 10px;white-space:nowrap}
    .st-key-parent_dash_profile button,.st-key-parent_dash_assessment button,.st-key-parent_dash_learning button,.st-key-parent_dash_progress button{background:linear-gradient(100deg,#5145e5,#087fae)!important;color:#fff!important;border:1px solid rgba(64,211,235,.65)!important;border-radius:12px!important;font-weight:800!important;min-height:43px}
    .st-key-parent_dash_profile button:hover,.st-key-parent_dash_assessment button:hover,.st-key-parent_dash_learning button:hover,.st-key-parent_dash_progress button:hover{background:linear-gradient(100deg,#6658f3,#0798c2)!important;color:#fff!important;border-color:#75e7f4!important}
    @media(max-width:850px){.parent-dash-hero{padding:20px}.parent-dash-hero-title{font-size:26px!important}.parent-dash-hero-art{width:110px;min-width:90px}.parent-dash-skill{grid-template-columns:105px minmax(60px,1fr) 32px}.parent-dash-kpi{padding:10px;gap:8px}.parent-dash-kpi-icon{width:38px;height:38px;flex-basis:38px}}
    @media(max-width:600px){.parent-dash-hero-art{display:none}.parent-dash-kpi{height:auto;min-height:78px}.parent-dash-learning{flex-wrap:wrap}}
    </style>
    """, unsafe_allow_html=True)

    first_name = parent_name.split()[0] if parent_name else "Parent"
    st.markdown(f"""
    <div class="parent-dash-hero">
      <div>
        <div class="parent-dash-hero-title">Welcome, {_escape(first_name)} 👋</div>
        <p class="parent-dash-hero-sub">Track your child's learning progress, skill development and career preparation.</p>
      </div>
      <div class="parent-dash-hero-art" aria-hidden="true">
        <svg viewBox="0 0 220 135" xmlns="http://www.w3.org/2000/svg">
          <circle cx="160" cy="66" r="58" fill="#fff" opacity=".10"/>
          <circle cx="160" cy="66" r="42" fill="none" stroke="#b9f3ff" stroke-width="4"/>
          <circle cx="160" cy="66" r="27" fill="none" stroke="#80e7f5" stroke-width="4"/>
          <circle cx="160" cy="66" r="11" fill="#9a55ef"/>
          <path d="M28 93 L76 25 L124 93 Z" fill="#18c9e2" opacity=".95"/>
          <path d="M48 82 L76 42 L104 82 Z" fill="#fff" opacity=".88"/>
          <rect x="50" y="96" width="53" height="25" rx="7" fill="#152d5a" stroke="#b9f3ff" stroke-width="2"/>
          <path d="M62 108h29M62 114h20" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
          <path d="M119 112c8-14 24-14 32 0" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/>
          <circle cx="135" cy="96" r="9" fill="#ffd7b9"/>
        </svg>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Four headline metrics.
    kpi_items = [
        ("🎯", "Overall Score", f"{safe_percentage(percentage):.0f}%" if latest else "—", ""),
        ("📊", "Assessments", str(assessment_count), ""),
        ("🕒", "Latest Assessment", latest_date, "small"),
        ("↗", "Progress", progress_status, "success"),
    ]
    kpi_cols = st.columns(4, gap="small")
    for col, (icon, label, value, extra) in zip(kpi_cols, kpi_items):
        with col:
            st.markdown(
                f'<div class="parent-dash-kpi {extra}"><div class="parent-dash-kpi-icon">{icon}</div>'
                f'<div><div class="parent-dash-kpi-label">{label}</div>'
                f'<div class="parent-dash-kpi-value {"small" if label == "Latest Assessment" else ""}">{_escape(value)}</div></div></div>',
                unsafe_allow_html=True
            )

    st.write("")
    left, right = st.columns([1.12, 1], gap="medium")

    # Skill performance panel.
    with left:
        st.markdown(
            '<div class="parent-dash-panel"><div class="parent-dash-panel-title">🧠 Skill Performance</div>'
            '<div class="parent-dash-panel-sub">Latest assessment scores across key skills.</div>',
            unsafe_allow_html=True
        )
        skill_icons = {
            "Python": "🐍", "SQL": "🗄️", "DSA": "🧩",
            "Machine Learning": "🤖", "Problem Solving": "💡"
        }
        for skill in skills:
            value = skill_values[skill]
            st.markdown(
                f'<div class="parent-dash-skill"><div>{skill_icons[skill]} {_escape(skill)}</div>'
                f'<div class="parent-dash-track"><div class="parent-dash-fill" style="width:{value:.1f}%"></div></div>'
                f'<div class="parent-dash-skill-value">{value:.0f}%</div></div>',
                unsafe_allow_html=True
            )
        st.markdown('</div>', unsafe_allow_html=True)

    # Career recommendation panel.
    with right:
        st.markdown(
            '<div class="parent-dash-panel"><div class="parent-dash-panel-title">🏆 Career Recommendation</div>'
            '<div class="parent-dash-panel-sub">A career direction based on the latest saved career guidance.</div>',
            unsafe_allow_html=True
        )
        match_badge = (
            f'<span class="parent-dash-pill">🎯 {best_match:.0f}% Match</span>'
            if best_match is not None else
            '<span class="parent-dash-pill">Career guidance not generated</span>'
        )
        st.markdown(
            f'<div class="parent-dash-career"><div class="parent-dash-career-icon">▣</div>'
            f'<div><div class="parent-dash-career-name">{_escape(recommended_name)}</div>{match_badge}</div></div>'
            '<div style="font-size:12px;font-weight:850;color:#f1f6ff;margin:8px 0 5px">Key Skills to Focus</div>'
            + ''.join(f'<span class="parent-dash-chip">{_escape(skill)}</span>' for skill in focus_skills)
            + '</div>',
            unsafe_allow_html=True
        )

    st.write("")
    lower_left, lower_right = st.columns([0.9, 1.35], gap="medium")

    # Learning progress summary, based on recorded skill scores (not invented task counts).
    with lower_left:
        st.markdown(
            '<div class="parent-dash-panel"><div class="parent-dash-panel-title">📚 Learning Progress</div>'
            '<div class="parent-dash-panel-sub">A snapshot of the student’s recorded skill development.</div>',
            unsafe_allow_html=True
        )
        donut_score = int(round(average_skill))
        st.markdown(
            f'<div class="parent-dash-learning"><div class="parent-dash-donut" style="background:conic-gradient(#18c9e2 0 {donut_score}%,#6e42c7 {donut_score}% 100%)">'
            f'<div class="parent-dash-donut-inner"><div class="parent-dash-donut-value">{donut_score}%</div>'
            '<div class="parent-dash-donut-label">Avg. skill score</div></div></div>'
            f'<div class="parent-dash-learning-stat"><strong>{len([v for v in skill_values.values() if v > 0])} / {len(skills)}</strong>'
            '<span>Skills with recorded scores</span><br><br>'
            f'<strong>{len(learning_resources)}</strong><span>Saved learning plans</span></div></div>'
            '</div>',
            unsafe_allow_html=True
        )

    # Recent activity from saved records.
    with lower_right:
        st.markdown(
            '<div class="parent-dash-panel"><div class="parent-dash-panel-title">🕒 Recent Activity</div>'
            '<div class="parent-dash-panel-sub">Latest recorded assessment and learning-plan activity.</div>',
            unsafe_allow_html=True
        )
        if latest:
            activity_date = latest_date
            st.markdown(
                '<div class="parent-dash-activity"><div class="parent-dash-activity-icon">▣</div>'
                '<div><div class="parent-dash-activity-title">Assessment Attempted</div>'
                f'<div class="parent-dash-activity-copy">Latest recorded assessment ({safe_percentage(percentage):.0f}% score)</div></div>'
                f'<div class="parent-dash-activity-time">{_escape(activity_date)}</div></div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div class="parent-dash-activity"><div class="parent-dash-activity-icon">▣</div>'
                '<div><div class="parent-dash-activity-title">No assessment activity yet</div>'
                '<div class="parent-dash-activity-copy">Assessment results will appear here after the student completes an assessment.</div></div></div>',
                unsafe_allow_html=True
            )

        if learning_resources:
            plan = learning_resources[0]
            plan_date = plan.get("created_at")
            try:
                plan_date = format_date(plan_date) if plan_date else "Learning Plan"
            except Exception:
                plan_date = str(plan_date)
            st.markdown(
                '<div class="parent-dash-activity"><div class="parent-dash-activity-icon">📖</div>'
                '<div><div class="parent-dash-activity-title">Learning Plan Updated</div>'
                '<div class="parent-dash-activity-copy">A saved learning plan is available for the student.</div></div>'
                f'<div class="parent-dash-activity-time">{_escape(str(plan_date))}</div></div>',
                unsafe_allow_html=True
            )
        elif progress_records:
            st.markdown(
                '<div class="parent-dash-activity"><div class="parent-dash-activity-icon">📈</div>'
                '<div><div class="parent-dash-activity-title">Skill Progress Recorded</div>'
                '<div class="parent-dash-activity-copy">Saved skill progress is available for review.</div></div></div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div class="parent-dash-activity"><div class="parent-dash-activity-icon">📚</div>'
                '<div><div class="parent-dash-activity-title">No learning activity yet</div>'
                '<div class="parent-dash-activity-copy">A learning-plan update will appear here when one is saved.</div></div></div>',
                unsafe_allow_html=True
            )
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    action_cols = st.columns(4, gap="medium")
    actions = [
        ("🎓 View Student Profile", "parent_student", "parent_dash_profile"),
        ("▦ View Assessments", "parent_assessment", "parent_dash_assessment"),
        ("📖 View Learning Plan", "parent_learning", "parent_dash_learning"),
        ("↗ View Progress", "parent_progress", "parent_dash_progress"),
    ]
    for col, (label, page, key) in zip(action_cols, actions):
        with col:
            if st.button(label, key=key, use_container_width=True):
                go_to(page)






# =========================================================
# LOGIN PAGE
# =========================================================

def login_page():

    left, right = st.columns(
        [1.25, 0.85],
        gap="large"
    )

    with left:

        html(
            """
            <div class="hero">

                <div class="sp-auth-brand">
                    <div class="sp-auth-brand-mark">🎓</div>
                    <div class="sp-auth-brand-copy">
                        <div class="sp-auth-brand-name">SkillPath <span>AI</span></div>
                        <div class="sp-auth-brand-tagline">SKILL ASSESSMENT &amp; CAREER GUIDANCE</div>
                    </div>
                </div>

                <div class="badge">
                    ✨ AI-POWERED CAREER PLATFORM
                </div>

                <div class="hero-title">
                    Discover your<br>
                    <span>career path.</span>
                </div>

                <div class="hero-description">
                    Assess your technical skills, understand your
                    strengths, discover suitable career paths and
                    follow a personalized learning roadmap.
                </div>

                <div class="feature-row">

                    <div class="feature-chip">
                        📝 Skill Assessment
                    </div>

                    <div class="feature-chip">
                        🎯 Career Guidance
                    </div>

                    <div class="feature-chip">
                        📊 Skill Analysis
                    </div>

                    <div class="feature-chip">
                        📚 Learning Plan
                    </div>

                    <div class="feature-chip">
                        👨‍👩‍👦 Parent Monitoring
                    </div>

                </div>

            </div>
            """
        )

    with right:

        with st.container(
            border=True
        ):

            html(
                """
                <div class="login-heading">
                    Welcome back 👋
                </div>

                <div class="login-description">
                    Sign in to continue your career journey.
                </div>
                """
            )

            login_type = st.radio(
                "Login as",
                [
                    "👨‍🎓 Student",
                    "👨‍👩‍👦 Parent"
                ],
                horizontal=True,
                label_visibility="collapsed"
            )

            # =================================================
            # STUDENT
            # =================================================

            if login_type == "👨‍🎓 Student":

                action = st.radio(
                    "Account",
                    [
                        "Login",
                        "Create Account"
                    ],
                    horizontal=True
                )

                # ---------------------------------------------
                # STUDENT LOGIN
                # ---------------------------------------------

                if action == "Login":

                    email = st.text_input(
                        "Email",
                        key="student_login_email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        key="student_login_password"
                    )

                    if st.button(
                        "Sign In →",
                        type="primary",
                        use_container_width=True
                    ):

                        if (
                            not email
                            or not password
                        ):

                            st.warning(
                                "Please enter your email and password."
                            )

                        elif not is_valid_email(email):

                            st.error(
                                "❌ Invalid email address. "
                                "Please enter a valid email such as example@gmail.com."
                            )

                        else:

                            student = students_collection.find_one(
                                {"email": email.lower().strip()}
                            )

                            if student and verify_password(password, student.get("password")):
                                if not student.get("password", "").startswith("pbkdf2_sha256$"):
                                    upgraded_hash = hash_password(password)
                                    students_collection.update_one(
                                        {"_id": student["_id"]},
                                        {"$set": {"password": upgraded_hash}}
                                    )
                                    student["password"] = upgraded_hash
                                create_persistent_login("student", student)

                                st.session_state[
                                    "logged_in"
                                ] = True

                                st.session_state[
                                    "user_type"
                                ] = "student"

                                st.session_state[
                                    "student"
                                ] = student

                                st.session_state[
                                    "page"
                                ] = "dashboard"

                                st.rerun()

                            else:

                                st.error(
                                    "Invalid email or password."
                                )

                # ---------------------------------------------
                # STUDENT REGISTRATION
                # ---------------------------------------------

                else:

                    st.markdown(
                        "### Create Student Account"
                    )

                    name = st.text_input(
                        "Full Name",
                        key="register_name"
                    )

                    email = st.text_input(
                        "Email",
                        key="register_email"
                    )

                    password = st.text_input(
                        "Create Password",
                        type="password",
                        key="register_password"
                    )
                    st.caption(
                        "Use at least 12 characters, including uppercase, "
                        "lowercase, a number and a special character."
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        key="register_confirm_password"
                    )

                    branch = st.selectbox(
                        "Branch",
                        [
                            "Computer Science and Engineering",
                            "Information Science",
                            "Electronics and Communication",
                            "Mechanical Engineering",
                            "Civil Engineering",
                            "Electrical Engineering",
                            "Other"
                        ],
                        key="register_branch"
                    )

                    semester = st.selectbox(
                        "Semester",
                        [
                            "1",
                            "2",
                            "3",
                            "4",
                            "5",
                            "6",
                            "7",
                            "8"
                        ],
                        key="register_semester"
                    )

                    phone = st.text_input(
                        "Phone Number",
                        key="register_phone"
                    )

                    if st.button(
                        "Create Account →",
                        type="primary",
                        use_container_width=True
                    ):

                        if (
                            not name
                            or not email
                            or not password
                            or not confirm_password
                        ):

                            st.warning(
                                "Please fill all required fields."
                            )

                        elif not is_valid_email(email):

                            st.error(
                                "❌ Invalid email address. "
                                "Please enter a valid email such as example@gmail.com."
                            )

                        elif not phone_is_valid(phone):

                            st.error(
                                "Phone number must contain exactly 10 digits "
                                "with no spaces or country code."
                            )

                        elif password != confirm_password:

                            st.error(
                                "Passwords do not match."
                            )

                        elif not is_strong_password(password):

                            st.error(
                                "Use at least 12 characters with uppercase, "
                                "lowercase, a number and a special character."
                            )

                        else:

                            clean_email = (
                                email.lower().strip()
                            )

                            existing = students_collection.find_one(
                                {
                                    "email":
                                        clean_email
                                }
                            )

                            if existing:

                                st.error(
                                    "An account with this email already exists."
                                )

                            else:

                                students_collection.insert_one(
                                    {
                                        "name":
                                            name.strip(),

                                        "email":
                                            clean_email,

                                        "password":
                                            hash_password(
                                                password
                                            ),

                                        "branch":
                                            branch,

                                        "semester":
                                            semester,

                                        "phone":
                                            phone.strip()
                                    }
                                )

                                st.success(
                                    "Account created successfully. "
                                    "Switch to Login to continue."
                                )

            # =================================================
            # PARENT
            # =================================================

            else:

                action = st.radio(
                    "Parent Account",
                    [
                        "Login",
                        "Create Account"
                    ],
                    horizontal=True,
                    key="parent_account_action"
                )

                # ---------------------------------------------
                # PARENT LOGIN
                # ---------------------------------------------

                if action == "Login":

                    st.markdown(
                        "### Parent Login"
                    )

                    email = st.text_input(
                        "Parent Email",
                        key="parent_login_email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        key="parent_login_password"
                    )

                    if st.button(
                        "Parent Sign In →",
                        type="primary",
                        use_container_width=True
                    ):

                        if (
                            not email
                            or not password
                        ):

                            st.warning(
                                "Please enter your email and password."
                            )

                        elif not is_valid_email(email):

                            st.error(
                                "❌ Invalid email address. "
                                "Please enter a valid email such as example@gmail.com."
                            )

                        else:

                            parent = parents_collection.find_one(
                                {"email": email.lower().strip()}
                            )

                            if parent and verify_password(password, parent.get("password")):
                                if not parent.get("password", "").startswith("pbkdf2_sha256$"):
                                    upgraded_hash = hash_password(password)
                                    parents_collection.update_one(
                                        {"_id": parent["_id"]},
                                        {"$set": {"password": upgraded_hash}}
                                    )
                                    parent["password"] = upgraded_hash
                                create_persistent_login("parent", parent)

                                st.session_state[
                                    "logged_in"
                                ] = True

                                st.session_state[
                                    "user_type"
                                ] = "parent"

                                st.session_state[
                                    "parent"
                                ] = parent

                                st.session_state[
                                    "page"
                                ] = "parent_dashboard"

                                st.rerun()

                            else:

                                st.error(
                                    "Invalid email or password."
                                )

                # ---------------------------------------------
                # PARENT REGISTRATION
                # ---------------------------------------------

                else:

                    st.markdown(
                        "### Create Parent Account"
                    )

                    parent_name = st.text_input(
                        "Parent Full Name",
                        key="parent_register_name"
                    )

                    parent_email = st.text_input(
                        "Parent Email",
                        key="parent_register_email"
                    )

                    parent_password = st.text_input(
                        "Create Password",
                        type="password",
                        key="parent_register_password"
                    )

                    st.caption(
                        "Use at least 12 characters, including uppercase, "
                        "lowercase, a number and a special character."
                    )

                    parent_confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        key="parent_register_confirm_password"
                    )

                    student_email = st.text_input(
                        "Student Email",
                        placeholder="Enter student's registered email",
                        key="parent_student_email"
                    )

                    st.caption(
                        "Enter the same email used by the student during registration."
                    )

                    if st.button(
                        "Create Parent Account →",
                        type="primary",
                        use_container_width=True
                    ):

                        if (
                            not parent_name
                            or not parent_email
                            or not parent_password
                            or not parent_confirm_password
                            or not student_email
                        ):

                            st.warning(
                                "Please fill all required fields."
                            )

                        elif not is_valid_email(parent_email):

                            st.error(
                                "❌ Invalid parent email address. "
                                "Please enter a valid email such as example@gmail.com."
                            )

                        elif not is_valid_email(student_email):

                            st.error(
                                "❌ Invalid student email address. "
                                "Please enter a valid email such as example@gmail.com."
                            )

                        elif (
                            parent_password
                            != parent_confirm_password
                        ):

                            st.error(
                                "Passwords do not match."
                            )

                        elif not is_strong_password(parent_password):

                            st.error(
                                "Use at least 12 characters with uppercase, "
                                "lowercase, a number and a special character."
                            )

                        else:

                            clean_parent_email = (
                                parent_email.lower().strip()
                            )

                            clean_student_email = (
                                student_email.lower().strip()
                            )

                            existing_parent = (
                                parents_collection.find_one(
                                    {
                                        "email":
                                            clean_parent_email
                                    }
                                )
                            )

                            if existing_parent:

                                st.error(
                                    "A parent account with this email already exists."
                                )

                            else:

                                student = (
                                    students_collection.find_one(
                                        {
                                            "email":
                                                clean_student_email
                                        }
                                    )
                                )

                                if not student:

                                    st.error(
                                        "Student account not found. "
                                        "Please check the student's email."
                                    )

                                else:

                                    parents_collection.insert_one(
                                        {
                                            "name":
                                                parent_name.strip(),

                                            "email":
                                                clean_parent_email,

                                            "password":
                                                hash_password(
                                                    parent_password
                                                ),

                                            "student_email":
                                                clean_student_email
                                        }
                                    )

                                    st.success(
                                        "Parent account created successfully. "
                                        "Switch to Login to continue."
                                    )




# =========================================================
# MODULE ROUTER
# =========================================================

def show_module(
    module_name,
    function_names,
    title,
    message
):

    function = load_page_function(
        module_name,
        function_names
    )

    if function:

        function()

    else:

        st.title(
            title
        )

        st.info(
            message
        )


# =========================================================
# RESTORE LOGIN AFTER A PAGE REFRESH
# =========================================================

try:
    restore_persistent_login()
except Exception as auth_error:
    st.error(
        "Unable to restore your login session. Please sign in again. "
        f"Details: {auth_error}"
    )


# =========================================================
# MAIN CONTROLLER
# =========================================================

if st.session_state.get(
    "logged_in",
    False
):

    show_sidebar()

    page = st.session_state.get(
        "page",
        "dashboard"
    )

    # =====================================================
    # PARENT ROUTES
    # =====================================================

    if st.session_state.get(
        "user_type"
    ) == "parent":

        if page == "parent_dashboard":

            parent_dashboard()

        elif page == "parent_student":

            parent_student_profile()

        elif page == "parent_assessment":

            parent_assessment_page()

        elif page == "parent_career":

            parent_career_guidance()

        elif page == "parent_learning":

            parent_learning_plan()

        elif page == "parent_progress":

            parent_progress()

        else:

            go_to(
                "parent_dashboard"
            )

    # =====================================================
    # STUDENT ROUTES
    # =====================================================

    else:

        if page == "dashboard":

            student_dashboard()

        elif page == "assessment_intro":

            assessment_instructions_page()

        elif page == "assessment":

            skill_assessment_page()

        elif page == "career":

            show_module(
                "career_matching",
                [
                    "career_matching_page",
                    "career_guidance_page",
                    "career_page"
                ],
                "🎯 Career Guidance",
                "Career guidance module is not connected."
            )

        elif page == "skills":

            show_module(
                "skill_analysis",
                [
                    "skill_analysis_page",
                    "skills_analysis_page",
                    "skill_page"
                ],
                "📊 Skill Analysis",
                "Skill analysis module is not connected."
            )

        elif page == "learning":

            show_module(
                "learning_plan",
                [
                    "learning_plan_page",
                    "learning_page",
                    "personalized_learning_page"
                ],
                "📚 Learning Plan",
                "Learning plan module is not connected."
            )

        elif page == "progress":

            show_module(
                "progress",
                [
                    "progress_page",
                    "progress_tracking_page",
                    "progress_tracking"
                ],
                "📈 Progress Tracking",
                "Progress module is not connected."
            )

        else:

            go_to(
                "dashboard"
            )
        # Show AI chatbot on all student pages only
        render_chatbot()

else:

    login_page()



# =========================================================
# GLOBAL APP BACKGROUND — SKILLPATH NAVY / PURPLE / CYAN THEME
# =========================================================
st.markdown(
    """
    <style>
    :root {
        --skillpath-navy: #07152F;
        --skillpath-indigo: #29236B;
        --skillpath-cyan: #063C54;
    }

    html,
    body,
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background-color: var(--skillpath-navy) !important;
        background-image:
            radial-gradient(ellipse at 0% 0%, rgba(79, 70, 229, .34) 0%, transparent 42%),
            radial-gradient(ellipse at 100% 8%, rgba(6, 182, 212, .27) 0%, transparent 38%),
            linear-gradient(125deg, #10133F 0%, #07152F 48%, #063247 100%) !important;
        background-attachment: fixed !important;
    }

    [data-testid="stMainBlockContainer"] {
        background-color: transparent !important;
    }

    [data-testid="stHeader"] {
        background: rgba(7, 21, 47, .82) !important;
        backdrop-filter: blur(12px);
    }

    section[data-testid="stSidebar"],
    [data-testid="stSidebar"] > div {
        background: linear-gradient(180deg, #0B142A 0%, #111B3A 58%, #082B3B 100%) !important;
        border-right: 1px solid rgba(129, 140, 248, .22) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
