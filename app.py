from flask import Flask, request, render_template
import os
from utils.parser import extract_resume_text
from utils.skill_extractor import extract_skills
from model.model import calculate_similarity

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

@app.route("/", methods=["GET", "POST"])
def home():
    results = []

    if request.method == "POST":
        files = request.files.getlist("resume")
        job_desc = request.form["job_desc"]

        for file in files:
            if file:
                filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
                file.save(filepath)

                resume_text = extract_resume_text(filepath)
                skills = extract_skills(resume_text)
                score = calculate_similarity(resume_text, job_desc)

                results.append({
                    "name": file.filename,
                    "score": score,
                    "skills": ", ".join(skills)
                })

        results = sorted(results, key=lambda x: x["score"], reverse=True)

    return render_template("index.html", results=results)

if __name__ == "__main__":
    app.run(debug=True)
