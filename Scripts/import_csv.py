import pandas as pd
from datetime import datetime

from backend.database import SessionLocal
from backend.models import JobPosting

TECH_SKILLS = [
    "Python", "Java", "C++", "C#", "JavaScript",
    "TypeScript", "SQL", "PostgreSQL", "MySQL",
    "MongoDB", "React", "Angular", "Vue",
    "Node.js", "Express", "FastAPI", "Django",
    "Flask", "Spring", "Docker", "Kubernetes",
    "AWS", "Azure", "GCP", "Git", "Linux",
    "HTML", "CSS", "Machine Learning",
    "TensorFlow", "PyTorch", "Pandas", "NumPy"
]

df = pd.read_csv("data/postings.csv", nrows=1000)

db = SessionLocal()

for _, row in df.iterrows():

    existing = db.query(JobPosting).filter(
        JobPosting.job_id == str(row["job_id"])
    ).first()

    if existing:
        continue

    description = ""
    if pd.notna(row["description"]):
        description = str(row["description"]).lower()

    skills = []

    for skill in TECH_SKILLS:
        if skill.lower() in description:
            skills.append(skill)

    job = JobPosting(
        job_id=str(row["job_id"]),
        title=str(row["title"]),
        company = (
        str(row["company_name"])
        if pd.notna(row["company_name"])
        else "Unknown Company"
        ),
        location=str(row["location"]),

        salary_min=row["min_salary"] if pd.notna(row["min_salary"]) else None,
        salary_max=row["max_salary"] if pd.notna(row["max_salary"]) else None,

        salary_currency=row["currency"] if pd.notna(row["currency"]) else "USD",

        job_description=str(row["description"]) if pd.notna(row["description"]) else "",

        extracted_skills=skills,

        job_type=str(row["formatted_work_type"]) if pd.notna(row["formatted_work_type"]) else None,

        seniority_level=str(row["formatted_experience_level"]) if pd.notna(row["formatted_experience_level"]) else None,

        company_size=None,
        industry=None,

        job_url=str(row["job_posting_url"]) if pd.notna(row["job_posting_url"]) else None,

        company_url=None,

        posted_date=datetime.utcnow(),

        is_valid=True
    )

    db.add(job)

db.commit()
print("Imported Successfully!")