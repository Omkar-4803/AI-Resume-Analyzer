"""
analyzer.py

The pipeline coordinator — ties together PDF extraction, local analysis, and Groq.
The frontend calls run_analysis() and gets back one clean result dict.
None of the steps know about each other; they only communicate through this file.
"""

from app.utils.pdf_reader import extract_text_from_pdf
from app.utils.text_analysis import calculate_keyword_match, get_skill_gap
from app.services.groq_service import analyze_resume


def run_analysis(pdf_file, job_description: str) -> dict:
    """
    Full pipeline: PDF → text → rule-based checks → LLM analysis → merged results.

    Steps:
      1. Extract text from the uploaded PDF
      2. Run offline keyword + skill checks (fast, no API needed)
      3. Send everything to Groq for qualitative analysis
      4. Return one merged dict the UI can render directly

    Args:
        pdf_file:        Uploaded PDF (Streamlit UploadedFile object).
        job_description: Job description text pasted by the user.

    Returns:
        On success: {"rule_based": {...}, "llm": {...}, "resume_text": "..."}
        On failure: {"error": "...", "rule_based": {...}}  ← rule_based still shown if available
    """
    # Step 1: Get text out of the PDF
    resume_text = extract_text_from_pdf(pdf_file)
    if not resume_text.strip():
        return {"error": "Could not extract text from this PDF. Please upload a text-based (not scanned) PDF."}

    # Step 2: Fast local checks — keyword overlap and skill gap detection
    keyword_score, missing_keywords = calculate_keyword_match(resume_text, job_description)
    skill_gap = get_skill_gap(resume_text, job_description)

    rule_based = {
        "keyword_score":    keyword_score,
        "missing_keywords": missing_keywords,
        **skill_gap,
    }

    # Step 3: Send relevant chunks to Groq for qualitative analysis instead of the whole text!
    # This is the RAG pipeline!
    from app.utils.rag import retrieve_relevant_chunks
    import streamlit as st
    
    with st.spinner("Extracting relevant chunks using RAG (FAISS + SentenceTransformers)..."):
        relevant_chunks = retrieve_relevant_chunks(resume_text, job_description)

    llm_result = analyze_resume(relevant_chunks, job_description, rule_based)

    if "error" in llm_result:
        # Still return rule_based so the user gets partial results even if Groq fails
        return {"error": llm_result["error"], "rule_based": rule_based, "relevant_chunks": relevant_chunks}

    return {
        "resume_text": resume_text,
        "relevant_chunks": relevant_chunks, # Passing this to the UI to show RAG output
        "rule_based":  rule_based,
        "llm":         llm_result,
    }
