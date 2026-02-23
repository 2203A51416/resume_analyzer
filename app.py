from flask import Flask, render_template, request
import os

from analyzer.parser import extract_text
from analyzer.scoring import calculate_ats_score
from analyzer.keywords import find_missing_keywords

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/analyze', methods=['POST'])
def analyze():

    file = request.files['resume']
    role = request.form.get('role')
    jd_text = request.form.get("jd", "").lower()

    if file:

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        text = extract_text(filepath)
        lower_text = text.lower()

        score, feedback = calculate_ats_score(text)
        missing = find_missing_keywords(text, role)

        penalty_reasons = []

        # ✅ Phone Check
        if not any(char.isdigit() for char in text):
            score -= 10
            penalty_reasons.append("No phone number detected")

        # ✅ Email Check
        if "@" not in text:
            score -= 10
            penalty_reasons.append("No email detected")
        # ✅ Resume Length Check
        if len(text.split()) < 150:
            score -= 15
            penalty_reasons.append("Resume content too short")
        # ✅ Skills Section Check
        if "skills" not in lower_text:
            score -= 10
            penalty_reasons.append("No skills section found")
        # ✅ Grammar Heuristic
        sentences = text.split(".")
        short_sentences = [s for s in sentences if len(s.split()) < 3]

        if len(short_sentences) > 5:
            score -= 10
            penalty_reasons.append("Poor sentence structure / grammar issues")

        # ✅ AI-Generated Heuristic
        repeated_phrases = lower_text.count("responsible for")

        if repeated_phrases > 3:
            score -= 10
            penalty_reasons.append("Text appears repetitive / AI-generated")

        buzzword_density = lower_text.count("utilize") + lower_text.count("leverage")

        if buzzword_density > 5:
            score -= 5
            penalty_reasons.append("Excessive buzzwords detected")

        # ✅ CORPORATE LIE DETECTOR 😈

        overclaim_words = ["expert", "master", "guru", "specialist", "ninja"]
        overclaims = sum(lower_text.count(w) for w in overclaim_words)

        if overclaims > 2:
            score -= 10
            penalty_reasons.append("Excessive self-proclaimed expertise detected")

        skill_keywords = [
            "python", "java", "c++", "react", "node", "django",
            "machine learning", "ai", "blockchain", "kubernetes"
        ]

        skill_count = sum(lower_text.count(skill) for skill in skill_keywords)
        project_mentions = lower_text.count("project")

        if skill_count > 8 and project_mentions < 2:
            score -= 15
            penalty_reasons.append("Many skills listed but few projects mentioned")

        if "kubernetes" in lower_text and "fresher" in lower_text:
            score -= 10
            penalty_reasons.append("Unusual enterprise tech claims for fresher profile")

        buzzwords = ["leveraged", "synergy", "dynamic", "innovative", "cutting-edge"]
        buzzword_hits = sum(lower_text.count(b) for b in buzzwords)

        if buzzword_hits > 4:
            score -= 5
            penalty_reasons.append("Buzzword-heavy content detected")

        if "highly motivated" in lower_text and "detail-oriented" in lower_text:
            score -= 5
            penalty_reasons.append("Generic resume phrases detected")

        # ✅ Job Description Match Logic 🔥

        match_score = 0

        if jd_text.strip():
            jd_words = set(jd_text.split())
            resume_words = set(lower_text.split())

            common = jd_words.intersection(resume_words)

            match_score = int(len(common) / len(jd_words) * 100)

        # Prevent negative score
        score = max(score, 0)

        # ✅ Verdict Logic
        if score >= 75:
            verdict = "✅ Strong Resume"
        elif score >= 60:
            verdict = "⚠ Decent Resume – Can Improve"
        else:
            verdict = "❌ Needs Major Improvement"

        return render_template(
            "result.html",
            score=score,
            message=feedback,
            keywords=missing,
            verdict=verdict,
            penalties=penalty_reasons,
            match=match_score
        )

    return render_template(
        "result.html",
        score=0,
        message="Upload failed",
        keywords=[],
        verdict="No Resume Analyzed",
        penalties=[],
        match=0
    )


if __name__ == '__main__':
    app.run(debug=True)