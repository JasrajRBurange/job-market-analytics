import logging
from typing import List, Dict, Any
from datetime import datetime
import requests
import json
from config import settings
from sqlalchemy.orm import Session
from models import IngestLog

logger = logging.getLogger(__name__)

class JobDataFetcher:
    """Fetches job data from various sources"""
    
    @staticmethod
    def fetch_from_rapidapi() -> List[Dict[str, Any]]:
        """
        Fetch jobs from LinkedIn Job Scraper API (RapidAPI)
        
        Note: This requires RAPIDAPI_KEY environment variable
        Returns mock data if API key not configured
        """
        if not settings.RAPIDAPI_KEY:
            logger.warning("RAPIDAPI_KEY not configured. Using mock data.")
            return JobDataFetcher.get_mock_data()
        
        headers = {
            'x-rapidapi-key': settings.RAPIDAPI_KEY,
            'x-rapidapi-host': settings.RAPIDAPI_HOST
        }
        
        # Example: Fetch Python jobs in India
        params = {
            'keywords': 'Python Developer',
            'location': 'India',
            'limit': 100
        }
        
        try:
            url = "https://linkedin-job-scraper.p.rapidapi.com/search-jobs"
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            
            jobs = response.json()
            logger.info(f"Fetched {len(jobs)} jobs from RapidAPI")
            return jobs
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching from RapidAPI: {e}")
            return []
    
    @staticmethod
    def get_mock_data() -> List[Dict[str, Any]]:
        """
        Return mock job data for development/testing
        """
        mock_jobs = [
            {
                "job_id": "mock_1",
                "title": "Senior Python Developer",
                "company": "TechCorp India",
                "location": "Bangalore, IN",
                "salary_min": 1200000,
                "salary_max": 1800000,
                "salary_currency": "INR",
                "job_description": "Looking for experienced Python developers with FastAPI, Django, PostgreSQL, Docker, Kubernetes, AWS experience",
                "job_type": "Full-time",
                "seniority_level": "Senior",
                "company_size": "Enterprise",
                "industry": "IT/Software",
                "job_url": "https://example.com/jobs/1",
                "company_url": "https://techcorp.example.com",
                "posted_date": datetime.utcnow()
            },
            {
                "job_id": "mock_2",
                "title": "Backend Engineer",
                "company": "StartupXYZ",
                "location": "Mumbai, IN",
                "salary_min": 800000,
                "salary_max": 1200000,
                "salary_currency": "INR",
                "job_description": "Seeking backend engineers proficient in Node.js, Express, PostgreSQL, Redis, Docker, AWS, REST API design, Microservices",
                "job_type": "Full-time",
                "seniority_level": "Mid",
                "company_size": "Startup",
                "industry": "IT/Software",
                "job_url": "https://example.com/jobs/2",
                "company_url": "https://startupxyz.example.com",
                "posted_date": datetime.utcnow()
            },
            {
                "job_id": "mock_3",
                "title": "Data Engineer",
                "company": "DataSystems Ltd",
                "location": "Pune, IN",
                "salary_min": 1000000,
                "salary_max": 1500000,
                "salary_currency": "INR",
                "job_description": "Data Engineer needed with Python, Spark, SQL, PostgreSQL, Kafka, Docker, AWS, ETL, data pipelines, pandas, NumPy",
                "job_type": "Full-time",
                "seniority_level": "Mid",
                "company_size": "SMB",
                "industry": "IT/Software",
                "job_url": "https://example.com/jobs/3",
                "company_url": "https://datasystems.example.com",
                "posted_date": datetime.utcnow()
            },
            {
                "job_id": "mock_4",
                "title": "Frontend Developer",
                "company": "WebSolutions Inc",
                "location": "Hyderabad, IN",
                "salary_min": 700000,
                "salary_max": 1100000,
                "salary_currency": "INR",
                "job_description": "React expert needed with JavaScript, TypeScript, Node.js, REST API, HTML5, CSS3, Webpack, Git, Jest",
                "job_type": "Full-time",
                "seniority_level": "Mid",
                "company_size": "SMB",
                "industry": "IT/Software",
                "job_url": "https://example.com/jobs/4",
                "company_url": "https://websolutions.example.com",
                "posted_date": datetime.utcnow()
            },
            {
                "job_id": "mock_5",
                "title": "ML Engineer",
                "company": "AI Innovations",
                "location": "Bangalore, IN",
                "salary_min": 1400000,
                "salary_max": 2000000,
                "salary_currency": "INR",
                "job_description": "Machine Learning Engineer with Python, TensorFlow, PyTorch, Scikit-learn, Pandas, NumPy, AWS, Docker, Git, Linux",
                "job_type": "Full-time",
                "seniority_level": "Senior",
                "company_size": "Enterprise",
                "industry": "IT/Software",
                "job_url": "https://example.com/jobs/5",
                "company_url": "https://aiinnovations.example.com",
                "posted_date": datetime.utcnow()
            }
        ]
        
        return mock_jobs

