from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, validator

class JobPostingCreate(BaseModel):
    """Schema for creating a job posting"""
    job_id: str
    title: str
    company: str
    location: str
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: str = "INR"
    job_description: Optional[str] = None
    extracted_skills: Optional[List[str]] = []
    job_type: Optional[str] = None
    seniority_level: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    job_url: Optional[str] = None
    company_url: Optional[str] = None
    posted_date: Optional[datetime] = None
    
    @validator('salary_min', 'salary_max')
    def validate_salary(cls, v):
        if v is not None and v < 0:
            raise ValueError('Salary cannot be negative')
        return v

class JobPostingUpdate(BaseModel):
    """Schema for updating a job posting"""
    title: Optional[str] = None
    location: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    extracted_skills: Optional[List[str]] = None
    is_valid: Optional[bool] = None
    validation_errors: Optional[List[str]] = None

class JobPostingResponse(BaseModel):
    """Response schema for job posting"""
    id: int
    job_id: str
    title: str
    company: str
    location: str
    salary_min: Optional[float]
    salary_max: Optional[float]
    salary_currency: str
    extracted_skills: List[str]
    job_type: Optional[str]
    seniority_level: Optional[str]
    company_size: Optional[str]
    industry: Optional[str]
    job_url: Optional[str]
    is_valid: bool
    posted_date: Optional[datetime]
    fetched_date: datetime
    updated_date: datetime
    
    class Config:
        from_attributes = True

class SkillDemandResponse(BaseModel):
    """Response schema for skill demand"""
    skill_name: str
    count: int
    avg_salary: Optional[float]
    median_salary: Optional[float]
    locations: List[str]
    trending: bool
    
    class Config:
        from_attributes = True

class CompanyMetricsResponse(BaseModel):
    """Response schema for company metrics"""
    company_name: str
    total_postings: int
    avg_salary: Optional[float]
    median_salary: Optional[float]
    top_skills: List[str]
    locations: List[str]
    
    class Config:
        from_attributes = True

class IngestLogResponse(BaseModel):
    """Response schema for ingest logs"""
    id: int
    ingest_type: str
    status: str
    records_fetched: int
    records_valid: int
    records_skipped: int
    error_message: Optional[str]
    execution_time_seconds: Optional[float]
    created_date: datetime
    
    class Config:
        from_attributes = True

class DashboardMetricsResponse(BaseModel):
    """Dashboard summary metrics"""
    total_jobs: int
    total_companies: int
    total_skills: int
    avg_salary: Optional[float]
    top_skills: List[tuple]  # (skill_name, count)
    top_companies: List[tuple]  # (company_name, count)
    salary_by_experience: dict
    salary_by_location: dict
    jobs_by_location: dict
    trending_skills: List[str]
