import html
import math
from datetime import datetime

import pandas as pd
import streamlit as st

from database import progress_collection, assessments_collection


# =====================================================
# CONSTANTS AND HELPERS
# =====================================================

SKILL_ORDER = [
    "Problem Solving",
    "Python",
    "SQL",
    "Machine Learning",
    "DSA",
]

SKILL_ALIASES = {
    "problem solving": "Problem Solving",
    "problem-solving": "Problem Solving",
    "python": "Python",
    "sql": "SQL",
    "machine learning": "Machine Learning",
    "machine_learning": "Machine Learning",
    "ml": "Machine Learning",
    "dsa": "DSA",
    "data structures and algorithms": "DSA",
}


def safe_score(value, default=0.0):
    try:
        score = float(value)
        if not pd.notna(score):
            return default
        return max(0.0, min(100.0, score))
    except (TypeError, ValueError):
        return default


def normalize_skill_scores(scores):
    normalized = {}
    if not isinstance(scores, dict):
        return normalized
    for key, value in scores.items():
        skill = SKILL_ALIASES.get(str(key).strip().lower())
        if skill:
            normalized[skill] = safe_score(value)
    return normalized


def get_latest_progress(student_email):
    return progress_collection.find_one(
        {"student_email": student_email},
        sort=[("updated_at", -1), ("created_at", -1)]
    )


def get_latest_assessment(student_email):
    return assessments_collection.find_one(
        {"student_email": student_email},
        sort=[("completed_at", -1)]
    )


def get_status(current_score, target_score):
    if target_score is not None and current_score >= target_score:
        return "Completed"
    if current_score > 0:
        return "In Progress"
    return "Not Started"


def format_assessment_date(value):
    if not value:
        return "Date unavailable"
    if isinstance(value, datetime):
        return value.strftime("%d %b %Y, %I:%M %p")
    return str(value)


def build_svg_donut(percent):
    percent = max(0, min(100, float(percent)))
    circumference = 2 * math.pi * 76
    dash = circumference * percent / 100
    return f"""
    <svg viewBox="0 0 210 210" role="img" aria-label="Overall target achievement {percent:.0f}%">
      <defs>
        <linearGradient id="donutGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#22d3ee"/>
          <stop offset="100%" stop-color="#a855f7"/>
        </linearGradient>
      </defs>
      <circle cx="105" cy="105" r="76" fill="none" stroke="#263b72" stroke-width="17"/>
      <circle cx="105" cy="105" r="76" fill="none" stroke="url(#donutGrad)"
        stroke-width="17" stroke-linecap="round"
        stroke-dasharray="{dash:.1f} {circumference:.1f}"
        transform="rotate(-90 105 105)"/>
      <text x="105" y="99" text-anchor="middle" fill="#ffffff"
        font-size="31" font-weight="800">{percent:.0f}%</text>
      <text x="105" y="123" text-anchor="middle" fill="#cbd5f5"
        font-size="12">Overall</text>
      <text x="105" y="139" text-anchor="middle" fill="#cbd5f5"
        font-size="12">Achievement</text>
    </svg>
    """