class DataIngestionService:
    """Service for ingesting and processing job data"""
    
    def __init__(self, db: Session):
        self.db = db
        self.validation_errors = []
        self.duplicate_count = 0
        self.valid_count = 0
    
    def ingest_jobs(self, jobs: List[Dict[str, Any]], ingest_type: str = "manual") -> IngestLog:
        """
        Ingest and validate job data
        
        Returns IngestLog with statistics
        """
        from validation import DataValidator, DataCleaner
        from models import JobPosting, ValidationLog, CompanyMetrics, SkillDemand
        
        start_time = datetime.utcnow()
        total_fetched = len(jobs)
        records_skipped = 0
        
        logger.info(f"Starting ingestion of {total_fetched} jobs")
        
        for job in jobs:
            try:
                # Check for duplicates
                if DataValidator.detect_duplicates(job.get("job_id"), self.db):
                    self.duplicate_count += 1
                    records_skipped += 1
                    logger.debug(f"Duplicate job found: {job.get('job_id')}")
                    continue
                
                # Validate job data
                is_valid, errors = DataValidator.validate_job_posting(job)
                
                # Clean data
                job["title"] = DataCleaner.clean_title(job.get("title"))
                job["location"] = DataCleaner.clean_location(job.get("location"))
                job["salary_min"] = DataCleaner.clean_salary(job.get("salary_min"))
                job["salary_max"] = DataCleaner.clean_salary(job.get("salary_max"))
                
                # Extract skills from description
                skills = DataCleaner.extract_skills_keywords(job.get("job_description", ""))
                job["extracted_skills"] = skills
                
                # Create job posting
                db_job = JobPosting(
                    job_id=job.get("job_id"),
                    title=job.get("title"),
                    company=job.get("company"),
                    location=job.get("location"),
                    salary_min=job.get("salary_min"),
                    salary_max=job.get("salary_max"),
                    salary_currency=job.get("salary_currency", "INR"),
                    job_description=job.get("job_description"),
                    extracted_skills=skills,
                    job_type=job.get("job_type"),
                    seniority_level=job.get("seniority_level"),
                    company_size=job.get("company_size"),
                    industry=job.get("industry"),
                    job_url=job.get("job_url"),
                    company_url=job.get("company_url"),
                    posted_date=job.get("posted_date", datetime.utcnow()),
                    is_valid=is_valid,
                    validation_errors=errors if errors else None
                )
                
                self.db.add(db_job)
                
                # Log validation
                if not is_valid:
                    for error in errors:
                        DataValidator.log_validation(
                            self.db, job.get("job_id"), "schema_validation", False, error
                        )
                
                self.valid_count += 1
                
            except Exception as e:
                logger.error(f"Error processing job {job.get('job_id')}: {e}")
                records_skipped += 1
                self.validation_errors.append(str(e))
        
        # Commit all inserts
        try:
            self.db.commit()
            logger.info(f"Successfully committed {self.valid_count} valid jobs")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error committing jobs: {e}")
            raise
        
        # Create ingest log
        end_time = datetime.utcnow()
        execution_time = (end_time - start_time).total_seconds()
        
        ingest_log = IngestLog(
            ingest_type=ingest_type,
            status="success" if records_skipped == 0 else "partial",
            records_fetched=total_fetched,
            records_valid=self.valid_count,
            records_skipped=records_skipped,
            error_message=None if not self.validation_errors else "; ".join(self.validation_errors[:5]),
            execution_time_seconds=execution_time
        )
        
        self.db.add(ingest_log)
        self.db.commit()
        
        logger.info(f"Ingestion completed. Valid: {self.valid_count}, Skipped: {records_skipped}, Time: {execution_time:.2f}s")
        
        return ingest_log
