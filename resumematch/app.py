import io
from flask import Flask, jsonify, render_template, request, send_file
from .core import analyse, report_markdown

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

SAMPLE_RESUME = """Alex Developer
alex@example.com | github.com/alexdev | linkedin.com/in/alexdev

Summary
Full-stack developer who builds web apps with React, Node.js and Django.

Skills
Python, JavaScript, React, Node.js, Express, Django, Flutter, Firebase,
MongoDB, MySQL, HTML, CSS, Git, GitHub, REST API, Responsive Design

Experience
Web Developer Intern — CodeAlpha (2026)
- Built a Django e-commerce store with authentication and payments
- Developed REST API endpoints used by 200 users
- Automated invoice generation, reduced manual work by 60%

Projects
InvoiceFlow — bulk PDF invoice generator (Python, Flask) that turns a CSV
of orders into branded PDF invoices in seconds, with automated tests.
ShopHub — Django e-commerce platform with MySQL, cart, checkout and an
admin dashboard for managing products, orders and customers.
FileTidy — smart file organiser that sorts messy folders by type and month
and flags exact duplicate files by content hash before download.

Education
BS Software Engineering, City University (2024-2029)

Certifications
Udemy Django certificate
"""

SAMPLE_JOB = """Full-Stack Developer (Remote)
We need a developer with React, Node.js, Express and MongoDB experience.
You will build REST API services, write unit testing with Jest, and deploy
with Docker on AWS. Experience with TypeScript, CI/CD and GraphQL is a plus.
Strong communication, problem solving and teamwork matter. Python or Django
experience is welcome. Responsive design and Git are required every day.
"""

def _read_upload(file):
    name = (file.filename or "").lower()
    data = file.read()
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    return data.decode("utf-8", errors="ignore")

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/api/sample")
def sample():
    return jsonify(resume=SAMPLE_RESUME, job=SAMPLE_JOB)

@app.post("/api/analyse")
def api_analyse():
    resume = request.form.get("resume", "")
    job = request.form.get("job", "")
    f = request.files.get("resume_file")
    if f and f.filename:
        try:
            resume = _read_upload(f)
        except Exception:
            return jsonify(error="Could not read that file. Try a .txt or text-based .pdf resume."), 400
    try:
        return jsonify(analyse(resume, job))
    except ValueError as e:
        return jsonify(error=str(e)), 400

@app.post("/api/report")
def api_report():
    data = request.get_json(force=True, silent=True) or {}
    try:
        result = analyse(data.get("resume", ""), data.get("job", ""))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    buf = io.BytesIO(report_markdown(result).encode())
    return send_file(buf, mimetype="text/markdown", as_attachment=True,
                     download_name="resumematch-report.md")