def build_bar_chart(skills):
    width, height = 560, 235
    left, right, top, bottom = 42, 12, 22, 48
    plot_w = width - left - right
    plot_h = height - top - bottom
    count = max(1, len(skills))
    group_w = plot_w / count
    bars = []
    labels = []
    grid = []

    for tick in range(0, 101, 20):
        y = top + plot_h * (1 - tick / 100)
        grid.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" '
            f'stroke="#34466f" stroke-width="1"/>'
            f'<text x="{left-9}" y="{y+4:.1f}" text-anchor="end" '
            f'fill="#aab8d8" font-size="11">{tick}</text>'
        )

    for index, (name, data) in enumerate(skills.items()):
        center = left + group_w * (index + 0.5)
        bar_w = min(25, group_w * 0.27)
        current = safe_score(data["current_score"])
        target = safe_score(data["target_score"] or 0)
        current_h = plot_h * current / 100
        target_h = plot_h * target / 100
        bars.append(
            f'<rect x="{center-bar_w-2:.1f}" y="{top+plot_h-current_h:.1f}" '
            f'width="{bar_w:.1f}" height="{current_h:.1f}" rx="4" fill="#16c5e9"/>'
            f'<rect x="{center+2:.1f}" y="{top+plot_h-target_h:.1f}" '
            f'width="{bar_w:.1f}" height="{target_h:.1f}" rx="4" fill="#a855f7"/>'
        )
        label = html.escape(name)
        if name == "Problem Solving":
            labels.append(
                f'<text x="{center:.1f}" y="{height-27}" text-anchor="middle" '
                f'fill="#dbe6ff" font-size="11">Problem</text>'
                f'<text x="{center:.1f}" y="{height-13}" text-anchor="middle" '
                f'fill="#dbe6ff" font-size="11">Solving</text>'
            )
        elif name == "Machine Learning":
            labels.append(
                f'<text x="{center:.1f}" y="{height-27}" text-anchor="middle" '
                f'fill="#dbe6ff" font-size="11">Machine</text>'
                f'<text x="{center:.1f}" y="{height-13}" text-anchor="middle" '
                f'fill="#dbe6ff" font-size="11">Learning</text>'
            )
        else:
            labels.append(
                f'<text x="{center:.1f}" y="{height-16}" text-anchor="middle" '
                f'fill="#dbe6ff" font-size="11">{label}</text>'
            )

    return f"""
    <svg viewBox="0 0 {width} {height}" style="width:100%;height:auto" role="img"
      aria-label="Current scores compared with career targets">
      {''.join(grid)}
      {''.join(bars)}
      {''.join(labels)}
    </svg>
    """


def build_radar_chart(skills):
    names = list(skills.keys())
    if not names:
        return ""
    cx, cy, radius = 190, 160, 112
    n = len(names)
    angles = [-math.pi / 2 + 2 * math.pi * i / n for i in range(n)]

    def point(angle, value):
        r = radius * max(0, min(100, value)) / 100
        return (cx + r * math.cos(angle), cy + r * math.sin(angle))

    rings = []
    for level in (25, 50, 75, 100):
        pts = [point(a, level) for a in angles]
        rings.append(
            '<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) +
            '" fill="none" stroke="#53658f" stroke-width="1"/>'
        )

    axes = []
    labels = []
    current_pts = []
    target_pts = []
    for i, (name, data) in enumerate(skills.items()):
        angle = angles[i]
        outer = point(angle, 100)
        axes.append(
            f'<line x1="{cx}" y1="{cy}" x2="{outer[0]:.1f}" y2="{outer[1]:.1f}" '
            f'stroke="#53658f" stroke-width="1"/>'
        )
        label_x = cx + (radius + 23) * math.cos(angle)
        label_y = cy + (radius + 23) * math.sin(angle)
        labels.append(
            f'<text x="{label_x:.1f}" y="{label_y:.1f}" text-anchor="middle" '
            f'fill="#e1e9ff" font-size="11">{html.escape(name)}</text>'
        )
        current_pts.append(point(angle, data["current_score"]))
        target_pts.append(point(angle, data["target_score"] or 0))

    current_poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in current_pts)
    target_poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in target_pts)
    current_dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#22d3ee"/>'
        for x, y in current_pts
    )
    target_dots = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#e9a8ff"/>'
        for x, y in target_pts
    )

    return f"""
    <svg viewBox="0 0 380 330" style="width:100%;height:auto" role="img"
      aria-label="Radar chart of current scores and career targets">
      {''.join(rings)}{''.join(axes)}
      <polygon points="{target_poly}" fill="#a855f7" fill-opacity=".22"
        stroke="#b45cff" stroke-width="2.5"/>
      <polygon points="{current_poly}" fill="#06b6d4" fill-opacity=".22"
        stroke="#22d3ee" stroke-width="2.5"/>
      {current_dots}{target_dots}{''.join(labels)}
    </svg></div>
    """


