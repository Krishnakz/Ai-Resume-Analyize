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
The scores are AI-generated estimates, not a validated ATS score or a model trained on hiring outcomes. Native text PDFs and DOCX paragraphs are supported; scanned PDFs require OCR, and complex layouts may not extract correctly. The current prototype transmits extracted resume text to an external Gemini service; use synthetic or consented documents only, and The server parses uploads in memory without storing them in a publicly served path; only the frontend CSS and JavaScript files are served by the static route. The request size is limited to 10 MB. Do not deploy for real applicant data until consent, authentication, retention controls, and independent evaluation are in place. No benchmark or real applicant data is included.

## Reproducible verification (2026-12-26)
Run `python -m unittest test_portfolio -v` after installing requirements. The 7 automated cases were executed locally and all passed. They use fictional native-text PDF and DOCX fixtures generated in memory and a mocked Gemini response; no credentials, applicant data, or network calls are required. Tests cover missing inputs, invalid file format/content, PDF and DOCX extraction, model JSON-shape validation, private-path denial, and oversized requests. These are functional regression tests, not measurements of model accuracy, fairness, real-world performance, or ATS validity.

[Reproducible tests](https://github.com/Krishnakz/Ai-Resume-Analyize/blob/main/test_portfolio.py)
