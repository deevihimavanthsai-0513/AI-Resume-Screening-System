from flask import Flask, request, render_template
import os
import pandas as pd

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

                filepath = os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    file.filename
                )

                file.save(filepath)

                # Extract Resume Text
                resume_text = extract_resume_text(filepath)

                # Extract Skills
                resume_skills = extract_skills(resume_text)
                job_skills = extract_skills(job_desc)

                # Semantic Similarity
                semantic_score = calculate_similarity(
                    resume_text,
                    job_desc
                )

                # Skill Matching
                matched_skills = list(
                    set(job_skills).intersection(
                        set(resume_skills)
                    )
                )

                missing_skills = list(
                    set(job_skills) - set(resume_skills)
                )

                # Skill Match Score
                if len(job_skills) > 0:
                    skill_score = (
                        len(matched_skills) /
                        len(job_skills)
                    ) * 100
                else:
                    skill_score = 0

                # Hybrid Score
                final_score = (
                    semantic_score * 0.7 +
                    skill_score * 0.3
                )

                # Recruiter Explanation
                explanation = (
                    f"Matched {len(matched_skills)} required skills. "
                    f"Semantic match score: {round(semantic_score, 2)}%. "
                    f"Missing {len(missing_skills)} skills."
                )

                results.append({
                    "name": file.filename,
                    "semantic_score": round(semantic_score, 2),
                    "skill_score": round(skill_score, 2),
                    "score": round(final_score, 2),
                    "skills": matched_skills,
                    "missing": missing_skills,
                    "explanation": explanation
                })

        # Sort Candidates
        results = sorted(
            results,
            key=lambda x: x["score"],
            reverse=True
        )

        # Assign Rank
        for index, candidate in enumerate(
                results,
                start=1):

            candidate["rank"] = index

        # Export CSV
        csv_data = []

        for candidate in results:

            csv_data.append({
                "Rank": candidate["rank"],
                "Candidate": candidate["name"],
                "Final Score": candidate["score"],
                "Semantic Score": candidate["semantic_score"],
                "Skill Score": candidate["skill_score"],
                "Matched Skills": ", ".join(candidate["skills"]),
                "Missing Skills": ", ".join(candidate["missing"]),
                "Explanation": candidate["explanation"]
            })

        df = pd.DataFrame(csv_data)

        df.to_csv(
            "candidate_rankings.csv",
            index=False
        )

    return render_template(
        "index.html",
        results=results
    )


if __name__ == "__main__":
    app.run(debug=True)