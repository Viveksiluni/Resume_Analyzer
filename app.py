
import streamlit as st
import pdfplumber
import google.generativeai as genai
from dotenv import load_dotenv
import os
import json

# ---------- Setup ----------
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")

if not api_key:
    st.error("GEMINI_API_KEY not found. Check your .env file.")
    st.stop()

genai.configure(api_key=api_key)
MODEL_NAME = "gemini-3.5-flash"  # swap here if this model name ever changes

PROMPT_TEMPLATE = """You are an expert resume reviewer and career coach.

Analyze the following resume text and respond ONLY with valid JSON in this exact format,
no extra text before or after:

{{
  "ats_score": <number 1-10>,
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "missing_sections": ["...", "..."],
  "suggestions": ["...", "..."]
}}

Resume text:
{resume_text}
"""

# ---------- Custom CSS ----------
st.markdown("""
<style>
    .stApp {
        background-color: #fafaf9;
    }
    section[data-testid="stSidebar"] {
        background-color: #f5f5f4;
    }
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1f2937;
        margin-bottom: 0px;
    }
    .sub-header {
        color: #6b7280;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.8rem;
        border-radius: 16px;
        text-align: center;
        color: white;
        box-shadow: 0 4px 14px rgba(0,0,0,0.15);
    }
    .score-number {
        font-size: 3rem;
        font-weight: 800;
        line-height: 1;
    }
    .score-label {
        font-size: 0.9rem;
        opacity: 0.85;
        margin-top: 0.3rem;
    }
    .strength-item {
        border-left: 4px solid #10b981;
        padding-left: 0.8rem;
        margin-bottom: 0.6rem;
    }
    .weakness-item {
        border-left: 4px solid #ef4444;
        padding-left: 0.8rem;
        margin-bottom: 0.6rem;
    }
    .missing-item {
        border-left: 4px solid #f59e0b;
        padding-left: 0.8rem;
        margin-bottom: 0.6rem;
    }
    .suggestion-item {
        border-left: 4px solid #3b82f6;
        padding-left: 0.8rem;
        margin-bottom: 0.6rem;
    }
</style>
""", unsafe_allow_html=True)


# ---------- Helper functions ----------
def extract_text_from_pdf(uploaded_file) -> str:
    full_text = []
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                full_text.append(text)
    return "\n".join(full_text)


def analyze_resume(resume_text: str) -> dict:
    model = genai.GenerativeModel(MODEL_NAME)
    prompt = PROMPT_TEMPLATE.format(resume_text=resume_text)
    response = model.generate_content(prompt)
    raw_text = response.text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        raw_text = raw_text.replace("json", "", 1).strip()

    return json.loads(raw_text)


def score_color_label(score):
    """Return a qualitative label for the score."""
    try:
        s = float(score)
    except (TypeError, ValueError):
        return ""
    if s >= 8:
        return "Strong resume"
    elif s >= 5:
        return "Needs some work"
    else:
        return "Needs significant work"


# ---------- Header ----------
st.markdown('<p class="main-header">📄 Resume Analyzer</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Upload your resume PDF and get instant AI-powered feedback, '
            'powered by Gemini</p>', unsafe_allow_html=True)

# ---------- Upload + Action ----------
upload_col, button_col = st.columns([3, 1])

with upload_col:
    uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"], label_visibility="collapsed")

with button_col:
    analyze_clicked = st.button("🔍 Analyze Resume", type="primary",
                                 disabled=uploaded_file is None, use_container_width=True)

st.divider()

# ---------- Analysis ----------
if analyze_clicked and uploaded_file is not None:
    with st.spinner("Extracting text from PDF..."):
        resume_text = extract_text_from_pdf(uploaded_file)

    if not resume_text.strip():
        st.error("Could not extract any text from this PDF. It might be a scanned/image-based file.")
        st.stop()

    with st.spinner("Analyzing with Gemini..."):
        try:
            result = analyze_resume(resume_text)
        except json.JSONDecodeError:
            st.error("Gemini returned a response that couldn't be parsed. Try again.")
            st.stop()
        except Exception as e:
            st.error(f"Something went wrong calling Gemini: {e}")
            st.stop()

    score = result.get("ats_score", "N/A")
    label = score_color_label(score)

    # --- Layout: score card on left, quick stats on right ---
    left, right = st.columns([1, 2])

    with left:
        st.markdown(f"""
        <div class="score-card">
            <div class="score-number">{score}/10</div>
            <div class="score-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        m1, m2, m3 = st.columns(3)
        m1.metric("Strengths", len(result.get("strengths", [])))
        m2.metric("Weaknesses", len(result.get("weaknesses", [])))
        m3.metric("Missing Sections", len(result.get("missing_sections", [])))

    st.write("")  # spacing

    # --- Tabs for detailed feedback ---
    tab1, tab2, tab3, tab4 = st.tabs(["✅ Strengths", "⚠️ Weaknesses", "📋 Missing Sections", "💡 Suggestions"])

    with tab1:
        for item in result.get("strengths", []):
            st.markdown(f'<div class="strength-item">{item}</div>', unsafe_allow_html=True)

    with tab2:
        for item in result.get("weaknesses", []):
            st.markdown(f'<div class="weakness-item">{item}</div>', unsafe_allow_html=True)

    with tab3:
        missing = result.get("missing_sections", [])
        if missing:
            for item in missing:
                st.markdown(f'<div class="missing-item">{item}</div>', unsafe_allow_html=True)
        else:
            st.markdown("No obvious missing sections detected.")

    with tab4:
        for item in result.get("suggestions", []):
            st.markdown(f'<div class="suggestion-item">{item}</div>', unsafe_allow_html=True)

    # --- Raw extracted text ---
    with st.expander("View extracted resume text"):
        st.text(resume_text)

elif uploaded_file is None:
    st.info("👆 Upload a PDF resume above, then click **Analyze Resume**.")