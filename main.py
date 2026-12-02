import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from PyPDF2 import PdfReader

# ---------- Setup ----------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

st.set_page_config(page_title="AI Resume Critiquer", page_icon="📃", layout="centered")

if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY not found. Add it to your .env file: GROQ_API_KEY=your_key_here")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

# Preferred models, best first. The first one your account can access is used by default.
PREFERRED_MODELS = [
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "llama-3.1-8b-instant",
]
# Skip non-chat models (speech, safety classifiers, etc.)
EXCLUDED_KEYWORDS = ("whisper", "guard", "tts", "orpheus", "playai", "distil-whisper")

MAX_RESUME_CHARS = 12000  # keeps requests within model limits


@st.cache_data(ttl=3600, show_spinner=False)
def get_available_models():
    """Fetch the chat models this API key can actually use."""
    models = client.models.list().data
    ids = [
        m.id for m in models
        if not any(k in m.id.lower() for k in EXCLUDED_KEYWORDS)
    ]
    # Put preferred models first, then the rest alphabetically
    ordered = [m for m in PREFERRED_MODELS if m in ids]
    ordered += sorted(m for m in ids if m not in ordered)
    return ordered


def extract_text_from_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text


def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(uploaded_file)
    return uploaded_file.read().decode("utf-8", errors="ignore")


# ---------- UI ----------
st.title("📃 AI Resume Critiquer")
st.markdown("Upload your resume and get **AI-powered feedback** tailored to your target job role!")

try:
    available_models = get_available_models()
except Exception as e:
    st.error(f"⚠️ Could not fetch models from Groq: {e}")
    st.stop()

if not available_models:
    st.error("❌ No chat models are available for your API key.")
    st.stop()

with st.sidebar:
    st.header("⚙️ Settings")
    model_name = st.selectbox("Model", available_models, index=0)

uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("Enter the job role you're targeting (optional)")
analyze = st.button("Analyze Resume")

# ---------- Analysis ----------
if analyze:
    if not uploaded_file:
        st.warning("Please upload a resume first.")
        st.stop()

    try:
        file_content = extract_text_from_file(uploaded_file)
        if not file_content.strip():
            st.error("❌ The uploaded file appears to be empty or has no extractable text.")
            st.stop()

        if len(file_content) > MAX_RESUME_CHARS:
            file_content = file_content[:MAX_RESUME_CHARS]
            st.info("ℹ️ Your resume was long, so only the first part was analyzed.")

        prompt = f"""
You are a professional resume reviewer. Analyze the following resume and provide detailed feedback.

Resume content:
{file_content}

Job Role Target: {job_role if job_role else 'General job applications'}

Focus your feedback on:
1. Content clarity and professionalism
2. Skills presentation and alignment with job roles
3. Description of work experience and impact
4. Suggestions for improvements (structure, wording, formatting)

Return the feedback in a structured format with bullet points and actionable suggestions.
"""

        with st.spinner(f"Analyzing your resume with {model_name}..."):
            chat_completion = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=model_name,
                temperature=0.5,
            )

        st.markdown("### 📝 Analysis Results")
        st.markdown(chat_completion.choices[0].message.content)

    except Exception as e:
        st.error(f"⚠️ An error occurred: {str(e)}")