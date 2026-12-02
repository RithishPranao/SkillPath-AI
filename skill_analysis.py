import html
import math
from datetime import datetime

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import plotly.graph_objects as go

from database import assessments_collection


# ============================================================
# SKILL LEVEL HELPERS
# ============================================================

SKILL_ORDER = [
    "Python",
    "SQL",
    "DSA",
    "Machine Learning",
    "Problem Solving",
]

SKILL_COLORS = {
    "Python": "#8B91FF",
    "SQL": "#35C5E8",
    "DSA": "#35D6B0",
    "Machine Learning": "#A78BFA",
    "Problem Solving": "#F4B860",
}


def get_skill_level(score):
    """Return a simple descriptive level for an assessment score."""
    if score >= 80:
        return "Strong", "You demonstrated strong performance in this assessment area."
    if score >= 60:
        return "Good", "You have a good foundation, with room to improve further."
    if score >= 40:
        return "Developing", "You understand some fundamentals and will benefit from more practice."
    return "Needs focus", "Focus on the fundamentals, guided practice and another assessment."


def _safe_score(value):
    try:
        number = float(value)
        if pd.isna(number):
            return None
        return max(0.0, min(100.0, number))
    except (TypeError, ValueError):
        return None


def _format_date(value):
    if isinstance(value, datetime):
        return value.strftime("%d %b %Y, %I:%M %p")
    try:
        return pd.to_datetime(value).strftime("%d %b %Y, %I:%M %p")
    except Exception:
        return "Date unavailable"



