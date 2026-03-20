import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# -------------------------------
# CLEAN TEXT
# -------------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    return text

# -------------------------------
# REMOVE STOPWORDS + GET KEYWORDS
# -------------------------------
def get_keywords(text):
    stopwords = {
        'and','or','the','is','in','of','to','for','with','on','at','by',
        'a','an','be','this','that','should','have'
    }

    words = text.split()
    keywords = [word for word in words if word not in stopwords and len(word) > 2]

    return set(keywords)

# -------------------------------
# PROCESS RESUMES
# -------------------------------
def process_resumes(job_desc, resume_texts):
    results = []

    job_desc_clean = clean_text(job_desc)
    jd_keywords = get_keywords(job_desc_clean)

    # 🔥 Important skills list
    important_skills = [
        'python','java','sql','flask','django','machine','learning',
        'data','api','react','html','css','mysql','tensorflow'
    ]

    for i, resume in enumerate(resume_texts):
        resume_clean = clean_text(resume)

        # -------------------------------
        # TF-IDF SIMILARITY
        # -------------------------------
        vectorizer = TfidfVectorizer(stop_words='english')
        vectors = vectorizer.fit_transform([job_desc_clean, resume_clean])

        score = cosine_similarity(vectors[0], vectors[1])[0][0] * 100

        res_keywords = get_keywords(resume_clean)

        # -------------------------------
        # 🎯 SKILL MATCH BOOST
        # -------------------------------
        skill_match = len([
            skill for skill in important_skills
            if skill in resume_clean and skill in job_desc_clean
        ])

        score += skill_match * 5   # 🔥 boost weight

        if score > 100:
            score = 100

        # -------------------------------
        # STRENGTHS & GAPS
        # -------------------------------
        strengths = [
            skill for skill in important_skills
            if skill in resume_clean and skill in job_desc_clean
        ][:5]

        gaps = [
            skill for skill in important_skills
            if skill not in resume_clean and skill in job_desc_clean
        ][:5]

        # -------------------------------
        # RECOMMENDATION
        # -------------------------------
        if score > 70:
            recommendation = "Strong Fit"
        elif score > 50:
            recommendation = "Moderate Fit"
        else:
            recommendation = "Not Fit"

        results.append({
            "name": f"Candidate {i+1}",
            "score": round(score, 2),
            "strengths": strengths,
            "gaps": gaps,
            "recommendation": recommendation
        })

    # -------------------------------
    # RANKING
    # -------------------------------
    results = sorted(results, key=lambda x: x['score'], reverse=True)

    return results