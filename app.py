
from werkzeug.security import generate_password_hash, check_password_hash
from flask import (
    Flask, render_template, request, session,
    redirect, url_for
)
from functools import wraps
import json
from PyPDF2 import PdfReader
from database import get_connection, create_tables

app = Flask(__name__)
app.secret_key = "skill_gap_analyzer_dev_key"


# =====================================
# LOGIN PROTECTION
# =====================================

def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)
    return wrapper


# =====================================
# JOB ROLES AND REQUIRED SKILLS
# =====================================

job_roles = {
    "Software Developer": ["Python", "Java", "Data Structures", "Algorithms", "Git"],
    "Python Developer": ["Python", "SQL", "Flask", "APIs", "Git"],
    "Java Developer": ["Java", "OOP", "SQL", "Spring Boot", "Git"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "Responsive Design", "Git"],
    "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "Git"],
    "Backend Developer": ["Python", "SQL", "APIs", "Databases", "Git"],
    "Full Stack Developer": ["HTML", "CSS", "JavaScript", "Python", "SQL", "APIs"],
    "Mobile App Developer": ["Java", "Kotlin", "APIs", "Databases", "Git"],
    "Data Analyst": ["Python", "SQL", "Excel", "Statistics", "Power BI"],
    "Data Scientist": ["Python", "SQL", "Statistics", "Machine Learning", "Pandas"],
    "Data Engineer": ["Python", "SQL", "ETL", "Databases", "Cloud Computing"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "Statistics", "Pandas", "Scikit-learn"],
    "AI Engineer": ["Python", "Machine Learning", "Deep Learning", "APIs", "Mathematics"],
    "Business Analyst": ["Excel", "SQL", "Communication", "Data Analysis", "Power BI"],
    "Business Intelligence Analyst": ["SQL", "Excel", "Power BI", "Data Modeling", "Data Analysis"],
    "Cybersecurity Analyst": ["Networking", "Linux", "Cybersecurity", "Python", "Risk Analysis"],
    "Cloud Engineer": ["Linux", "Networking", "Cloud Computing", "Python", "Docker"],
    "DevOps Engineer": ["Linux", "Git", "Docker", "CI/CD", "Cloud Computing"],
    "Network Engineer": ["Networking", "Linux", "Troubleshooting", "Cybersecurity", "Cloud Computing"],
    "System Administrator": ["Linux", "Networking", "System Administration", "Security", "Scripting"],
    "UI/UX Designer": ["UI Design", "UX Research", "Wireframing", "Prototyping", "Figma"],
    "Graphic Designer": ["Graphic Design", "Typography", "Color Theory", "Photoshop", "Illustrator"],
    "Product Designer": ["UI Design", "UX Research", "Prototyping", "Figma", "Communication"],
    "Software Tester": ["Testing", "Test Cases", "Bug Reporting", "SQL", "SDLC"],
    "QA Engineer": ["Testing", "Test Cases", "Automation Testing", "SQL", "SDLC"],
    "Automation Tester": ["Python", "Selenium", "Testing", "Test Automation", "Git"],
    "Project Manager": ["Project Planning", "Communication", "Leadership", "Risk Management", "Agile"],
    "Product Manager": ["Product Strategy", "Communication", "Data Analysis", "Agile", "User Research"],
    "Digital Marketing Specialist": ["SEO", "Content Marketing", "Social Media", "Analytics", "Email Marketing"],
    "HR Analyst": ["Excel", "Data Analysis", "Communication", "HR Analytics", "Reporting"],
    "Financial Analyst": ["Excel", "Financial Modeling", "Accounting", "Data Analysis", "Forecasting"],
    "Accountant": ["Accounting", "Excel", "Financial Reporting", "Taxation", "Bookkeeping"],
    "Database Administrator": ["SQL", "Database Management", "Backup and Recovery", "Security", "Performance Tuning"],
    "Technical Support Engineer": ["Troubleshooting", "Networking", "Operating Systems", "Communication", "Customer Support"],
    "IT Consultant": ["Networking", "Problem Solving", "Communication", "Cloud Computing", "Project Planning"],
    "Game Developer": ["Python", "C#", "Game Design", "Mathematics", "Git"],
    "Blockchain Developer": ["Python", "Cryptography", "Blockchain", "Smart Contracts", "Git"],
    "Embedded Systems Engineer": ["C", "C++", "Microcontrollers", "Electronics", "Debugging"],
    "Robotics Engineer": ["Python", "C++", "Robotics", "Mathematics", "Sensors"],
    "Technical Writer": ["Technical Writing", "Documentation", "Communication", "Research", "Editing"]
}


