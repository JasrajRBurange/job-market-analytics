from collections import defaultdict
from statistics import median

from backend.database import SessionLocal
from backend.models import JobPosting, CompanyMetrics

db = SessionLocal()

companies = defaultdict(lambda: {
    "count": 0,
    "salaries": [],
    "skills": set(),
    "locations": set()
})

jobs = db.query(JobPosting).all()

for job in jobs:

    company = companies[job.company]

    company["count"] += 1

    if job.salary_min:
        company["salaries"].append(job.salary_min)

    if job.salary_max:
        company["salaries"].append(job.salary_max)

    if job.extracted_skills:
        company["skills"].update(job.extracted_skills)

    company["locations"].add(job.location)

# Clear old data
db.query(CompanyMetrics).delete()

for company_name, data in companies.items():

    salaries = data["salaries"]

    avg_salary = sum(salaries) / len(salaries) if salaries else None
    median_salary = median(salaries) if salaries else None

    db.add(
        CompanyMetrics(
            company_name=company_name,
            total_postings=data["count"],
            avg_salary=avg_salary,
            median_salary=median_salary,
            top_skills=list(data["skills"]),
            locations=list(data["locations"])
        )
    )

db.commit()

print("Company Metrics Updated!")