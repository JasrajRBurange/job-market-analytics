import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application configuration settings"""
    
    # Database
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/job_market_db"
    )
    
    # API Settings
    API_TITLE = "Job Market Analytics API"
    API_VERSION = "1.0.0"
    API_DESCRIPTION = "End-to-end data pipeline for job market analysis"
    
    # Job Data Source
    RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")
    RAPIDAPI_HOST = "linkedin-job-scraper.p.rapidapi.com"
    
    # Scheduler
    JOBS_FETCH_INTERVAL_HOURS = int(os.getenv("JOBS_FETCH_INTERVAL_HOURS", "24"))
    
    # Validation
    MIN_SALARY = 0
    MAX_SALARY = 10000000
    VALID_LOCATIONS = ["IN", "US", "UK", "CA", "AU", "DE", "SG", "HK"]
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

settings = Settings()
