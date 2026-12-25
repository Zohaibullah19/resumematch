"""ResumeMatch core: honest keyword matching between a resume and a job post.

This is a transparent heuristic, not a real ATS. It extracts known skills
from both texts, scores coverage, and checks basic resume structure.
"""
import re
from collections import Counter

# canonical skill -> aliases (lowercase). Aliases match on word boundaries.
SKILLS = {
    "Python": ["python"], "JavaScript": ["javascript", "js"], "TypeScript": ["typescript", "ts"],
    "React": ["react", "react.js", "reactjs"], "Node.js": ["node.js", "nodejs", "node"],
    "Express": ["express", "express.js"], "Django": ["django"], "Flask": ["flask"],
    "FastAPI": ["fastapi"], "Flutter": ["flutter"], "Dart": ["dart"], "Firebase": ["firebase"],
    "Kotlin": ["kotlin"], "Java": ["java"], "C++": ["c++"], "C#": ["c#"], "PHP": ["php"],
    "Laravel": ["laravel"], "HTML": ["html", "html5"], "CSS": ["css", "css3"],
    "Tailwind CSS": ["tailwind", "tailwind css"], "Bootstrap": ["bootstrap"],
    "Vue.js": ["vue", "vue.js", "vuejs"], "Angular": ["angular"], "Next.js": ["next.js", "nextjs"],
    "MongoDB": ["mongodb", "mongo"], "MySQL": ["mysql"], "PostgreSQL": ["postgresql", "postgres"],
    "SQLite": ["sqlite"], "Redis": ["redis"], "SQL": ["sql"], "REST API": ["rest api", "restful", "rest apis"],
    "GraphQL": ["graphql"], "Git": ["git"], "GitHub": ["github"], "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"], "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"], "Google Cloud": ["google cloud", "gcp"], "Linux": ["linux"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous delivery"],
    "Testing": ["unit testing", "unit tests", "testing", "pytest", "jest"],
    "Machine Learning": ["machine learning", "ml"], "Data Analysis": ["data analysis", "data analytics"],
    "Pandas": ["pandas"], "NumPy": ["numpy"], "Excel": ["excel", "spreadsheets"],
    "Figma": ["figma"], "UI/UX": ["ui/ux", "ux design", "ui design"],
    "Agile": ["agile"], "Scrum": ["scrum"], "Communication": ["communication"],
    "Teamwork": ["teamwork", "team player", "collaboration"], "Problem Solving": ["problem solving", "problem-solving"],
    "Leadership": ["leadership"], "Project Management": ["project management"],
    "SEO": ["seo"], "WordPress": ["wordpress"], "Shopify": ["shopify"],
    "Android": ["android"], "iOS": ["ios"], "React Native": ["react native"],
    "Authentication": ["authentication", "oauth", "jwt"], "Payment Integration": ["stripe", "payment integration", "payments"],
    "WebSockets": ["websockets", "websocket", "socket.io"], "Celery": ["celery"],
    "Microservices": ["microservices"], "System Design": ["system design"],
    "Data Structures": ["data structures"], "Algorithms": ["algorithms"],
    "Object-Oriented Programming": ["object-oriented", "oop"],
    "Responsive Design": ["responsive design", "responsive"],
    "Accessibility": ["accessibility", "a11y"], "Performance Optimization": ["performance optimization", "optimisation", "optimization"],
    "Debugging": ["debugging"], "Code Review": ["code review", "code reviews"],
    "Technical Writing": ["technical writing", "documentation"],
    "Customer Support": ["customer support", "customer service"],
    "Sales": ["sales"], "Marketing": ["marketing"], "Content Writing": ["content writing"],
    "Video Editing": ["video editing"], "Graphic Design": ["graphic design"],
    "Canva": ["canva"], "Photoshop": ["photoshop"], "Illustrator": ["illustrator"],
    "Time Management": ["time management"], "Remote Work": ["remote work", "remote"],
    "English": ["english"], "Urdu": ["urdu"],
}

SECTIONS = {
    "Experience": ["experience", "work history", "employment"],
    "Education": ["education", "university", "degree", "bachelor", "master"],
    "Skills": ["skills", "technical skills", "technologies"],
    "Projects": ["projects", "portfolio"],
    "Summary": ["summary", "objective", "profile", "about"],
    "Certifications": ["certification", "certifications", "certificate", "certificates"],
}

ACTION_VERBS = ["built", "developed", "designed", "led", "created", "implemented",
    "improved", "automated", "launched", "delivered", "optimized", "optimised",
    "reduced", "increased", "managed", "shipped", "integrated", "deployed",
    "maintained", "collaborated", "solved", "wrote", "tested", "published"]

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
URL_RE = re.compile(r"(https?://|www\.|github\.com|linkedin\.com)", re.I)
NUMBER_RE = re.compile(r"\b\d+(\.\d+)?\s*(%|percent|users|clients|projects|hours|days|weeks|months|years|x)\b", re.I)

def _count_alias(text_low, alias):
    pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"
    return len(re.findall(pattern, text_low))