def render_activity_section(progress_data):
    activities = progress_data.get("learning_activities", {})
    if not isinstance(activities, dict) or not activities:
        st.info("No learning activities are saved yet. Save a Learning Plan to track activity completion.")
        return

    total = sum(len(items) for items in activities.values() if isinstance(items, list))
    completed = sum(
        1
        for items in activities.values() if isinstance(items, list)
        for item in items if isinstance(item, dict) and item.get("completed", False)
    )
    percent = round(completed / total * 100) if total else 0

    st.markdown(
        f"""
        <div class="sp-card activity-card">
          <div class="sp-card-title"><span class="sp-icon cyan">▱</span>Learning Activity Completion</div>
          <div class="sp-muted">Track your completed topics and mini projects.</div>
          <div class="activity-progress-row">
            <div class="activity-track"><div style="width:{percent}%"></div></div>
            <strong>{completed} / {total}</strong>
          </div>
          <div class="sp-muted">{percent}% Completed</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.expander("View and update learning activities", expanded=False):
        changed = False
        updated = {}
        for skill, items in activities.items():
            if not isinstance(items, list):
                continue
            st.markdown(f"**{skill}**")
            updated_items = []
            for index, item in enumerate(items):
                if not isinstance(item, dict):
                    continue
                title = item.get("title", "Learning activity")
                activity_type = item.get("activity_type", "Learning activity")
                key = f"activity_{progress_data['_id']}_{skill}_{index}"
                checked = st.checkbox(
                    f"{activity_type}: {title}",
                    value=bool(item.get("completed", False)),
                    key=key
                )
                new_item = dict(item)
                if checked != bool(item.get("completed", False)):
                    changed = True
                new_item["completed"] = checked
                updated_items.append(new_item)
            updated[skill] = updated_items

        if st.button("Save Learning Activity Progress", use_container_width=True):
            try:
                total_now = sum(len(items) for items in updated.values())
                completed_now = sum(
                    1 for items in updated.values()
                    for item in items if item.get("completed", False)
                )
                progress_collection.update_one(
                    {"_id": progress_data["_id"]},
                    {"$set": {
                        "learning_activities": updated,
                        "activity_completion_percent": (
                            round(completed_now / total_now * 100) if total_now else 0
                        ),
                        "updated_at": datetime.now()
                    }}
                )
                st.success("Learning activity progress saved.")
                st.rerun()
            except Exception as error:
                st.error(f"Unable to save learning activity progress: {error}")


# =====================================================
# PAGE
# =====================================================

def progress_page():
    student = st.session_state.get("student")
    if not student or not student.get("email"):
        st.warning("Please login first.")
        return

    email = student["email"]
    progress_data = get_latest_progress(email)

    if not progress_data:
        st.warning("No saved learning progress was found.")
        st.info("Save a learning plan to start tracking your progress.")
        if st.button("📚 Go to Learning Plan", use_container_width=True):
            st.session_state["page"] = "learning"
            st.rerun()
        return

    saved_skills = progress_data.get("skills", {})
    if not isinstance(saved_skills, dict) or not saved_skills:
        st.warning("This progress record does not contain valid skill data. Please save a learning plan again.")
        return

    # Pull the latest completed assessment. Current scores on this page are
    # always derived from this assessment, not from manual score entry.
    latest_assessment = get_latest_assessment(email)
    assessment_scores = normalize_skill_scores(
        latest_assessment.get("scores", {}) if latest_assessment else {}
    )
    assessment_date = (
        latest_assessment.get("completed_at") if latest_assessment else None
    )

    skills = {}
    for raw_skill, raw_data in saved_skills.items():
        skill = SKILL_ALIASES.get(str(raw_skill).strip().lower(), raw_skill)
        if not isinstance(raw_data, dict):
            raw_data = {}

        old_current = safe_score(
            raw_data.get("current_score", raw_data.get("initial_score", 0))
        )
        initial = safe_score(
            raw_data.get("initial_score", old_current)
        )
        target_value = raw_data.get("target_score")
        target = safe_score(target_value) if target_value is not None else None

        # Latest assessment score wins whenever the assessment contains this domain.
        current = assessment_scores.get(skill, old_current)
        gap = max(0.0, target - current) if target is not None else None

        skills[skill] = {
            **raw_data,
            "initial_score": initial,
            "current_score": current,
            "target_score": target,
            "gap": gap,
            "status": get_status(current, target),
        }

    # Ensure the chart uses the consistent five assessment domains.
    ordered_skills = {}
    for skill in SKILL_ORDER:
        if skill in skills:
            ordered_skills[skill] = skills[skill]
    for skill, data in skills.items():
        if skill not in ordered_skills:
            ordered_skills[skill] = data
    skills = ordered_skills

    # Synchronize assessment-derived scores into the existing progress document.
    # Baseline and activity completion are deliberately preserved.
    if assessment_scores:
        try:
            progress_collection.update_one(
                {"_id": progress_data["_id"]},
                {"$set": {
                    "skills": skills,
                    "last_assessment_at": assessment_date,
                    "last_assessment_id": latest_assessment.get("_id"),
                    "updated_at": datetime.now(),
                }}
            )
            progress_data["skills"] = skills
            progress_data["last_assessment_at"] = assessment_date
        except Exception as error:
            st.warning(f"Could not synchronize the latest assessment: {error}")

    total_skills = len(skills)
    completed = sum(1 for data in skills.values() if data["status"] == "Completed")
    improved = sum(
        1 for data in skills.values()
        if data["current_score"] > data["initial_score"]
    )
    avg_change = (
        sum(data["current_score"] - data["initial_score"] for data in skills.values())
        / total_skills if total_skills else 0
    )
    target_progress = [
        min(100.0, data["current_score"] / data["target_score"] * 100)
        for data in skills.values()
        if data["target_score"] is not None and data["target_score"] > 0
    ]
    achievement = (
        round(sum(target_progress) / len(target_progress))
        if target_progress else 0
    )

    target_career = progress_data.get("target_career", "Not selected")
    assessment_label = (
        format_assessment_date(assessment_date)
        if latest_assessment else "No assessment submitted yet"
    )

    # =================================================
    # PREMIUM DARK DASHBOARD STYLING
    # =================================================
    st.markdown("""
    <style>
    .stApp {
      background:
        radial-gradient(ellipse at 88% 8%, rgba(9,132,169,.22), transparent 38%),
        radial-gradient(ellipse at 12% 10%, rgba(91,48,190,.24), transparent 42%),
        linear-gradient(135deg,#080f2b 0%,#0b1734 55%,#071b30 100%);
    }
    .block-container {max-width:1500px;padding-top:2rem;padding-bottom:3rem;}
    .sp-hero {display:flex;justify-content:space-between;align-items:center;gap:22px;margin:0 0 26px;}
    .sp-hero-left {display:flex;align-items:center;gap:16px;}
    .sp-hero-icon {font-size:42px;filter:drop-shadow(0 0 14px #8b5cf6);}
    .sp-title {font-size:clamp(26px,3vw,38px);font-weight:850;color:#f4eaff;line-height:1.1;}
    .sp-subtitle {color:#c2cce7;font-size:14px;margin-top:8px;}
    .sp-goal {min-width:300px;padding:17px 22px;border:1px solid #7652dd;border-radius:18px;
      background:linear-gradient(120deg,rgba(36,48,112,.88),rgba(29,32,83,.72));
      box-shadow:0 0 25px rgba(113,65,230,.16);}
    .sp-goal small {color:#c5cbea;font-size:12px;}
    .sp-goal strong {display:block;color:#fff;font-size:16px;margin-top:5px;}
    .sp-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin:18px 0 20px;}
    .sp-metric {padding:18px 20px;border:1px solid #3e5cb0;border-radius:18px;
      background:linear-gradient(140deg,rgba(22,42,91,.94),rgba(13,30,66,.92));
      box-shadow:inset 0 1px 0 rgba(255,255,255,.04),0 8px 24px rgba(0,0,0,.12);}
    .sp-metric:nth-child(2){border-color:#16b8e7;}
    .sp-metric:nth-child(3){border-color:#a855f7;}
    .sp-metric:nth-child(4){border-color:#b45cff;}
    .sp-metric-label {color:#d9e4ff;font-size:13px;font-weight:650;}
    .sp-metric-value {font-size:29px;font-weight:850;color:white;margin-top:7px;}
    .sp-metric-icon {font-size:25px;margin-right:9px;}
    .sp-row {display:grid;grid-template-columns: .92fr 1.08fr;gap:18px;margin-bottom:18px;}
    .sp-row-equal {display:grid;grid-template-columns:1.12fr .88fr;gap:18px;margin-bottom:18px;}
    .sp-card {height:100%;padding:20px;border-radius:20px;border:1px solid #3b4f9b;
      background:linear-gradient(145deg,rgba(17,32,73,.96),rgba(8,25,54,.96));
      box-shadow:0 12px 28px rgba(0,0,0,.16),inset 0 1px 0 rgba(255,255,255,.04);}
    .sp-card-title {font-size:18px;font-weight:800;color:#f4edff;margin-bottom:12px;}
    .sp-icon {font-size:22px;margin-right:9px;}
    .sp-icon.cyan {color:#22d3ee;}
    .sp-icon.purple {color:#c084fc;}
    .sp-muted {color:#d5def5 !important;font-size:13px;}\n.sp-skill, .sp-skill * {color:#e8efff;}\n.sp-skill .sp-muted {color:#cbd7f2 !important;}\n.sp-skill .sp-score {color:#ffffff !important;}\n.sp-skill .sp-callout {color:#eef4ff !important;}
    .sp-donut-layout {display:flex;align-items:center;justify-content:space-around;gap:10px;}
    .sp-donut {width:min(48%,220px);}
    .sp-status {flex:1;min-width:150px;}
    .sp-status-line {display:flex;justify-content:space-between;gap:10px;padding:13px 2px;
      color:#e4eaff;border-bottom:1px solid rgba(121,145,205,.24);font-size:13px;}
    .sp-legend {display:flex;justify-content:center;gap:22px;color:#e0e8ff;font-size:12px;margin-top:5px;}
    .sp-dot {display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;}
    .sp-skill-list {display:grid;grid-template-columns:1fr 1fr;gap:14px;}
    .sp-skill {padding:15px;border:1px solid rgba(79,107,177,.35);border-radius:14px;
      background:rgba(12,27,59,.62);}
    .sp-skill h4 {color:#f5efff !important;margin:0 0 12px;font-size:15px;font-weight:800;}
    .sp-score {font-size:27px;font-weight:850;color:#fff;}
    .sp-track,.activity-track {height:8px;background:#243a6a;border-radius:99px;overflow:hidden;margin:10px 0;}
    .sp-track div,.activity-track div {height:100%;border-radius:99px;background:linear-gradient(90deg,#16c5e9,#a855f7);}
    .sp-callout {padding:11px 13px;background:rgba(34,87,151,.23);border-radius:9px;color:#e1eaff;font-size:12px;margin-top:10px;}
    .activity-card {margin-bottom:18px;}
    .activity-progress-row {display:flex;align-items:center;gap:16px;margin:16px 0 8px;}
    .activity-track {flex:1;height:13px;margin:0;}
    .activity-progress-row strong {font-size:18px;color:#fff;white-space:nowrap;}\n
    div[data-testid="stExpander"] details,
    div[data-testid="stExpander"] details > summary,
    div[data-testid="stExpander"] div[data-testid="stExpanderDetails"],
    div[data-testid="stExpander"] div[data-testid="stVerticalBlock"] {
      background:linear-gradient(145deg,#111f49 0%,#0b1b3b 100%) !important;
      color:#e8efff !important;
      border-color:#394f91 !important;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] label,
    div[data-testid="stExpander"] label p,
    div[data-testid="stExpander"] span {
      color:#e8efff !important;
    }
    div[data-testid="stExpander"] input {accent-color:#8b5cf6;}


    .st-key-progress_bottom_navigation [data-testid="stBaseButton-primary"],
    .st-key-progress_bottom_navigation [data-testid="stButton"] button,
    .st-key-progress_bottom_navigation button {
      background: linear-gradient(100deg,#4F46E5 0%,#2563EB 55%,#0891B2 100%) !important;
      color: #FFFFFF !important;
      -webkit-text-fill-color: #FFFFFF !important;
      border: 1px solid rgba(103,232,249,.35) !important;
      border-radius: 12px !important;
      min-height: 48px !important;
      padding: .65rem 1rem !important;
      font-size: 14px !important;
      font-weight: 700 !important;
      opacity: 1 !important;
      box-shadow: 0 6px 18px rgba(8,145,178,.16) !important;
    }
    .st-key-progress_bottom_navigation [data-testid="stBaseButton-primary"] *,
    .st-key-progress_bottom_navigation [data-testid="stButton"] button *,
    .st-key-progress_bottom_navigation button * {
      color: #FFFFFF !important;
      -webkit-text-fill-color: #FFFFFF !important;
      opacity: 1 !important;
    }
    .st-key-progress_bottom_navigation [data-testid="stBaseButton-primary"]:hover,
    .st-key-progress_bottom_navigation [data-testid="stButton"] button:hover,
    .st-key-progress_bottom_navigation button:hover {
      background: linear-gradient(100deg,#6366F1 0%,#3B82F6 55%,#06B6D4 100%) !important;
      border-color: rgba(103,232,249,.55) !important;
      transform: translateY(-1px);
    }

    @media(max-width:900px){
      .sp-grid{grid-template-columns:repeat(2,minmax(0,1fr));}
      .sp-row,.sp-row-equal{grid-template-columns:1fr;}
      .sp-hero{align-items:flex-start;flex-direction:column;}
      .sp-goal{width:100%;}
    }
    @media(max-width:560px){
      .sp-grid,.sp-skill-list{grid-template-columns:1fr;}
      .sp-donut-layout{flex-direction:column;}
      .sp-donut{width:75%;}
    }
    </style>
    """, unsafe_allow_html=True)

    # =================================================
    # HEADER
    # =================================================
    st.markdown(
        f"""
        <div class="sp-hero">
          <div class="sp-hero-left">
            <div class="sp-hero-icon">📈</div>
            <div>
              <div class="sp-title">Progress Tracking</div>
              <div class="sp-subtitle">Track your skill growth, monitor goals, and see how close you are to your target career.</div>
              <div class="sp-muted" style="margin-top:7px">Latest assessment: {html.escape(assessment_label)}</div>
            </div>
          </div>
          <div class="sp-goal">
            <small>🏆 &nbsp; Your Learning Goal</small>
            <strong>{html.escape(str(target_career))}</strong>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =================================================
    # KPI CARDS
    # =================================================
    st.markdown(
        f"""
        <div class="sp-grid">
          <div class="sp-metric"><div class="sp-metric-label"><span class="sp-metric-icon">🎯</span>Target Achievement</div>
            <div class="sp-metric-value">{achievement}%</div></div>
          <div class="sp-metric"><div class="sp-metric-label"><span class="sp-metric-icon">🔵</span>Targets Met</div>
            <div class="sp-metric-value">{completed}/{total_skills}</div></div>
          <div class="sp-metric"><div class="sp-metric-label"><span class="sp-metric-icon">📊</span>Skills Improved</div>
            <div class="sp-metric-value">{improved}/{total_skills}</div></div>
          <div class="sp-metric"><div class="sp-metric-label"><span class="sp-metric-icon">🏅</span>Avg. Score Change</div>
            <div class="sp-metric-value">{avg_change:+.1f} pts</div></div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =================================================
    # OVERALL PROGRESS + BAR CHART
    # =================================================
    col_left, col_right = st.columns([0.94, 1.06], gap="medium")
    with col_left:
        completed_count = completed
        in_progress = sum(1 for data in skills.values() if data["status"] == "In Progress")
        not_started = total_skills - completed_count - in_progress
        st.markdown(
            f"""
            <div class="sp-card">
              <div class="sp-card-title"><span class="sp-icon purple">◉</span>Overall Progress</div>
              <div class="sp-donut-layout">
                <div class="sp-donut">{build_svg_donut(achievement)}</div>
                <div class="sp-status">
                  <div class="sp-status-line"><span>🟩 &nbsp; Completed Skills</span><strong>{completed_count} / {total_skills}</strong></div>
                  <div class="sp-status-line"><span>🔄 &nbsp; In Progress</span><strong>{in_progress}</strong></div>
                  <div class="sp-status-line"><span>⏳ &nbsp; Not Started</span><strong>{not_started}</strong></div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_right:
        st.markdown(
            """
            <div class="sp-card">
              <div class="sp-card-title"><span class="sp-icon purple">◉</span>Skill Progress Overview</div>
              <div class="sp-legend">
                <span><i class="sp-dot" style="background:#16c5e9"></i>Current Score</span>
                <span><i class="sp-dot" style="background:#a855f7"></i>Career Target</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.components.v1.html(
            build_bar_chart(skills),
            height=255,
            scrolling=False
        )

    st.write("")

    # =================================================
    # AUTOMATIC SCORE SOURCE + RADAR CHART
    # =================================================
    col_left, col_right = st.columns([1.12, 0.88], gap="medium")
    with col_left:
        st.markdown(
            """
            <div class="sp-card">
              <div class="sp-card-title"><span class="sp-icon purple">✎</span>Automatic Skill Progress</div>
              <div class="sp-muted">Your current scores are synced from your latest completed Skill Assessment. No manual score entry is required.</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.write("")
        skill_columns = st.columns(2, gap="small")
        for index, (skill, data) in enumerate(skills.items()):
            current = data["current_score"]
            target = data["target_score"]
            target_text = f"{target:.0f}%" if target is not None else "Not set"
            remaining = max(0, target - current) if target is not None else None
            callout = (
                "Career target reached." if remaining == 0
                else f"{remaining:.1f} points remaining to reach the career target."
                if remaining is not None
                else "No career target configured."
            )
            with skill_columns[index % 2]:
                st.markdown(
                    f"""
                    <div class="sp-skill">
                      <h4>{html.escape(skill)}</h4>
                      <div class="sp-muted">Current score</div>
                      <div class="sp-score">{current:.1f}%</div>
                      <div class="sp-track"><div style="width:{current:.1f}%"></div></div>
                      <div class="sp-muted">Career target: {target_text}</div>
                      <div class="sp-callout">{html.escape(callout)}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    with col_right:
        st.markdown(
            f"""
            <div class="sp-card">
              <div class="sp-card-title"><span class="sp-icon cyan">▱</span>Skill-wise Progress</div>
              <div class="sp-legend" style="justify-content:flex-end">
                <span><i class="sp-dot" style="background:#16c5e9"></i>Current Score</span>
                <span><i class="sp-dot" style="background:#a855f7"></i>Career Target</span>
              </div>
              {build_radar_chart(skills)}
            """,
            unsafe_allow_html=True
        )

    st.write("")

    # =================================================
    # LEARNING ACTIVITY + ACHIEVEMENT SUMMARY
    # =================================================
    activity_col, achievement_col = st.columns([1.12, 0.88], gap="medium")
    with activity_col:
        render_activity_section(progress_data)

    with achievement_col:
        if completed:
            achievement_text = (
                f"You have reached the configured career target in "
                f"{completed} out of {total_skills} skills."
            )
        else:
            achievement_text = (
                "Keep practising your priority skills and complete learning activities "
                "to move closer to your career targets."
            )
        reached_names = [
            skill for skill, data in skills.items()
            if data["status"] == "Completed"
        ]
        reached_line = (
            "✅ Career target reached: " + ", ".join(reached_names)
            if reached_names else "🎯 Keep working toward your career targets."
        )
        st.markdown(
            f"""
            <div class="sp-card">
              <div class="sp-card-title"><span class="sp-icon" style="color:#fbbf24">🏆</span>Achievement Summary</div>
              <div style="color:#e0e8ff;font-size:14px;line-height:1.6">{html.escape(achievement_text)}</div>
              <div class="sp-callout" style="background:rgba(5,150,105,.22);border:1px solid rgba(16,185,129,.35);margin-top:18px">
                {html.escape(reached_line)}
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()
    with st.container(key="progress_bottom_navigation"):
        nav1, nav2 = st.columns(2)
        with nav1:
            if st.button("📚 Back to Learning Plan", use_container_width=True):
                st.session_state["page"] = "learning"
                st.rerun()
        with nav2:
            if st.button("⬅️ Back to Dashboard", use_container_width=True):
                st.session_state["page"] = "dashboard"
                st.rerun()
