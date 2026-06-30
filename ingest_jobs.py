#!/usr/bin/env python3
"""
Job data ingestion script

Usage:
    python ingest_jobs.py --source mock
    python ingest_jobs.py --source api
"""

import sys
import logging
from datetime import datetime
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent / "backend"))
sys.path.insert(0, str(Path(__file__).parent / "etl"))

from config import settings
from database import SessionLocal, create_all_tables
from ingestion import JobDataFetcher, DataIngestionService

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main ingestion function"""
    
    logger.info("=" * 60)
    logger.info("Job Market Analytics - Data Ingestion")
    logger.info("=" * 60)
    
    # Setup database
    logger.info("Setting up database...")
    try:
        create_all_tables()
        logger.info("✓ Database tables ready")
    except Exception as e:
        logger.error(f"✗ Database setup failed: {e}")
        return False
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Fetch job data
        logger.info("Fetching job data...")
        jobs = JobDataFetcher.fetch_from_rapidapi()
        logger.info(f"✓ Fetched {len(jobs)} jobs")
        
        if not jobs:
            logger.warning("No jobs fetched. Exiting.")
            return False
        
        # Ingest jobs
        logger.info("Starting data ingestion...")
        ingestion_service = DataIngestionService(db)
        ingest_log = ingestion_service.ingest_jobs(jobs, ingest_type="manual")
        
        # Print summary
        logger.info("=" * 60)
        logger.info("INGESTION SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total fetched:   {ingest_log.records_fetched}")
        logger.info(f"Valid records:   {ingest_log.records_valid}")
        logger.info(f"Skipped:         {ingest_log.records_skipped}")
        logger.info(f"Status:          {ingest_log.status.upper()}")
        logger.info(f"Execution time:  {ingest_log.execution_time_seconds:.2f} seconds")
        if ingest_log.error_message:
            logger.warning(f"Errors:          {ingest_log.error_message}")
        logger.info("=" * 60)
        
        return ingest_log.status == "success"
    
    except Exception as e:
        logger.error(f"Ingestion failed: {e}", exc_info=True)
        return False
    
    finally:
        db.close()
        logger.info("Database connection closed")

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
