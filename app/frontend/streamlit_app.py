"""
streamlit_app.py

The entry point for the app. Kept intentionally thin:
  - configure the page
  - collect user inputs
  - call run_analysis()
  - pass results to render functions in components.py

No business logic lives here.
"""

import sys
import os
from pathlib import Path

import streamlit as st

# Add the project root to sys.path so 'app' is importable regardless of where streamlit runs.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.backend.analyzer import run_analysis
from app.frontend.components import (
    render_score_card,
    render_summary,
    render_strengths_and_weaknesses,
    render_suggestions,
    render_ats_tips,
    render_skill_gap,
    render_rag_chunks,
)


def main():
    # --- Page config ---
    st.set_page_config(
        page_title="AI Resume Analyzer",
        page_icon="📄",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    # --- Header ---
    st.title("📄 AI Resume Analyzer")
    st.markdown(
        "Upload your resume and paste a job description. "
        "We run **local skill checks** (instant) then a **Groq AI analysis** (5–10 sec) "
        "and give you a clear, structured breakdown."
    )
    st.divider()

    # --- Inputs (two columns: PDF upload | JD text) ---
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.subheader("1️⃣ Upload Resume (PDF)")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            help="Text-based PDFs only. Scanned/image PDFs won't work."
        )

    with col2:
        st.subheader("2️⃣ Paste Job Description")
        job_description = st.text_area(
            "Paste the full job description here",
            height=220,
            placeholder="e.g. We are looking for a Python backend engineer with Docker experience..."
        )

    st.divider()

    # --- Analyze button ---
    if st.button("🚀 Analyze Resume", type="primary", use_container_width=True):

        if not uploaded_file:
            st.warning("Please upload a PDF resume first.")
            return
        if not job_description.strip():
            st.warning("Please paste the job description first.")
            return

        with st.spinner("Analyzing... (5–15 seconds)"):
            results = run_analysis(uploaded_file, job_description)

        # --- Results ---
        st.divider()

        # If something went wrong, show the error + any partial results we have
        if "error" in results:
            st.error(f"⚠️ {results['error']}")
            if "rule_based" in results:
                st.info("Showing local analysis results (Groq was unavailable):")
                render_skill_gap(results["rule_based"])
            return

        st.success("✅ Analysis complete!")
        st.divider()

        llm        = results.get("llm", {})
        rule_based = results.get("rule_based", {})
        rag_chunks = results.get("relevant_chunks", [])

        render_score_card(llm.get("overall_score", 0))
        st.divider()

        render_summary(llm.get("summary", "No summary."))
        st.divider()

        render_skill_gap(rule_based)
        st.divider()

        if rag_chunks:
            render_rag_chunks(rag_chunks)
            st.divider()

        render_strengths_and_weaknesses(
            llm.get("strengths", []),
            llm.get("weaknesses", []),
        )
        st.divider()

        render_suggestions(llm.get("suggestions", []))
        render_ats_tips(llm.get("ats_tips", []))


if __name__ == "__main__":
    main()