def extract_skills(text):
    """Return {canonical: count} for known skills found in text."""
    low = (text or "").lower()
    found = {}
    # Longest aliases first so e.g. "react native" wins over "react" counting is still fine;
    # we simply count every alias of each canonical skill.
    for canonical, aliases in SKILLS.items():
        total = sum(_count_alias(low, a) for a in aliases)
        if total:
            found[canonical] = total
    # Avoid double-crediting generic SQL when only MySQL/PostgreSQL/SQLite appear is fine:
    # "mysql" does not match the \bsql\b boundary, so no false SQL hit.
    return found

def detect_sections(resume):
    low = (resume or "").lower()
    return {name: any(_count_alias(low, kw) for kw in kws) for name, kws in SECTIONS.items()}

def analyse(resume, job):
    resume = (resume or "").strip()
    job = (job or "").strip()
    if not resume:
        raise ValueError("Paste or upload your resume first.")
    if not job:
        raise ValueError("Paste the job description first.")
    job_skills = extract_skills(job)
    resume_skills = extract_skills(resume)
    matched = sorted([s for s in job_skills if s in resume_skills],
                     key=lambda s: -job_skills[s])
    missing = sorted([s for s in job_skills if s not in resume_skills],
                     key=lambda s: -job_skills[s])
    extra = sorted([s for s in resume_skills if s not in job_skills])
    total = len(job_skills)
    score = round(100 * len(matched) / total) if total else 0
    # Weighted by how often the job repeats each skill (importance signal).
    weight_total = sum(job_skills.values())
    weighted = round(100 * sum(job_skills[s] for s in matched) / weight_total) if weight_total else 0
    sections = detect_sections(resume)
    words = len(resume.split())
    verbs = sorted({v for v in ACTION_VERBS if _count_alias(resume.lower(), v)})
    quantified = NUMBER_RE.findall(resume)
    checks = [
        {"label": "Contact email found", "ok": bool(EMAIL_RE.search(resume))},
        {"label": "Profile / portfolio link found", "ok": bool(URL_RE.search(resume))},
        {"label": "Experience section", "ok": sections["Experience"]},
        {"label": "Education section", "ok": sections["Education"]},
        {"label": "Skills section", "ok": sections["Skills"]},
        {"label": "Projects section", "ok": sections["Projects"]},
        {"label": "Action verbs used (3+)", "ok": len(verbs) >= 3},
        {"label": "Quantified results (numbers/%)", "ok": len(quantified) >= 1},
        {"label": "Length 150–900 words", "ok": 150 <= words <= 900},
    ]
    suggestions = []
    if missing:
        top = ", ".join(missing[:5])
        suggestions.append(f"Add the missing job keywords you genuinely have experience with: {top}. "
                           "Only add skills you can honestly demonstrate.")
    if not sections["Projects"]:
        suggestions.append("Add a Projects section with 2–3 real projects and links — proof beats claims.")
    if len(quantified) == 0:
        suggestions.append("Quantify at least one result (users, %, time saved) instead of only listing duties.")
    if len(verbs) < 3:
        suggestions.append("Start bullet points with action verbs: built, automated, improved, shipped.")
    if not URL_RE.search(resume):
        suggestions.append("Add a GitHub or portfolio link so a human can verify your work in one click.")
    if words < 150:
        suggestions.append("Your resume text is very short — expand experience and project details.")
    elif words > 900:
        suggestions.append("Your resume is long — trim to the most relevant experience for this job.")
    if not suggestions:
        suggestions.append("Strong match. Tailor the summary line to this exact role before applying.")
    grade = ("Excellent match" if score >= 80 else "Good match" if score >= 60
             else "Partial match" if score >= 40 else "Weak match — tailor before applying")
    return {
        "score": score, "weighted_score": weighted, "grade": grade,
        "matched": [{"skill": s, "job_mentions": job_skills[s], "resume_mentions": resume_skills[s]} for s in matched],
        "missing": [{"skill": s, "job_mentions": job_skills[s]} for s in missing],
        "extra_skills": extra,
        "job_skill_count": total, "matched_count": len(matched),
        "resume_words": words, "sections": sections,
        "action_verbs": verbs, "quantified_count": len(quantified),
        "checks": checks, "checks_passed": sum(1 for c in checks if c["ok"]),
        "suggestions": suggestions,
    }

def report_markdown(result):
    lines = ["# ResumeMatch report", "",
             f"**Match score:** {result['score']}% ({result['grade']})",
             f"**Weighted by job emphasis:** {result['weighted_score']}%",
             f"**Skills matched:** {result['matched_count']} of {result['job_skill_count']}", "",
             "## Matched skills"]
    lines += [f"- {m['skill']} (job mentions: {m['job_mentions']})" for m in result["matched"]] or ["- None"]
    lines += ["", "## Missing keywords (add only if true)"]
    lines += [f"- {m['skill']} (job mentions: {m['job_mentions']})" for m in result["missing"]] or ["- None"]
    lines += ["", "## Suggestions"] + [f"- {s}" for s in result["suggestions"]]
    lines += ["", "_Generated by ResumeMatch — a transparent keyword heuristic, not a real ATS._"]
    return "\n".join(lines) + "\n"
