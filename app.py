
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from docx import Document

import os
import json
import re


# ==============================
# LOAD ENVIRONMENT VARIABLES
# ==============================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Please check your .env file."
    )


# ==============================
# FLASK APP
# ==============================

app = Flask(__name__)
CORS(app)

# Process uploads in memory; do not store candidate files in a public directory.
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024


# ==============================
# GEMINI CLIENT
# ==============================

client = genai.Client(
    api_key=API_KEY
)


# ==============================
# EXTRACT PDF TEXT
# ==============================

def extract_pdf_text(file_path):

    text = ""

    reader = PdfReader(file_path)

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# ==============================
# EXTRACT DOCX TEXT
# ==============================

def extract_docx_text(file_path):

    document = Document(file_path)

    text = ""

    for paragraph in document.paragraphs:

        text += paragraph.text + "\n"

    return text


# ==============================
# CLEAN AI RESPONSE
# ==============================

def clean_json_response(text):

    text = text.strip()

    # Remove markdown code blocks
    text = re.sub(
        r"^```json\s*",
        "",
        text
    )

    text = re.sub(
        r"^```\s*",
        "",
        text
    )

    text = re.sub(
        r"\s*```$",
        "",
        text
    )

    return text.strip()


# ==============================
# HOME ROUTE
# ==============================

@app.route("/")
def home():

    return send_from_directory(
        ".",
        "index.html"
    )


# ==============================
# STATIC FILE ROUTES
# ==============================

@app.route("/<path:filename>")
def static_files(filename):
    if filename not in {"style.css", "script.js"}:
        return jsonify({"error": "Not found."}), 404
    return send_from_directory(".", filename)

# ==============================
# ANALYZE RESUME
# ==============================

@app.route("/analyze", methods=["POST"])
def analyze_resume():

    try:

        # --------------------------
        # GET FILE + JOB DESCRIPTION
        # --------------------------

        if "resume" not in request.files:

            return jsonify({
                "error": "Resume file is required."
            }), 400


        resume = request.files["resume"]

        job_description = request.form.get(
            "jobDescription",
            ""
        )


        if resume.filename == "":

            return jsonify({
                "error": "Please select a resume."
            }), 400


        if not job_description.strip():

            return jsonify({
                "error": "Job description is required."
            }), 400


        if len(job_description) > 12000:
            return jsonify({"error": "Job description is too long."}), 400

        # Validate extension before parsing; read directly from the uploaded stream.
        extension = resume.filename.lower().rsplit(".", 1)[-1]
        if extension not in {"pdf", "docx"}:
            return jsonify({"error": "Only PDF and DOCX files are supported."}), 400
        try:
            resume_text = extract_pdf_text(resume.stream) if extension == "pdf" else extract_docx_text(resume.stream)
        except Exception:
            return jsonify({"error": "Unable to read this PDF or DOCX file."}), 400

        if len(resume_text) > 60000:
            return jsonify({"error": "Extracted text is too long."}), 400
        if not resume_text.strip():

            return jsonify({
                "error":
                "Could not extract text from this resume."
            }), 400


        # --------------------------
        # GEN AI PROMPT
        # --------------------------

        prompt = f"""
You are an advanced AI Resume Analyzer and ATS expert.

Analyze the following RESUME and JOB DESCRIPTION.

RESUME:
----------------
{resume_text}
----------------

JOB DESCRIPTION:
----------------
{job_description}
----------------

Return ONLY valid JSON.

Use exactly this format:

{{
    "ats_score": 0,
    "job_match": 0,
    "skills_found": [],
    "matching_skills": [],
    "missing_skills": [],
    "strengths": [],
    "weaknesses": [],
    "suggestions": [],
    "improved_summary": "",
    "interview_questions": []
}}

Rules:

1. ats_score must be between 0 and 100.
2. job_match must be between 0 and 100.
3. skills_found must contain skills detected in the resume.
4. matching_skills must contain skills present in both resume and job description.
5. missing_skills must contain important job skills missing from the resume.
6. strengths must contain 3 to 5 points.
7. weaknesses must contain 3 to 5 points.
8. suggestions must contain personalized, practical resume improvement suggestions.
9. improved_summary must be a professional resume summary based ONLY on the candidate's actual experience and skills. Do not invent experience.
10. interview_questions must contain 5 relevant interview questions.
11. Do not include markdown.
12. Do not include any text outside the JSON.
"""


        # --------------------------
        # CALL GEMINI
        # --------------------------

        response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt
)


        # --------------------------
        # PARSE RESPONSE
        # --------------------------

        response_text = clean_json_response(
            response.text
        )

        analysis_result = json.loads(
            response_text
        )


        if not isinstance(analysis_result, dict):
            return jsonify({"error": "AI returned an invalid response."}), 502

        # --------------------------
        # RETURN RESULT
        # --------------------------

        return jsonify(
            analysis_result
        )


    except json.JSONDecodeError:

        return jsonify({
            "error":
            "AI returned an invalid response. Please try again."
        }), 500


    except RequestEntityTooLarge:
        raise
    except Exception:
        app.logger.exception("Resume analysis failed")
        return jsonify({"error": "Unable to analyze the resume. Please try again."}), 500

@app.errorhandler(413)
def upload_too_large(error):
    return jsonify({"error": "Upload exceeds the 10 MB request limit."}), 413

# ==============================
# RUN APP
# ==============================

if __name__ == "__main__":

    app.run(
        debug=False
    )