# =====================================
# CREATE DATABASE TABLES
# =====================================

create_tables()


# =====================================
# HOME PAGE
# =====================================

@app.route("/")
@login_required
def home():
    return render_template(
        "index.html",
        job_roles=sorted(job_roles.keys())
    )


# =====================================
# MANUAL SKILL ANALYSIS
# =====================================

@app.route("/analyze", methods=["POST"])
@login_required
def analyze():

    name = request.form.get("name", "").strip()
    target_job = request.form.get("target_job", "").strip()
    skills_text = request.form.get("skills", "").strip()

    if not name or target_job not in job_roles or not skills_text:
        return "Please enter your name, skills, and select a valid job role.", 400

    current_skills = [
        skill.strip()
        for skill in skills_text.split(",")
        if skill.strip()
    ]

    if not current_skills:
        return "Please enter at least one skill.", 400

    current_skill_set = {
        skill.casefold() for skill in current_skills
    }

    required_skills = job_roles[target_job]

    matched_skills = [
        skill for skill in required_skills
        if skill.casefold() in current_skill_set
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill.casefold() not in current_skill_set
    ]

    match_percentage = round(
        len(matched_skills) / len(required_skills) * 100
    )

    suggestions = [
        f"Start learning {skill} through tutorials and practical exercises."
        for skill in missing_skills
    ]

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO skill_analyses
            (user_id, target_job, matched_skills, missing_skills,
             match_percentage, analysis_type)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                target_job,
                json.dumps(matched_skills),
                json.dumps(missing_skills),
                match_percentage,
                "Manual"
            )
        )

        connection.commit()

    except Exception:
        app.logger.exception("Could not save manual analysis")
        return "Unable to save your analysis. Please try again.", 500

    finally:
        connection.close()

    return render_template(
        "result.html",
        name=name,
        target_job=target_job,
        current_skills=current_skills,
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        suggestions=suggestions,
        match_percentage=match_percentage
    )


# =====================================
# RESUME UPLOAD PAGE
# =====================================

@app.route("/resume")
@login_required
def resume():
    return render_template(
        "resume.html",
        job_roles=sorted(job_roles.keys())
    )


# =====================================
# RESUME ANALYSIS
# =====================================

@app.route("/resume-analyze", methods=["POST"])
@login_required
def resume_analyze():

    uploaded_file = request.files.get("resume")
    target_job = request.form.get("target_job", "").strip()

    if not uploaded_file or uploaded_file.filename == "":
        return "Please upload a PDF resume.", 400

    if not uploaded_file.filename.lower().endswith(".pdf"):
        return "Please upload a PDF file.", 400

    if target_job not in job_roles:
        return "Invalid job role selected.", 400

    connection = None

    try:
        pdf_reader = PdfReader(uploaded_file)

        resume_text = ""

        for page in pdf_reader.pages:
            resume_text += page.extract_text() or ""

        required_skills = job_roles[target_job]
        resume_text_lower = resume_text.casefold()

        matched_skills = [
            skill for skill in required_skills
            if skill.casefold() in resume_text_lower
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in matched_skills
        ]

        match_percentage = round(
            len(matched_skills) / len(required_skills) * 100
        )

        connection = get_connection()

        connection.execute(
            """
            INSERT INTO skill_analyses
            (user_id, target_job, matched_skills, missing_skills,
             match_percentage, analysis_type)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session["user_id"],
                target_job,
                json.dumps(matched_skills),
                json.dumps(missing_skills),
                match_percentage,
                "Resume"
            )
        )

        connection.commit()

    except Exception:
        app.logger.exception("Resume analysis failed")
        return "Unable to read or save this PDF. Please try another PDF resume.", 500

    finally:
        if connection is not None:
            connection.close()

    return render_template(
        "resume_result.html",
        target_job=target_job,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        match_percentage=match_percentage
    )


# =====================================
# DASHBOARD
# =====================================

@app.route("/dashboard")
@login_required
def dashboard():

    connection = get_connection()

    try:
        analyses = connection.execute(
            """
            SELECT * FROM skill_analyses
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (session["user_id"],)
        ).fetchall()

        total_analyses = len(analyses)

        average_match = (
            round(
                sum(row["match_percentage"] for row in analyses)
                / total_analyses
            )
            if total_analyses else 0
        )

        total_jobs = len({
            row["target_job"] for row in analyses
        })

        formatted_analyses = []

        for row in analyses:
            analysis = dict(row)

            analysis["missing_skills"] = ", ".join(
                json.loads(analysis["missing_skills"] or "[]")
            )

            analysis["analysis_type"] = (
                analysis.get("analysis_type") or "Manual"
            )

            formatted_analyses.append(analysis)

    finally:
        connection.close()

    return render_template(
        "dashboard.html",
        analyses=formatted_analyses,
        total_analyses=total_analyses,
        average_match=average_match,
        total_jobs=total_jobs
    )


