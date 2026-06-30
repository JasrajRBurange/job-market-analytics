from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from backend.database import get_db
from backend.models import JobPosting, SkillDemand, CompanyMetrics, IngestLog
from backend.schemas import (
    JobPostingCreate, JobPostingResponse, JobPostingUpdate,
    SkillDemandResponse, CompanyMetricsResponse, 
    IngestLogResponse, DashboardMetricsResponse
)
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["jobs"])

# ============= Job Postings =============

@router.get("/jobs", response_model=List[JobPostingResponse])
def get_jobs(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    company: Optional[str] = None,
    location: Optional[str] = None,
    min_salary: Optional[float] = None,
    max_salary: Optional[float] = None,
    skill: Optional[str] = None,
    is_valid: Optional[bool] = True
):
    """
    Get paginated job postings with filters
    
    Query Parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Number of records to return (default: 20, max: 100)
    - company: Filter by company name
    - location: Filter by location
    - min_salary: Filter by minimum salary
    - max_salary: Filter by maximum salary
    - skill: Filter by extracted skill
    - is_valid: Filter by validation status (default: True)
    """
    query = db.query(JobPosting)
    
    if is_valid is not None:
        query = query.filter(JobPosting.is_valid == is_valid)
    if company:
        query = query.filter(JobPosting.company.ilike(f"%{company}%"))
    if location:
        query = query.filter(JobPosting.location.ilike(f"%{location}%"))
    if min_salary:
        query = query.filter(JobPosting.salary_min >= min_salary)
    if max_salary:
        query = query.filter(JobPosting.salary_max <= max_salary)
    if skill:
        query = query.filter(JobPosting.extracted_skills.contains([skill]))
    
    jobs = query.order_by(desc(JobPosting.fetched_date)).offset(skip).limit(limit).all()
    return jobs

@router.get("/jobs/{job_id}", response_model=JobPostingResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get a specific job posting by ID"""
    job = db.query(JobPosting).filter(JobPosting.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.post("/jobs", response_model=JobPostingResponse, status_code=201)
def create_job(job: JobPostingCreate, db: Session = Depends(get_db)):
    """Create a new job posting"""
    # Check if job already exists
    existing = db.query(JobPosting).filter(JobPosting.job_id == job.job_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Job ID already exists")
    
    db_job = JobPosting(**job.dict())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

@router.put("/jobs/{job_id}", response_model=JobPostingResponse)
def update_job(job_id: int, job_update: JobPostingUpdate, db: Session = Depends(get_db)):
    """Update a job posting"""
    db_job = db.query(JobPosting).filter(JobPosting.id == job_id).first()
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    update_data = job_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_job, field, value)
    
    db.commit()
    db.refresh(db_job)
    return db_job

@router.delete("/jobs/{job_id}", status_code=204)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a job posting"""
    db_job = db.query(JobPosting).filter(JobPosting.id == job_id).first()
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    db.delete(db_job)
    db.commit()
    return None

# ============= Analytics =============

@router.get("/analytics/skills", response_model=List[SkillDemandResponse])
def get_top_skills(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100)
):
    """Get top in-demand skills"""
    skills = db.query(SkillDemand).order_by(desc(SkillDemand.count)).limit(limit).all()
    return skills

@router.get("/analytics/companies", response_model=List[CompanyMetricsResponse])
def get_top_companies(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100)
):
    """Get top hiring companies"""
    companies = db.query(CompanyMetrics).order_by(
        desc(CompanyMetrics.total_postings)
    ).limit(limit).all()
    return companies

@router.get("/analytics/salary-by-skill")
def get_salary_by_skill(db: Session = Depends(get_db)):
    """Get salary statistics by skill"""
    results = db.query(
        SkillDemand.skill_name,
        SkillDemand.avg_salary,
        SkillDemand.median_salary,
        SkillDemand.count
    ).order_by(desc(SkillDemand.avg_salary)).limit(20).all()
    
    return [
        {
            "skill": r[0],
            "avg_salary": r[1],
            "median_salary": r[2],
            "job_count": r[3]
        }
        for r in results
    ]

