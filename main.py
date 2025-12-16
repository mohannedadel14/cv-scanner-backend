from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import spacy
import json

app = FastAPI()

# Allow your Namecheap site to talk to this server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace '*' with your website URL
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the NLP Model (English)
nlp = spacy.load("en_core_web_sm")

# A database of skills (You can expand this list massively)
SKILLS_DB = [
    "python", "java", "c++", "sql", "javascript", "react", "html", "css",
    "project management", "leadership", "communication", "sales", "marketing",
    "excel", "data analysis", "machine learning", "tensorflow", "design", "agile"
]

@app.get("/")
def home():
    return {"status": "AI Model is Running"}

@app.post("/scan")
async def scan_resume(text: str = Form(...)):
    # 1. Run the NLP Model
    doc = nlp(text.lower())
    
    # 2. Extract Skills (Token Matching)
    found_skills = []
    # Lemmatization allows capturing "managed" as "manage"
    tokens = [token.lemma_ for token in doc]
    
    for skill in SKILLS_DB:
        if skill in tokens or skill in text.lower():
            if skill not in found_skills:
                found_skills.append(skill)
                
    # 3. Calculate Score
    # Simple logic: 10 skills = 100%
    score = min(100, len(found_skills) * 10)
    
    # 4. Determine Missing
    # Suggest 3 skills from the DB that they DON'T have
    missing_suggestions = [s for s in SKILLS_DB if s not in found_skills][:3]

    return {
        "score": score,
        "found_skills": found_skills,
        "missing": missing_suggestions,
        "summary": f"Detected {len(found_skills)} professional skills."
    }