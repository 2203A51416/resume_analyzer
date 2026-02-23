ROLE_KEYWORDS = {
    "frontend_developer": [
        "react", "javascript", "html", "css", "redux",
        "responsive", "web", "ui", "rest api"
    ],

    "backend_developer": [
        "python", "java", "api", "database", "sql",
        "authentication", "server", "flask", "django"
    ],

    "data_scientist": [
        "python", "machine learning", "pandas",
        "numpy", "model", "data analysis", "statistics"
    ]
}
def find_missing_keywords(text, role):
    text_lower = text.lower()
    missing = []

    if role not in ROLE_KEYWORDS:
        return []

    for keyword in ROLE_KEYWORDS[role]:
        if keyword not in text_lower:
            missing.append(keyword)

    return missing