@router.get("/analytics/salary-by-location")
def get_salary_by_location(db: Session = Depends(get_db)):
    """Get salary statistics by location"""
    results = db.query(
        JobPosting.location,
        func.avg(JobPosting.salary_min).label("avg_min_salary"),
        func.avg(JobPosting.salary_max).label("avg_max_salary"),
        func.count(JobPosting.id).label("count")
    ).filter(
        JobPosting.is_valid == True,
        JobPosting.salary_min.isnot(None)
    ).group_by(JobPosting.location).order_by(desc("count")).all()
    
    return [
        {
            "location": r[0],
            "avg_min_salary": round(r[1], 2) if r[1] else None,
            "avg_max_salary": round(r[2], 2) if r[2] else None,
            "job_count": r[3]
        }
        for r in results
    ]

@router.get("/analytics/jobs-by-location")
def get_jobs_by_location(db: Session = Depends(get_db)):
    """Get job count by location"""
    results = db.query(
        JobPosting.location,
        func.count(JobPosting.id).label("count")
    ).filter(JobPosting.is_valid == True).group_by(
        JobPosting.location
    ).order_by(desc("count")).all()
    
    return [{"location": r[0], "count": r[1]} for r in results]

@router.get("/analytics/trending-skills")
def get_trending_skills(db: Session = Depends(get_db)):
    """Get trending skills"""
    skills = db.query(SkillDemand).filter(
        SkillDemand.trending == True
    ).order_by(desc(SkillDemand.count)).limit(10).all()
    
    return [{"skill": s.skill_name, "count": s.count} for s in skills]

@router.get("/analytics/dashboard", response_model=DashboardMetricsResponse)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    """Get overall dashboard metrics"""
    total_jobs = db.query(func.count(JobPosting.id)).filter(
        JobPosting.is_valid == True
    ).scalar() or 0
    
    total_companies = db.query(func.count(func.distinct(JobPosting.company))).filter(
        JobPosting.is_valid == True
    ).scalar() or 0
    
    total_skills = db.query(func.count(SkillDemand.id)).scalar() or 0
    
    avg_salary = db.query(func.avg(JobPosting.salary_max)).filter(
        JobPosting.is_valid == True,
        JobPosting.salary_max.isnot(None)
    ).scalar()
    
    top_skills = db.query(
        SkillDemand.skill_name,
        SkillDemand.count
    ).order_by(desc(SkillDemand.count)).limit(10).all()
    
    top_companies = db.query(
        CompanyMetrics.company_name,
        CompanyMetrics.total_postings
    ).order_by(desc(CompanyMetrics.total_postings)).limit(10).all()
    
    salary_by_exp = db.query(
        JobPosting.seniority_level,
        func.avg(JobPosting.salary_max).label("avg_salary")
    ).filter(
        JobPosting.is_valid == True,
        JobPosting.salary_max.isnot(None)
    ).group_by(JobPosting.seniority_level).all()
    
    salary_by_loc = db.query(
        JobPosting.location,
        func.avg(JobPosting.salary_max).label("avg_salary")
    ).filter(
        JobPosting.is_valid == True,
        JobPosting.salary_max.isnot(None)
    ).group_by(JobPosting.location).all()
    
    jobs_by_loc = db.query(
        JobPosting.location,
        func.count(JobPosting.id).label("count")
    ).filter(JobPosting.is_valid == True).group_by(JobPosting.location).all()
    
    trending_skills = db.query(SkillDemand.skill_name).filter(
        SkillDemand.trending == True
    ).order_by(desc(SkillDemand.count)).limit(5).all()
    
    return {
        "total_jobs": total_jobs,
        "total_companies": total_companies,
        "total_skills": total_skills,
        "avg_salary": round(avg_salary, 2) if avg_salary else None,
        "top_skills": top_skills,
        "top_companies": top_companies,
        "salary_by_experience": dict(salary_by_exp),
        "salary_by_location": dict(salary_by_loc),
        "jobs_by_location": dict(jobs_by_loc),
        "trending_skills": [s[0] for s in trending_skills]
    }

# ============= Ingest Logs =============

@router.get("/ingest-logs", response_model=List[IngestLogResponse])
def get_ingest_logs(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    """Get ingest operation logs"""
    logs = db.query(IngestLog).order_by(
        desc(IngestLog.created_date)
    ).offset(skip).limit(limit).all()
    return logs

@router.get("/ingest-logs/latest", response_model=IngestLogResponse)
def get_latest_ingest_log(db: Session = Depends(get_db)):
    """Get the latest ingest log"""
    log = db.query(IngestLog).order_by(desc(IngestLog.created_date)).first()
    if not log:
        raise HTTPException(status_code=404, detail="No ingest logs found")
    return log

# ============= Health Check =============

@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Job Market Analytics API"}
