# AI Resume Critiquer

An AI-powered resume evaluation web application built with **Python**, **Streamlit**, **Groq API**, and **PyPDF2**. Users can upload a resume in PDF or TXT format, optionally specify a target job role, and receive structured, actionable feedback to improve ATS compatibility, impact metrics, and formatting.

## Features
- **PDF & TXT Parsing:** Extracts text cleanly from uploaded resumes using `PyPDF2`.
- **Role-Tailored Critique:** Evaluates resumes against an optional target job role or general software engineering standards.
- **Fast LLM Inference:** Uses Groq's API for low-latency, structured resume analysis.
- **Secure Configuration:** Loads API credentials via environment variables (`.env`).

## Tech Stack
- **Frontend / UI:** Streamlit
- **Backend / Language:** Python 3.11+
- **LLM Provider:** Groq API
- **PDF Processing:** PyPDF2
- **Environment Management:** python-dotenv

## Local Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/AmruthNavaneeth/ai-resume-critiquer.git](https://github.com/AmruthNavaneeth/ai-resume-critiquer.git)
   cd ai-resume-critiquer