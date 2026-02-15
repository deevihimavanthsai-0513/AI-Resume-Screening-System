import spacy

# Load NLP model
nlp = spacy.load("en_core_web_sm")

# Predefined skill list (we can expand later)
SKILLS = [
    "python", "java", "c++", "machine learning", "deep learning",
    "data analysis", "sql", "mongodb", "flask",
    "tensorflow", "pandas", "numpy", "html", "css", "javascript"
]

def extract_skills(text):
    doc = nlp(text.lower())
    found_skills = []

    for skill in SKILLS:
        if skill in text.lower():
            found_skills.append(skill)

    return list(set(found_skills))
