import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from resumematch.core import analyse, extract_skills, detect_sections, report_markdown
from resumematch.app import app, SAMPLE_RESUME, SAMPLE_JOB

def test_extract_basic():
    s = extract_skills("I use Python, React and Node.js daily")
    assert {"Python", "React", "Node.js"} <= set(s)

def test_alias_js():
    assert "JavaScript" in extract_skills("strong JS skills")

def test_mysql_not_sql():
    s = extract_skills("MySQL database")
    assert "MySQL" in s and "SQL" not in s

def test_react_native_and_react():
    s = extract_skills("React Native apps")
    assert "React Native" in s

def test_case_insensitive():
    assert "Docker" in extract_skills("DOCKER containers")

def test_counts_mentions():
    assert extract_skills("python python Python")["Python"] == 3

def test_no_false_positive_substring():
    # 'java' inside 'javascript' must not count as Java
    s = extract_skills("JavaScript only")
    assert "Java" not in s

def test_analyse_sample():
    r = analyse(SAMPLE_RESUME, SAMPLE_JOB)
    assert 0 < r["score"] < 100
    assert r["matched_count"] + len(r["missing"]) == r["job_skill_count"]

def test_missing_includes_docker_aws():
    r = analyse(SAMPLE_RESUME, SAMPLE_JOB)
    missing = {m["skill"] for m in r["missing"]}
    assert {"Docker", "AWS", "TypeScript"} <= missing

def test_matched_includes_react():
    r = analyse(SAMPLE_RESUME, SAMPLE_JOB)
    assert "React" in {m["skill"] for m in r["matched"]}

def test_perfect_match():
    r = analyse("Python React experience education skills projects a@b.com github.com/x built developed designed 50% " + "word "*160,
                "Python and React needed")
    assert r["score"] == 100

def test_zero_match():
    r = analyse("I cook food and drive cars every day for many years now", "Python Docker AWS")
    assert r["score"] == 0

def test_weighted_score():
    r = analyse("Python", "Python Python Python Docker")
    assert r["score"] == 50 and r["weighted_score"] == 75

def test_empty_resume_raises():
    with pytest.raises(ValueError): analyse("", "Python job")

def test_empty_job_raises():
    with pytest.raises(ValueError): analyse("Python dev", "  ")

def test_sections():
    s = detect_sections(SAMPLE_RESUME)
    assert s["Experience"] and s["Education"] and s["Skills"] and s["Projects"]

def test_checks_and_suggestions():
    r = analyse(SAMPLE_RESUME, SAMPLE_JOB)
    assert r["checks_passed"] >= 7
    assert any("Docker" in s or "missing" in s for s in r["suggestions"])

def test_quantified_detected():
    assert analyse(SAMPLE_RESUME, SAMPLE_JOB)["quantified_count"] >= 1

def test_report_markdown():
    md = report_markdown(analyse(SAMPLE_RESUME, SAMPLE_JOB))
    assert "Match score" in md and "Missing keywords" in md and "not a real ATS" in md

@pytest.fixture()
def client():
    app.config["TESTING"] = True
    return app.test_client()

def test_health(client):
    assert client.get("/health").json == {"status": "ok"}

def test_home(client):
    assert b"ResumeMatch" in client.get("/").data

def test_sample_endpoint(client):
    d = client.get("/api/sample").json
    assert "React" in d["resume"] and "Docker" in d["job"]

def test_api_analyse(client):
    r = client.post("/api/analyse", data={"resume": SAMPLE_RESUME, "job": SAMPLE_JOB})
    assert r.status_code == 200 and r.json["score"] > 0

def test_api_analyse_error(client):
    r = client.post("/api/analyse", data={"resume": "", "job": "x"})
    assert r.status_code == 400

def test_api_txt_upload(client):
    import io
    r = client.post("/api/analyse", data={
        "job": "Python and Docker",
        "resume_file": (io.BytesIO(b"Python developer, experience, skills"), "cv.txt")},
        content_type="multipart/form-data")
    assert r.status_code == 200
    assert {m["skill"] for m in r.json["missing"]} == {"Docker"}

def test_api_report(client):
    r = client.post("/api/report", json={"resume": SAMPLE_RESUME, "job": SAMPLE_JOB})
    assert r.status_code == 200 and b"ResumeMatch report" in r.data
