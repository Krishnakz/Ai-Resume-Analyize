import io
import os
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

# No actual credentials or network calls: model calls are replaced with fixture responses.
os.environ["GEMINI_API_KEY"] = "synthetic-test-key"
with patch("google.genai.Client"):
    import app as project

def pdf_bytes(text):
    # Minimal native-text PDF with a standard Type 1 font. All fixtures are fictional.
    safe = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = ("BT /F1 12 Tf 50 700 Td (" + safe + ") Tj ET").encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    result = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(result))
        result.extend(f"{i} 0 obj\n".encode() + obj + b"\nendobj\n")
    start = len(result)
    result.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        result.extend(f"{offset:010d} 00000 n \n".encode())
    result.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
    return io.BytesIO(result)

def mock_response(value):
    return SimpleNamespace(text=json.dumps(value))

from docx import Document

class AnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.web = project.app.test_client()

    def post(self, file, name="fictional.pdf", jd="Python, Flask, SQL"):
        return self.web.post("/analyze", data={"resume": (file, name), "jobDescription": jd}, content_type="multipart/form-data")

    def test_missing_fields(self):
        self.assertEqual(self.web.post("/analyze", data={}).status_code, 400)
        self.assertEqual(self.post(pdf_bytes("Sample"), jd="").status_code, 400)

    def test_invalid_file(self):
        self.assertEqual(self.post(io.BytesIO(b"not a pdf"), "fictional.txt").status_code, 400)
        self.assertEqual(self.post(io.BytesIO(b"not a pdf")).status_code, 400)

    def test_pdf_native_text_and_mocked_ai(self):
        with patch.object(project.client.models, "generate_content", return_value=mock_response({"ats_score": 75, "matching_skills": ["Python"]})) as call:
            response = self.post(pdf_bytes("Fictional example: Python and Flask"))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json["ats_score"], 75)
            self.assertIn("Fictional example", call.call_args.kwargs["contents"])

    def test_docx_extraction_and_mocked_ai(self):
        d = Document()
        d.add_paragraph("Fictional example: SQL")
        buf = io.BytesIO()
        d.save(buf)
        buf.seek(0)
        with patch.object(project.client.models, "generate_content", return_value=mock_response({"job_match": 60})) as call:
            response = self.post(buf, "fictional.docx")
            self.assertEqual(response.status_code, 200)
            self.assertIn("Fictional example: SQL", call.call_args.kwargs["contents"])

    def test_private_paths_denied(self):
        for path in ("/.env", "/app.py", "/uploads/example.pdf"):
            self.assertEqual(self.web.get(path).status_code, 404)

    def test_request_size_limit(self):
        self.assertEqual(self.post(io.BytesIO(b"x" * (10 * 1024 * 1024 + 1))).status_code, 413)

    def test_invalid_ai_json_object(self):
        with patch.object(project.client.models, "generate_content", return_value=mock_response([])):
            self.assertEqual(self.post(pdf_bytes("Fictional sample")).status_code, 502)

if __name__ == "__main__":
    unittest.main()