def _render_radar_chart(scores):
    """Render a complete radar chart with Matplotlib so its labels are not clipped."""
    items = [(skill, _safe_score(score) or 0.0) for skill, score in scores.items()]
    if len(items) < 3:
        st.info("A radar chart needs at least three skill domains. The score comparison is available below.")
        return

    labels = [skill for skill, _ in items]
    values = [score for _, score in items]
    angles = [index * 2 * math.pi / len(labels) for index in range(len(labels))]
    closed_angles = angles + angles[:1]
    closed_values = values + values[:1]

    # Keep the radar compact so it fits neatly beside the score breakdown.
    # Extra figure margins keep all five skill labels inside the card.
    fig, ax = plt.subplots(figsize=(3.5, 3.3), subplot_kw={"polar": True}, dpi=110)
    fig.patch.set_facecolor("#142D49")
    ax.set_facecolor("#142D49")
    ax.set_theta_offset(math.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(angles)
    ax.set_xticklabels(labels, color="#F4F8FF", fontsize=8, fontweight="bold")
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(["20", "40", "60", "80", "100"], color="#D5E2F2", fontsize=7)
    ax.set_rlabel_position(0)
    ax.grid(color="#58708D", linewidth=0.8, alpha=0.7)
    ax.spines["polar"].set_color("#58708D")
    ax.plot(closed_angles, closed_values, color="#35D6E8", linewidth=2.2, marker="o", markersize=5.5,
            markerfacecolor="#35D6E8", markeredgecolor="#EAF7FF", markeredgewidth=1.0)
    ax.fill(closed_angles, closed_values, color="#5B8DEF", alpha=0.28)
    ax.tick_params(axis="x", pad=9)
    fig.subplots_adjust(left=0.18, right=0.82, top=0.82, bottom=0.18)

    st.html('<div style="color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;font-size:15px;font-weight:800;margin:0 0 8px 0;">Skill balance radar</div>')
    st.pyplot(fig, use_container_width=False, clear_figure=True)
    plt.close(fig)


def _render_metric_card(label, value, note, accent="#8B91FF", icon="●"):
    st.html(
        f"""
        <div class="spa-metric-card" style="--spa-accent:{accent}">
            <div class="spa-metric-top">
                <span class="spa-metric-label">{html.escape(str(label))}</span>
                <span class="spa-metric-icon">{html.escape(icon)}</span>
            </div>
            <div class="spa-metric-value">{html.escape(str(value))}</div>
            <div class="spa-metric-note">{html.escape(str(note))}</div>
        </div>
        """
    )


def _render_skill_card(skill, score):
    level, description = get_skill_level(score)
    color = SKILL_COLORS.get(skill, "#8B91FF")
    safe_skill = html.escape(str(skill))
    safe_level = html.escape(level)
    safe_description = html.escape(description)
    st.html(
        f"""
        <div class="spa-skill-card" style="--spa-accent:{color}">
            <div class="spa-skill-card-head">
                <div class="spa-skill-name">{safe_skill}</div>
                <span class="spa-level-pill">{safe_level}</span>
            </div>
            <div class="spa-skill-score-row">
                <span class="spa-skill-score">{score:.1f}%</span>
                <span class="spa-skill-out-of">out of 100</span>
            </div>
            <div class="spa-progress-track" role="img" aria-label="{safe_skill} score {score:.1f}%">
                <div class="spa-progress-fill" style="width:{score:.1f}%;background:{color};"></div>
            </div>
            <div class="spa-skill-description">{safe_description}</div>
        </div>
        """
    )


def _render_priority_card(skill, score, priority_number):
    safe_skill = html.escape(str(skill))
    color = SKILL_COLORS.get(skill, "#F4B860")
    st.html(
        f"""
        <div class="spa-priority-card" style="--spa-accent:{color}">
            <div class="spa-priority-number">{priority_number:02d}</div>
            <div class="spa-priority-main">
                <div class="spa-priority-title">{safe_skill}</div>
                <div class="spa-priority-subtitle">Current assessment score: {score:.1f}%</div>
            </div>
            <div class="spa-priority-score">{score:.0f}%</div>
        </div>
        """
    )


def _load_assessment_history(student_email, limit=10):
    """Load recent assessment attempts; return oldest-to-newest for charts."""
    try:
        records = list(
            assessments_collection.find(
                {"student_email": student_email},
                {"scores": 1, "overall_score": 1, "completed_at": 1, "attempt": 1},
            ).sort("completed_at", -1).limit(limit)
        )
        records.reverse()
        return records
    except Exception:
        return []


# ============================================================
# PAGE STYLES
# ============================================================

def _render_page_styles():
    st.html(
        """
        <style>
        .spa-analysis-hero {
            padding: 8px 0 20px 0;
        }
        .spa-eyebrow {
            color: #AEBBFF;
            font-size: 12px;
            font-weight: 800;
            letter-spacing: 1.7px;
            text-transform: uppercase;
            margin-bottom: 7px;
        }
        .spa-page-title {
            color: #F7FAFF;
            font-size: clamp(27px, 3vw, 36px);
            line-height: 1.15;
            font-weight: 800;
            margin: 0 0 9px 0;
        }
        .spa-page-subtitle {
            color: #C5D3E6;
            font-size: 15px;
            line-height: 1.6;
            margin: 0;
        }
        .spa-section-heading {
            color: #F7FAFF;
            font-size: 21px;
            font-weight: 800;
            margin: 4px 0 5px 0;
        }
        .spa-section-caption {
            color: #B9C9DE;
            font-size: 14px;
            margin: 0 0 15px 0;
            line-height: 1.5;
        }
        .spa-metric-card {
            min-height: 132px;
            height: 100%;
            box-sizing: border-box;
            padding: 18px 19px;
            border: 1px solid #385575;
            border-radius: 16px;
            background: linear-gradient(145deg, rgba(23,48,76,.98), rgba(15,35,59,.98));
            box-shadow: 0 8px 22px rgba(0,0,0,.13);
            border-top: 3px solid var(--spa-accent);
        }
        .spa-metric-top {display:flex;justify-content:space-between;align-items:center;gap:8px;}
        .spa-metric-label {color:#C4D3E6;font-size:12px;font-weight:800;letter-spacing:.65px;text-transform:uppercase;}
        .spa-metric-icon {color:var(--spa-accent);font-size:19px;font-weight:900;}
        .spa-metric-value {color:#FFFFFF;font-size:31px;line-height:1.2;font-weight:850;margin-top:13px;}
        .spa-metric-note {color:#AFC2D8;font-size:12px;margin-top:4px;}
        .spa-skill-card {
            box-sizing:border-box;
            height:100%;
            min-height:164px;
            padding:17px 18px;
            border:1px solid #3B5B7C;
            border-radius:15px;
            background:linear-gradient(145deg, rgba(22,46,73,.98), rgba(13,32,54,.98));
            box-shadow:0 7px 18px rgba(0,0,0,.12);
            border-left:4px solid var(--spa-accent);
        }
        .spa-skill-card-head {display:flex;justify-content:space-between;align-items:center;gap:8px;}
        .spa-skill-name {color:#F7FAFF;font-size:17px;font-weight:800;}
        .spa-level-pill {color:#E5EEFC;background:#263F5D;border:1px solid #4B6685;border-radius:30px;padding:4px 9px;font-size:11px;font-weight:750;white-space:nowrap;}
        .spa-skill-score-row {display:flex;align-items:baseline;gap:8px;margin:13px 0 10px;}
        .spa-skill-score {color:#FFFFFF;font-size:27px;font-weight:850;}
        .spa-skill-out-of {color:#9FB3CA;font-size:12px;}
        .spa-progress-track {height:10px;width:100%;background:#263D58;border:1px solid #49627F;border-radius:20px;overflow:hidden;box-sizing:border-box;}
        .spa-progress-fill {height:100%;border-radius:20px;box-shadow:0 0 9px rgba(73,205,226,.2);}
        .spa-skill-description {color:#B9C9DE;font-size:12px;line-height:1.5;margin-top:11px;}
        .spa-priority-card {display:flex;align-items:center;gap:13px;padding:14px 16px;margin:0 0 10px 0;border:1px solid #3B5877;border-radius:13px;background:rgba(19,42,68,.92);border-left:4px solid var(--spa-accent);}
        .spa-priority-number {display:flex;align-items:center;justify-content:center;min-width:34px;height:34px;border-radius:10px;background:#263F5D;color:#DDE9FA;font-size:12px;font-weight:850;}
        .spa-priority-main {flex:1;min-width:0;}
        .spa-priority-title {color:#F5F8FE;font-size:15px;font-weight:800;}
        .spa-priority-subtitle {color:#AFC2D8;font-size:12px;margin-top:3px;}
        .spa-priority-score {color:#FFFFFF;font-size:17px;font-weight:850;}
        .spa-insight-box {padding:16px 18px;border:1px solid #3B5877;border-radius:14px;background:linear-gradient(120deg,rgba(31,55,91,.96),rgba(18,55,75,.96));color:#EAF2FF;font-size:14px;line-height:1.6;}
        .spa-history-note {padding:13px 15px;border:1px solid #385575;border-radius:12px;background:rgba(20,43,69,.8);color:#BFD0E4;font-size:13px;line-height:1.5;}
        .st-key-spa_history_charts,
        .st-key-spa_history_charts [data-testid="stVegaLiteChart"],
        .st-key-spa_history_charts [data-testid="stArrowVegaLiteChart"] {
            overflow: visible !important;
            min-height: 0 !important;
        }
        .st-key-spa_skill_analysis_actions [data-testid="stButton"] > button {
            width: 100% !important;
            min-height: 50px !important;
            height: 50px !important;
            border: 1px solid rgba(103,232,249,.45) !important;
            border-radius: 12px !important;
            background: linear-gradient(100deg,#4F46E5 0%,#2563EB 55%,#0891B2 100%) !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-size: 14px !important;
            font-weight: 750 !important;
            box-shadow: 0 6px 16px rgba(8,145,178,.18) !important;
            opacity: 1 !important;
        }
        .st-key-spa_skill_analysis_actions [data-testid="stButton"] > button:hover {
            background: linear-gradient(100deg,#6366F1 0%,#3B82F6 55%,#06B6D4 100%) !important;
            border-color: rgba(103,232,249,.75) !important;
            color: #FFFFFF !important;
        }
        .st-key-spa_skill_analysis_actions [data-testid="stButton"] > button p {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }
        @media(max-width:700px){.spa-metric-card{min-height:118px;padding:15px}.spa-metric-value{font-size:27px}.spa-skill-card{min-height:150px}.spa-skill-name{font-size:15px}}
        </style>
        """
    )


def _section_title(title, caption=None):
    st.html(
        f'<div class="spa-section-heading">{html.escape(title)}</div>'
        + (f'<div class="spa-section-caption">{html.escape(caption)}</div>' if caption else "")
    )


# ============================================================
# SKILL ANALYSIS PAGE
# ============================================================

def skill_analysis_page():
    _render_page_styles()

    student = st.session_state.get("student")
    if not student:
        st.warning("Please login first.")
        return

    st.html(
        """
        <div class="spa-analysis-hero">
            <div class="spa-eyebrow">Your assessment insights</div>
            <div class="spa-page-title">📊 Skill Gap Analysis</div>
            <p class="spa-page-subtitle">Understand your current performance, recognise your strengths and decide which skills to develop next.</p>
        </div>
        """
    )

    # --------------------------------------------------------
    # Latest assessment
    # --------------------------------------------------------
    try:
        latest_assessment = assessments_collection.find_one(
            {"student_email": student.get("email")},
            sort=[("completed_at", -1)],
        )
    except Exception as error:
        st.error(f"Unable to load your assessment results: {error}")
        return

    if not latest_assessment:
        st.info("You have not completed a skill assessment yet.")
        if st.button("📝 Take Assessment", use_container_width=True, key="skill_analysis_take_assessment"):
            st.session_state["page"] = "assessment_intro"
            st.rerun()
        return

    raw_scores = latest_assessment.get("scores", {})
    if not isinstance(raw_scores, dict) or not raw_scores:
        st.warning("No skill scores were found in your latest assessment.")
        return

    scores = {}
    for skill, raw_score in raw_scores.items():
        score = _safe_score(raw_score)
        if score is not None:
            scores[str(skill)] = score

    if not scores:
        st.warning("No valid skill scores are available to analyse.")
        return

    # Display the five project domains in a consistent order, then any extra saved domains.
    ordered_skills = [skill for skill in SKILL_ORDER if skill in scores]
    ordered_skills += [skill for skill in scores if skill not in ordered_skills]
    scores = {skill: scores[skill] for skill in ordered_skills}

    calculated_average = sum(scores.values()) / len(scores)
    overall_score = _safe_score(latest_assessment.get("overall_score"))
    if overall_score is None:
        overall_score = calculated_average

    strong_skills = [skill for skill, score in scores.items() if score >= 80]
    developing_skills = [skill for skill, score in scores.items() if 40 <= score < 80]
    gap_skills = [skill for skill, score in scores.items() if score < 40]
    strongest_skill = max(scores, key=scores.get)
    weakest_skill = min(scores, key=scores.get)

    # --------------------------------------------------------
    # 1. Summary cards
    # --------------------------------------------------------
    _section_title("Overall performance", "A quick summary of your latest assessment.")
    metric_columns = st.columns(4, gap="medium")
    metric_data = [
        ("Overall score", f"{overall_score:.1f}%", "Latest assessment result", "#8B91FF", "◉"),
        ("Strongest skill", strongest_skill, f"{scores[strongest_skill]:.1f}% assessment score", "#35D6B0", "↗"),
        ("Needs practice", str(len(developing_skills) + len(gap_skills)), "Domains below 80%", "#F4B860", "◎"),
        ("Skills assessed", str(len(scores)), "Assessed skill domains", "#35C5E8", "▦"),
    ]
    for column, data in zip(metric_columns, metric_data):
        with column:
            _render_metric_card(*data)

    st.caption(
        f"Average of the displayed skill scores: {calculated_average:.1f}%. "
        f"The overall score is taken from the saved assessment when available."
    )
    st.divider()

    # --------------------------------------------------------
    # 2. Skill performance cards (one progress bar per skill)
    # --------------------------------------------------------
    _section_title("Your skill performance", "Each card shows one score and one progress indicator.")
    skill_columns = st.columns(2, gap="medium")
    for index, (skill, score) in enumerate(scores.items()):
        with skill_columns[index % 2]:
            _render_skill_card(skill, score)
    st.divider()

    # --------------------------------------------------------
    # 3. Visual score comparison and score breakdown
    # --------------------------------------------------------
    _section_title("Performance breakdown", "Compare your scores across the five assessed domains.")
    chart_col, breakdown_col = st.columns([1.05, 1], gap="large")
    with chart_col:
        _render_radar_chart(scores)
    with breakdown_col:
        with st.container(border=True):
            st.html('<div style="color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;font-size:15px;font-weight:800;margin:0 0 8px 0;">Score breakdown</div>')
            for skill, score in scores.items():
                color = SKILL_COLORS.get(skill, "#8B91FF")
                st.html(
                    f'<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding:11px 2px;border-bottom:1px solid #304966;">'
                    f'<span style="color:#E7EFFA;font-size:14px;font-weight:650;"><span style="color:{color};">●</span> {html.escape(skill)}</span>'
                    f'<strong style="color:#FFFFFF;font-size:15px;">{score:.1f}%</strong></div>'
                )
            st.caption("A higher percentage indicates a higher score in this assessment.")
    st.divider()

    # --------------------------------------------------------
    # 4. Strengths and development areas
    # --------------------------------------------------------
    _section_title("Understand your results", "See where you are doing well and where additional practice may help.")
    strength_col, growth_col = st.columns(2, gap="large")
    with strength_col:
        with st.container(border=True):
            st.html('<div style="color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;font-size:18px;font-weight:800;margin:0 0 14px 0;">💪 Your strengths</div>')
            if strong_skills:
                for skill in sorted(strong_skills, key=lambda item: scores[item], reverse=True):
                    st.success(f"{skill} — {scores[skill]:.1f}%")
            else:
                st.info("No skill has reached the Strong level (80%) yet. Keep practising to build your strengths.")
            if not strong_skills and developing_skills:
                st.caption(f"Your current highest-scoring area is {strongest_skill} at {scores[strongest_skill]:.1f}%.")
    with growth_col:
        with st.container(border=True):
            st.html('<div style="color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;font-size:18px;font-weight:800;margin:0 0 14px 0;">📚 Skills to develop</div>')
            focus_skills = sorted(
                [skill for skill, score in scores.items() if score < 80],
                key=lambda item: scores[item],
            )
            if focus_skills:
                for skill in focus_skills:
                    st.warning(f"{skill} — {scores[skill]:.1f}%")
            else:
                st.success("All assessed skills are currently at 80% or above.")
    st.divider()

    # --------------------------------------------------------
    # 5. Priority skill gaps
    # --------------------------------------------------------
    _section_title("Priority skill gaps", "Start with the lowest-scoring areas. Scores below 40% are marked as priority gaps.")
    if gap_skills:
        for number, skill in enumerate(sorted(gap_skills, key=lambda item: scores[item]), start=1):
            _render_priority_card(skill, scores[skill], number)
    else:
        st.success("🎉 No skills are currently below the 40% skill-gap threshold.")

    if developing_skills:
        st.html(
            '<div class="spa-insight-box"><strong>Development insight:</strong> '
            + html.escape(f"Your strongest area is {strongest_skill} ({scores[strongest_skill]:.1f}%). ")
            + html.escape(f"Your lowest-scoring area is {weakest_skill} ({scores[weakest_skill]:.1f}%). ")
            + "Use the priority list to decide where to focus your next practice sessions.</div>"
        )
    st.divider()

    # --------------------------------------------------------
    # 6. Assessment history
    # --------------------------------------------------------
    _section_title("Assessment improvement history", "Compare your previous attempts with your latest result.")
    history = _load_assessment_history(student.get("email"), limit=10)
    history_rows = []
    for index, record in enumerate(history, start=1):
        record_scores = record.get("scores", {})
        if not isinstance(record_scores, dict):
            continue
        row = {"Assessment": f"Attempt {record.get('attempt', index)}"}
        row["Completed"] = _format_date(record.get("completed_at"))
        for skill in scores:
            row[skill] = _safe_score(record_scores.get(skill))
        record_overall = _safe_score(record.get("overall_score"))
        if record_overall is None:
            available = [value for value in row.values() if isinstance(value, (int, float)) and not pd.isna(value)]
            record_overall = sum(available) / len(available) if available else None
        row["Overall score"] = record_overall
        history_rows.append(row)

    if len(history_rows) >= 2:
        history_df = pd.DataFrame(history_rows)
        st.html('<div style="color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;font-size:16px;font-weight:800;margin:0 0 10px 0;color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;">Overall score across attempts</div>')

        # Line graph: one point for each saved assessment, matching the
        # earlier SkillPath AI graph style (dark card, cyan line and markers).
        overall_chart = history_df.dropna(subset=["Overall score"]).copy()
        if not overall_chart.empty:
            line_fig = go.Figure()
            line_fig.add_trace(go.Scatter(
                x=overall_chart["Completed"],
                y=overall_chart["Overall score"],
                mode="lines+markers+text",
                text=[f"{value:.0f}%" for value in overall_chart["Overall score"]],
                textposition="top center",
                line=dict(color="#18C7E8", width=3),
                marker=dict(size=10, color="#18C7E8", line=dict(color="#EAF7FF", width=2)),
                textfont=dict(color="#F7FAFF", size=12),
                name="Overall score",
                hovertemplate="%{x}<br>Score: %{y:.1f}%<extra></extra>",
            ))
            line_fig.update_layout(
                height=330,
                margin=dict(l=55, r=28, t=25, b=85),
                paper_bgcolor="#142443",
                plot_bgcolor="#142443",
                font=dict(color="#DCE8F7"),
                showlegend=False,
                yaxis=dict(title="Score (%)", range=[0, 100], dtick=20,
                           gridcolor="#304966", zerolinecolor="#304966"),
                xaxis=dict(title="", tickangle=-45, gridcolor="#304966"),
            )
            st.plotly_chart(line_fig, use_container_width=True, config={"displayModeBar": False})

        st.html('<div style="color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;font-size:16px;font-weight:800;margin:8px 0 10px 0;color:#F7FAFF !important;-webkit-text-fill-color:#F7FAFF;">Skill-by-skill comparison</div>')

        # Grouped bars: skills on the x-axis and one colored bar per attempt.
        # This preserves the multi-attempt comparison shown in the reference.
        skill_names = list(scores.keys())
        bar_fig = go.Figure()
        attempt_colors = ["#18C7E8", "#A855F7", "#34D3A5", "#F4B860", "#EC6AAE",
                          "#4F86F7", "#F97316", "#9CA3AF", "#84CC16", "#D946EF"]
        for attempt_index, (_, row) in enumerate(history_df.iterrows()):
            attempt_name = str(row.get("Assessment", f"Attempt {attempt_index + 1}"))
            bar_values = [
                _safe_score(row.get(skill)) if _safe_score(row.get(skill)) is not None else 0
                for skill in skill_names
            ]
            bar_fig.add_trace(go.Bar(
                name=attempt_name,
                x=skill_names,
                y=bar_values,
                marker_color=attempt_colors[attempt_index % len(attempt_colors)],
                hovertemplate="%{x}<br>%{y:.1f}%<extra>" + attempt_name + "</extra>",
            ))
        bar_fig.update_layout(
            barmode="group",
            height=390,
            margin=dict(l=55, r=28, t=35, b=95),
            paper_bgcolor="#142443",
            plot_bgcolor="#142443",
            font=dict(color="#DCE8F7"),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                font=dict(
                    family="Arial, sans-serif",
                    size=13,
                    color="#FFFFFF",
                ),
                bgcolor="rgba(20,36,67,0.98)",
                bordercolor="#58708D",
                borderwidth=1,
                itemwidth=65,
                itemsizing="constant",
            ),
            yaxis=dict(title="Score (%)", range=[0, 100], dtick=20,
                       gridcolor="#304966", zerolinecolor="#304966"),
            xaxis=dict(title="", tickangle=-90, gridcolor="#304966"),
            bargap=0.22,
            bargroupgap=0.08,
        )
        st.plotly_chart(bar_fig, use_container_width=True, config={"displayModeBar": False})

        st.dataframe(
            history_df[["Assessment", "Completed", "Overall score"] + list(scores.keys())],
            use_container_width=True,
            hide_index=True,
        )
    elif len(history_rows) == 1:
        st.html('<div class="spa-history-note">This is your first saved assessment. Complete another assessment to see your progress comparison here.</div>')
        st.dataframe(pd.DataFrame(history_rows), use_container_width=True, hide_index=True)
    else:
        st.html('<div class="spa-history-note">Assessment history is not available yet. Your latest skill analysis is shown above.</div>')

    st.divider()

    # --------------------------------------------------------
    # 7. Next step actions
    # --------------------------------------------------------
    _section_title("What's next?", "Turn your assessment results into a practical learning direction.")
    st.html(
        '<div class="spa-insight-box"><strong>Recommended next step:</strong> '
        'Use your lowest-scoring skills as a starting point, then follow your learning plan and reassess your progress over time.</div>'
    )
    with st.container(key="spa_skill_analysis_actions"):
        action_col1, action_col2 = st.columns(2, gap="medium")
        with action_col1:
            if st.button("📚 Explore Learning Plan", use_container_width=True, key="skill_analysis_learning_plan"):
                st.session_state["page"] = "learning"
                st.rerun()
        with action_col2:
            if st.button("🎯 Explore Career Matches", use_container_width=True, key="skill_analysis_explore_careers"):
                st.session_state["page"] = "career"
                st.rerun()
        if st.button("⬅️ Back to Dashboard", use_container_width=True, key="skill_analysis_back_dashboard"):
            st.session_state["page"] = "dashboard"
            st.rerun()
