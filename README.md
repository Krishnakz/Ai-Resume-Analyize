# AI Resume Analyzer — Job Description & Resume Match

A web prototype for students and job seekers to explore how a resume relates to a target job description.

## Technical implementation
- HTML, CSS and JavaScript frontend: file selection, job-description word count, skill tags and visual score indicators.
- Flask `POST /analyze` endpoint accepts a resume and job description.
- `pypdf.PdfReader` iterates pages and extracts PDF text; `python-docx.Document` extracts DOCX paragraphs. Empty or unsupported files produce validation errors.
- The server sends extracted text and the job description to Gemini via the Google GenAI SDK using a structured prompt; cleans Markdown JSON wrappers and parses the response.
- Results include estimated ATS and matching scores, matching and missing skills, strengths, weaknesses, suggestions, a rewritten summary and interview questions.

## Run locally
1. Install Python 3.11 or compatible, clone the repository and create a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Create a private local `.env` with `GEMINI_API_KEY=your_own_key`. Never commit credentials.
4. Run `python app.py` for local development, then open http://127.0.0.1:5000/.
5. Use a fictional PDF or DOCX resume and a sample job description. Check that skill gaps, suggested improvements and estimated scores appear. Test missing job descriptions, empty files and unsupported extensions.

## Limitations and privacy
The scores are AI-generated estimates, not a validated ATS score or a model trained on hiring outcomes. Native text PDFs and DOCX paragraphs are supported; scanned PDFs require OCR, and complex layouts may not extract correctly. The current prototype transmits extracted resume text to an external Gemini service; use synthetic or consented documents only, and avoid public deployment until upload handling, file isolation, cleanup on failures, static-route restrictions and privacy controls are hardened. The application deletes the temporary file on its successful analysis path. No benchmark or real applicant data is included.