# =====================================
# LEARNING ROADMAP
# =====================================

@app.route("/roadmap")
@login_required
def roadmap():

    connection = get_connection()

    try:
        analysis = connection.execute(
            """
            SELECT * FROM skill_analyses
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (session["user_id"],)
        ).fetchone()

    finally:
        connection.close()

    if analysis is None:
        return "Please complete a skill analysis first."

    missing_skills = json.loads(
        analysis["missing_skills"] or "[]"
    )

    learning_resources = {
        "Excel": "Learn Excel basics, formulas, and data tables.",
        "Statistics": "Learn mean, median, probability, and data interpretation.",
        "Power BI": "Learn dashboards, data visualization, and reports.",
        "Machine Learning": "Learn basic algorithms and model evaluation.",
        "Pandas": "Learn data cleaning and analysis using Pandas.",
        "JavaScript": "Learn JavaScript fundamentals and DOM manipulation.",
        "HTML": "Learn HTML elements and page structure.",
        "CSS": "Learn styling, layouts, and responsive design.",
        "SQL": "Learn queries, joins, and database operations.",
        "Python": "Learn Python fundamentals and practical programming."
    }

    roadmap_steps = []

    for skill in missing_skills:
        roadmap_steps.append({
            "skill": skill,
            "description": learning_resources.get(
                skill,
                f"Study the fundamentals and practice {skill} with small projects."
            )
        })

    return render_template(
        "roadmap.html",
        target_job=analysis["target_job"],
        roadmap=roadmap_steps
    )


# =====================================
# CAREER RECOMMENDATIONS
# =====================================

@app.route("/recommend")
def recommend():

    user_skills = request.args.get("skills", "")
    skills = [
        skill.strip().lower()
        for skill in user_skills.split(",")
    ]

    recommendations = []

    for role, required_skills in job_roles.items():

        matched = [
            skill for skill in required_skills
            if skill.lower() in skills
        ]

        if matched:
            percentage = round(
                len(matched) / len(required_skills) * 100
            )

            recommendations.append({
                "role": role,
                "percentage": percentage,
                "matched": matched
            })

    recommendations.sort(
        key=lambda item: item["percentage"],
        reverse=True
    )

    return render_template(
        "recommend.html",
        recommendations=recommendations
    )


# =====================================
# USER REGISTRATION
# =====================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:
            return "Please enter all details. Password must be at least 8 characters."

        connection = get_connection()

        try:
            hashed_password = generate_password_hash(password)

            connection.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
                """,
                (name, email, hashed_password)
            )

            connection.commit()

        except Exception:
            app.logger.exception("Registration failed")
            return "This email may already be registered. Try logging in."

        finally:
            connection.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# =====================================
# USER LOGIN
# =====================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_connection()

        try:
            user = connection.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

        finally:
            connection.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("home"))

        return "Invalid email or password."

    return render_template("login.html")


# =====================================
# USER LOGOUT
# =====================================

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# =====================================
# RUN APPLICATION
# =====================================
@app.route("/final")
@login_required
def final():
    return render_template("final.html")
if __name__ == "__main__":
    app.run(debug=True)
