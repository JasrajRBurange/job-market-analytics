from collections import Counter

from backend.database import SessionLocal
from backend.models import JobPosting, SkillDemand

db = SessionLocal()

# Count skills
counter = Counter()

jobs = db.query(JobPosting).all()

for job in jobs:
    if job.extracted_skills:
        counter.update(job.extracted_skills)

# Clear old data
db.query(SkillDemand).delete()

# Insert new aggregated data
for skill, count in counter.items():
    db.add(
        SkillDemand(
            skill_name=skill,
            count=count
        )
    )

db.commit()

print("Skill Demand Updated!")