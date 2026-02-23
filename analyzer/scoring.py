import re

def calculate_ats_score(text):
    score = 0
    feedback = []

    text_lower = text.lower()

    # Contact Info Check (Very Simple Heuristic)
    if re.search(r'\b\d{10}\b', text):
        score += 20
    else:
        feedback.append("No phone number detected")

    if "@" in text:
        score += 20
    else:
        feedback.append("No email detected")

    # Skills Section Check
    if "skills" in text_lower:
        score += 20
    else:
        feedback.append("No clear Skills section")

    # Experience Section Check
    if "experience" in text_lower:
        score += 20
    else:
        feedback.append("No Experience section")

    # Length Heuristic
    word_count = len(text.split())

    if 200 <= word_count <= 800:
        score += 20
    else:
        feedback.append("Resume length may be too short or too long")

    return score, feedback
