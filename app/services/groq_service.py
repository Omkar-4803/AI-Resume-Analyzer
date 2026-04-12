"""
groq_service.py

Handles communication with the Groq API utilizing the LangChain ecosystem.
We use ChatGroq and PromptTemplate from LangChain to cleanly execute the RAG generation step.
"""

import os
import json
import re
from pathlib import Path

from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv

# Anchor the .env path to the project root so this works no matter where
# streamlit is launched from (project root, subdirectory, etc.)
_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=_ROOT / ".env")

# Single model name defined once — change it here and it updates everywhere.
GROQ_MODEL = "llama-3.3-70b-versatile"

def _get_llm_client() -> ChatGroq:
    """Return a ready-to-use LangChain ChatGroq instance, or raise a clear error if the key is missing."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key or api_key == "your_groq_api_key_here":
        raise EnvironmentError(
            "GROQ_API_KEY is missing. Open your .env file and add: GROQ_API_KEY=gsk_...\n"
            "Get a free key at https://console.groq.com"
        )
    # Instantiate ChatGroq model using LangChain
    return ChatGroq(temperature=0.3, model_name=GROQ_MODEL, api_key=api_key, max_tokens=1024)

def _parse_response(raw: str) -> dict:
    """
    Parse the JSON the model returns.

    Models sometimes wrap JSON in ```json ... ``` fences, so we strip those first.
    If parsing still fails, return a safe fallback dict instead of crashing the app.
    """
    cleaned = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`")

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "overall_score": 0,
            "summary": "Could not parse the AI response. Please try again.",
            "strengths": [],
            "weaknesses": [],
            "suggestions": ["Try re-running the analysis."],
            "ats_tips": [],
        }

def analyze_resume(relevant_chunks: list[str], job_description: str, rule_data: dict) -> dict:
    """
    Main public function — sends the relevant resume chunks + JD to Groq and returns structured results.

    Args:
        relevant_chunks: List of relevant text chunks retrieved via LangChain RAG.
        job_description: The job description the user pasted.
        rule_data:       Pre-computed skill/keyword data from text_analysis.py.

    Returns:
        Dict with keys: overall_score, summary, strengths, weaknesses, suggestions, ats_tips.
        Returns {"error": "..."} if the API call fails.
    """
    try:
        llm = _get_llm_client()
        
        matched  = ", ".join(rule_data.get("matched_skills", []))  or "None"
        missing  = ", ".join(rule_data.get("missing_skills", []))  or "None"
        kw_score = rule_data.get("keyword_score", "N/A")
        rag_context = "\n\n... ".join(relevant_chunks)

        # Define the LangChain Prompt Template
        prompt_template = PromptTemplate(
            input_variables=["rag_context", "job_description", "kw_score", "matched", "missing"],
            template="""You are a professional resume reviewer. Be honest and specific — no generic filler.

RELEVANT RESUME EXCERPTS (Retrieved via RAG):
---
{rag_context}
---

JOB DESCRIPTION:
---
{job_description}
---

Pre-computed analysis:
- Keyword match score: {kw_score}%
- Skills matched: {matched}
- Skills missing: {missing}

Return ONLY a JSON object in this exact format, no extra text:
{{
  "overall_score": 85,
  "summary": "<2-3 sentence honest assessment of fit>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "weaknesses": ["<gap 1>", "<gap 2>"],
  "suggestions": ["<action 1>", "<action 2>", "<action 3>"],
  "ats_tips": ["<ATS tip 1>", "<ATS tip 2>"]
}}"""
        )

        # Create a Runnable sequence (PromptTemplate | LLM) using standard LangChain orchestration
        chain = prompt_template | llm
        
        # Invoke the chain
        response = chain.invoke({
            "rag_context": rag_context,
            "job_description": job_description[:2000],
            "kw_score": kw_score,
            "matched": matched,
            "missing": missing
        })

        return _parse_response(response.content)

    except EnvironmentError as e:
        return {"error": str(e)}

    except Exception as e:
        return {"error": f"Groq AI error: {str(e)}"}
