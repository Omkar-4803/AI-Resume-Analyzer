"""
components.py

All Streamlit rendering functions live here.
The main app file calls these — it never builds UI elements directly.
This separation means you can redesign the UI without touching analysis logic.
"""

import streamlit as st


def render_score_card(score: int):
    """Show the overall match score with a color tier (green/yellow/red)."""
    st.subheader("📊 Overall Match Score")

    if score >= 75:
        st.success(f"### {score} / 100 — Strong Match ✅")
        st.caption("Great fit. Review suggestions below to push it even higher.")
    elif score >= 50:
        st.warning(f"### {score} / 100 — Moderate Match ⚠️")
        st.caption("Relevant experience, but gaps exist. Tailoring your resume will help.")
    else:
        st.error(f"### {score} / 100 — Low Match ❌")
        st.caption("Significant gaps detected. Consider upskilling or targeting a closer role.")


def render_summary(summary: str):
    """Show the AI's 2–3 sentence overall assessment."""
    st.subheader("📝 AI Summary")
    st.info(summary)


def render_strengths_and_weaknesses(strengths: list, weaknesses: list):
    """Display strengths and gaps side by side for easy comparison."""
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("✅ Strengths")
        if strengths:
            for item in strengths:
                st.markdown(f"- {item}")
        else:
            st.write("No strengths identified.")

    with col2:
        st.subheader("⚠️ Gaps")
        if weaknesses:
            for item in weaknesses:
                st.markdown(f"- {item}")
        else:
            st.write("No gaps identified.")


def render_suggestions(suggestions: list):
    """Show numbered actionable steps the candidate should take."""
    st.subheader("💡 How to Improve")
    if suggestions:
        for i, item in enumerate(suggestions, start=1):
            st.markdown(f"**{i}.** {item}")
    else:
        st.write("No suggestions available.")


def render_ats_tips(ats_tips: list):
    """ATS tips in a collapsible section — useful but not the main focus."""
    with st.expander("🤖 ATS Optimization Tips"):
        if ats_tips:
            for tip in ats_tips:
                st.markdown(f"- {tip}")
        else:
            st.write("No ATS tips available.")


def render_skill_gap(rule_based: dict):
    """
    Show the local rule-based analysis: keyword score, matched skills, missing skills.
    This runs offline — no API call — so it's always fast and reliable.
    """
    st.subheader("🔍 Skill Gap Analysis")

    kw_score = rule_based.get("keyword_score", 0)
    matched  = rule_based.get("matched_skills", [])
    missing  = rule_based.get("missing_skills", [])
    missing_kw = rule_based.get("missing_keywords", [])

    # Three quick metrics at a glance
    c1, c2, c3 = st.columns(3)
    c1.metric("Keyword Match", f"{kw_score}%")
    c2.metric("Skills Matched", len(matched))
    c3.metric("Skills Missing", len(missing))

    st.divider()

    sc1, sc2 = st.columns(2)
    with sc1:
        st.markdown("**✅ You have (that the JD needs):**")
        st.write(", ".join(f"`{s}`" for s in matched) if matched else "None detected")

    with sc2:
        st.markdown("**❌ You're missing:**")
        st.write(", ".join(f"`{s}`" for s in missing) if missing else "None detected")

    # Missing keywords — cap at 30 so the page doesn't get overwhelming
    if missing_kw:
        st.markdown("**📌 Missing JD Keywords:**")
        st.write(", ".join(f"`{k}`" for k in missing_kw[:30]))
        if len(missing_kw) > 30:
            st.caption(f"...and {len(missing_kw) - 30} more.")

def render_rag_chunks(chunks: list[str]):
    """Show the sections of the resume that RAG retrieved as most relevant."""
    with st.expander("📑 Top Matched Resume Sections (RAG Output)", expanded=False):
        st.write("These sections from your resume were detected as most relevant to the job by the RAG Vector Store:")
        for i, chunk in enumerate(chunks, start=1):
            st.markdown(f"**Section {i}:**")
            st.info(f"... {chunk} ...")
