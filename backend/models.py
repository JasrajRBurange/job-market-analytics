from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ARRAY, Index
from sqlalchemy.dialects.postgresql import JSON
from backend.database import Base

class JobPosting(Base):
    """Job posting data model"""
    __tablename__ = "job_postings"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), unique=True, index=True, nullable=False)
    title = Column(String(255), index=True, nullable=False)
    company = Column(String(255), index=True, nullable=False)
    location = Column(String(100), index=True, nullable=False)
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_currency = Column(String(10), default="INR")
    job_description = Column(Text, nullable=True)
    
    # Extracted skills from description (array of strings)
    extracted_skills = Column(ARRAY(String), nullable=True, default=[])
    
    # Job metadata
    job_type = Column(String(50), nullable=True)  # Full-time, Contract, etc.
    seniority_level = Column(String(50), nullable=True)  # Fresher, Mid, Senior
    company_size = Column(String(50), nullable=True)  # Startup, SMB, Enterprise
    industry = Column(String(100), nullable=True)
    
    # URLs
    job_url = Column(String(500), nullable=True)
    company_url = Column(String(500), nullable=True)
    
    # Timestamps
    posted_date = Column(DateTime, nullable=True)
    fetched_date = Column(DateTime, default=datetime.utcnow, index=True)
    updated_date = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Quality flags
    is_valid = Column(Boolean, default=True, index=True)
    validation_errors = Column(ARRAY(String), nullable=True, default=[])
    
    __table_args__ = (
        Index('idx_company_location', 'company', 'location'),
        Index('idx_posted_date', 'posted_date'),
    )

class ValidationLog(Base):
    """Data quality validation logs"""
    __tablename__ = "validation_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(255), index=True)
    validation_type = Column(String(100))  # duplicate, schema, outlier, etc.
    passed = Column(Boolean)
    error_message = Column(Text, nullable=True)
    raw_data = Column(JSON, nullable=True)
    created_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_created_date', 'created_date'),
    )

class SkillDemand(Base):
    """Aggregated skill demand metrics"""
    __tablename__ = "skill_demand"
    
    id = Column(Integer, primary_key=True, index=True)
    skill_name = Column(String(100), unique=True, index=True, nullable=False)
    count = Column(Integer, default=0)
    avg_salary = Column(Float, nullable=True)
    median_salary = Column(Float, nullable=True)
    locations = Column(ARRAY(String), default=[])
    trending = Column(Boolean, default=False)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class CompanyMetrics(Base):
    """Company hiring metrics"""
    __tablename__ = "company_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), unique=True, index=True, nullable=False)
    total_postings = Column(Integer, default=0)
    avg_salary = Column(Float, nullable=True)
    median_salary = Column(Float, nullable=True)
    top_skills = Column(ARRAY(String), default=[])
    locations = Column(ARRAY(String), default=[])
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class IngestLog(Base):
    """Ingestion process logs"""
    __tablename__ = "ingest_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    ingest_type = Column(String(50))  # manual, scheduled, etc.
    status = Column(String(50))  # success, failed, partial
    records_fetched = Column(Integer, default=0)
    records_valid = Column(Integer, default=0)
    records_skipped = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    execution_time_seconds = Column(Float, nullable=True)
    created_date = Column(DateTime, default=datetime.utcnow, index=True)
