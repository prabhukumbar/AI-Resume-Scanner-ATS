import re
from flask import Flask, render_template, request
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# --------------------------
# Utility functions
# --------------------------

KNOWN_SKILLS = [
    "python", "java", "c++", "c", "html", "css", "javascript", "php",
    "mysql", "mongodb", "nosql", "aws", "git", "flask", "django",
    "react", "node.js", "node", "data structures", "algorithms",
    "oop", "object oriented programming", "machine learning", "nlp"
]


def extract_text_from_pdf(file_storage):
    """
    Takes a FileStorage object (uploaded PDF) and returns extracted text.
    """
    reader = PdfReader(file_storage)
    all_text = []
    for page in reader.pages:
        try:
            all_text.append(page.extract_text() or "")
        except Exception:
            # If any page fails, just skip it
            continue
    return "\n".join(all_text)


def extract_email(text):
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None


def extract_phone(text):
    # Very simple: look for 10-digit number
    match = re.search(r"\b[6-9]\d{9}\b", text)
    return match.group(0) if match else None


def extract_skills(text):
    text_lower = text.lower()
    found_skills = set()
    for skill in KNOWN_SKILLS:
        if skill.lower() in text_lower:
            found_skills.add(skill)
    return sorted(found_skills)


def extract_projects(text):
    """
    Very basic heuristic: split by lines and pick those containing 'project'
    or looking like a project heading.
    """
    projects = []
    for line in text.splitlines():
        clean = line.strip()
        if not clean:
            continue
        if "project" in clean.lower():
            projects.append(clean)
    return projects[:5]  # limit to first 5


def extract_education(text):
    """
    Simple heuristic: lines containing BE/B.Tech/Bachelor/University/College.
    """
    keywords = ["b.e", "btech", "b.tech", "bachelor", "university", "college", "institute"]
    education_lines = []
    for line in text.splitlines():
        low = line.lower()
        if any(k in low for k in keywords):
            education_lines.append(line.strip())
    return education_lines[:5]


def calculate_similarity(resume_text, jd_text):
    """
    TF-IDF + cosine similarity between resume text and job description.
    Returns percentage (0-100).
    """
    if not jd_text.strip():
        return None
    texts = [resume_text, jd_text]
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(texts)
    sim = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
    return round(sim * 100, 2)


def get_resume_score(parsed):
    """
    Simple scoring out of 100 based on presence of fields.
    """
    score = 0

    # Contact info
    if parsed.get("email") and parsed.get("phone"):
        score += 25

    # Skills
    skills = parsed.get("skills", [])
    if len(skills) >= 3:
        score += 25
    if len(skills) >= 7:
        score += 10  # bonus

    # Projects
    projects = parsed.get("projects", [])
    if len(projects) >= 1:
        score += 15
    if len(projects) >= 3:
        score += 5  # bonus

    # Education
    education = parsed.get("education", [])
    if education:
        score += 20

    return min(score, 100)


def get_suggestions(parsed, match_score=None):
    """
    Generate simple text suggestions based on parsed data & match score.
    """
    suggestions = []

    if not parsed.get("email"):
        suggestions.append("Add a professional email address in your resume.")
    if not parsed.get("phone"):
        suggestions.append("Include a valid phone number with country code or 10 digits.")

    skills = parsed.get("skills", [])
    if len(skills) < 5:
        suggestions.append("Add more technical skills relevant to your target roles.")
    if "python" not in [s.lower() for s in skills]:
        suggestions.append("If you know Python, explicitly mention it in your Skills section.")

    projects = parsed.get("projects", [])
    if len(projects) < 2:
        suggestions.append("Add at least 2–3 projects with clear responsibilities and technologies used.")

    education = parsed.get("education", [])
    if not education:
        suggestions.append("Include your education details (degree, college, year).")

    if match_score is not None:
        if match_score < 60:
            suggestions.append("Your resume does not match the job description well. Tailor your skills and projects to include keywords from the JD.")
        elif match_score < 80:
            suggestions.append("Decent match with the job description. You can still improve by adding more role-specific keywords.")

    if not suggestions:
        suggestions.append("Your resume looks strong. Consider customizing it slightly for each job application.")

    return suggestions

# --------------------------
# Routes
# --------------------------


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("resume")
        jd_text = request.form.get("job_description", "")

        if not file:
            return render_template("index.html", error="Please upload a PDF resume.")

        if not file.filename.lower().endswith(".pdf"):
            return render_template("index.html", error="Only PDF files are supported.")

        try:
            resume_text = extract_text_from_pdf(file)
        except Exception as e:
            return render_template("index.html", error=f"Error reading PDF: {e}")

        if not resume_text.strip():
            return render_template("index.html", error="Could not extract text from the PDF. Try another file.")

        # Basic parsing
        email = extract_email(resume_text)
        phone = extract_phone(resume_text)
        skills = extract_skills(resume_text)
        projects = extract_projects(resume_text)
        education = extract_education(resume_text)

        parsed = {
            "email": email,
            "phone": phone,
            "skills": skills,
            "projects": projects,
            "education": education,
        }

        # Scoring
        resume_score = get_resume_score(parsed)

        # JD match
        match_score = calculate_similarity(resume_text, jd_text) if jd_text.strip() else None

        # Suggestions
        suggestions = get_suggestions(parsed, match_score)

        # Limit resume preview
        preview_text = resume_text[:2000]  # first 2000 chars

        return render_template(
            "result.html",
            parsed=parsed,
            resume_score=resume_score,
            match_score=match_score,
            jd_text=jd_text,
            preview_text=preview_text,
            suggestions=suggestions
        )

    return render_template("index.html")
    

if __name__ == "__main__":
    app.run(debug=True)
