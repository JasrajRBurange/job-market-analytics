import re
import logging
from typing import List, Tuple, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from models import ValidationLog, JobPosting
from config import settings

logger = logging.getLogger(__name__)

class DataValidator:
    """Validates job data for quality and integrity"""
    
    @staticmethod
    def validate_salary(min_sal: float, max_sal: float) -> Tuple[bool, str]:
        """Validate salary range"""
        if min_sal is None and max_sal is None:
            return True, ""
        
        if min_sal is not None and (min_sal < settings.MIN_SALARY or min_sal > settings.MAX_SALARY):
            return False, f"Salary min {min_sal} out of valid range"
        
        if max_sal is not None and (max_sal < settings.MIN_SALARY or max_sal > settings.MAX_SALARY):
            return False, f"Salary max {max_sal} out of valid range"
        
        if min_sal and max_sal and min_sal > max_sal:
            return False, "Salary min is greater than max"
        
        # Warn if salary seems too low or too high
        if max_sal and max_sal < 100000:
            logger.warning(f"Suspiciously low salary: {max_sal}")
        
        return True, ""
    
    @staticmethod
    def validate_location(location: str) -> Tuple[bool, str]:
        """Validate job location"""
        if not location or len(location.strip()) == 0:
            return False, "Location is empty"
        
        if len(location) > 100:
            return False, "Location name too long"
        
        return True, ""
    
    @staticmethod
    def validate_title(title: str) -> Tuple[bool, str]:
        """Validate job title"""
        if not title or len(title.strip()) == 0:
            return False, "Job title is empty"
        
        if len(title) > 255:
            return False, "Job title too long"
        
        return True, ""
    
    @staticmethod
    def validate_company(company: str) -> Tuple[bool, str]:
        """Validate company name"""
        if not company or len(company.strip()) == 0:
            return False, "Company name is empty"
        
        if len(company) > 255:
            return False, "Company name too long"
        
        return True, ""
    
    @staticmethod
    def validate_url(url: str) -> Tuple[bool, str]:
        """Validate URL format"""
        if url is None:
            return True, ""
        
        url_pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        if not re.match(url_pattern, url):
            return False, f"Invalid URL format: {url}"
        
        return True, ""
    
    @staticmethod
    def validate_job_posting(job_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate entire job posting
        
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Required fields
        title_valid, title_err = DataValidator.validate_title(job_data.get("title", ""))
        if not title_valid:
            errors.append(title_err)
        
        company_valid, company_err = DataValidator.validate_company(job_data.get("company", ""))
        if not company_valid:
            errors.append(company_err)
        
        location_valid, location_err = DataValidator.validate_location(job_data.get("location", ""))
        if not location_valid:
            errors.append(location_err)
        
        # Optional but validated fields
        salary_valid, salary_err = DataValidator.validate_salary(
            job_data.get("salary_min"),
            job_data.get("salary_max")
        )
        if not salary_valid:
            errors.append(salary_err)
        
        if job_data.get("job_url"):
            url_valid, url_err = DataValidator.validate_url(job_data.get("job_url"))
            if not url_valid:
                errors.append(url_err)
        
        if job_data.get("company_url"):
            url_valid, url_err = DataValidator.validate_url(job_data.get("company_url"))
            if not url_valid:
                errors.append(url_err)
        
        return len(errors) == 0, errors
    
    @staticmethod
    def detect_duplicates(job_id: str, db: Session) -> bool:
        """Check if job already exists"""
        existing = db.query(JobPosting).filter(JobPosting.job_id == job_id).first()
        return existing is not None
    
    @staticmethod
    def log_validation(
        db: Session,
        job_id: str,
        validation_type: str,
        passed: bool,
        error_message: str = None,
        raw_data: Dict = None
    ):
        """Log validation result to database"""
        log = ValidationLog(
            job_id=job_id,
            validation_type=validation_type,
            passed=passed,
            error_message=error_message,
            raw_data=raw_data
        )
        db.add(log)
        db.commit()

class DataCleaner:
    """Data cleaning utilities"""
    
    @staticmethod
    def clean_salary(salary: float) -> float:
        """Round salary to nearest 1000"""
        if salary is None:
            return None
        return round(salary, -3)
    
    @staticmethod
    def clean_location(location: str) -> str:
        """Normalize location string"""
        if location is None:
            return None
        return location.strip().upper()
    
    @staticmethod
    def clean_title(title: str) -> str:
        """Normalize job title"""
        if title is None:
            return None
        return title.strip()
    
    @staticmethod
    def extract_skills_keywords(description: str) -> List[str]:
        """
        Extract likely skill keywords from job description
        This is a simple implementation; use NLP for production
        """
        if not description:
            return []
        
        common_skills = [
            "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust",
            "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Elasticsearch",
            "FastAPI", "Django", "Flask", "Spring", "Node.js", "React", "Vue", "Angular",
            "Docker", "Kubernetes", "AWS", "GCP", "Azure", "CI/CD", "Git", "Linux",
            "REST API", "GraphQL", "Microservices", "Machine Learning", "Deep Learning",
            "TensorFlow", "PyTorch", "Pandas", "NumPy", "Scikit-learn", "Spark",
            "Data Science", "Analytics", "Tableau", "Power BI", "Excel",
            "Agile", "Scrum", "Jira", "Salesforce", "SAP", "OracleDB"
        ]
        
        description_lower = description.lower()
        extracted = []
        
        for skill in common_skills:
            if skill.lower() in description_lower:
                extracted.append(skill)
        
        return list(set(extracted))  # Remove duplicates
