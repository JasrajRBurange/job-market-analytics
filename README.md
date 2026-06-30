# Job Market Analytics API

A comprehensive end-to-end data pipeline for analyzing job market trends, salary distributions, and in-demand skills.

## 📋 Overview

Job Market Analytics Platform is a data analytics application that collects, processes, and analyzes job posting data.
The application imports job postings from a large dataset, stores them in PostgreSQL, exposes analytics through FastAPI REST APIs, and visualizes insights using Power BI dashboards.

## Features

- FastAPI REST APIs
- PostgreSQL Database
- ETL Pipeline
- Skill Extraction
- Company Analytics
- Salary Analytics
- Job Location Analytics
- Power BI Dashboard

## 🛠️ Tech Stack

Backend:
- FastAPI
- SQLAlchemy

Database:
- PostgreSQL

ETL:
- Pandas

Visualization:
- Power BI

Language:
- Python

## 📊 Project Architecture

```
CSV Dataset
      │
      ▼
 ETL Pipeline
      │
      ▼
 PostgreSQL
      │
      ▼
 FastAPI REST API
      │
      ▼
 Power BI Dashboard

```

## Project Structure

backend/
etl/
scripts/
docs/
requirements.txt
README.md

## API Endpoints

GET /api/v1/jobs
GET /api/v1/analytics/skills
GET /api/v1/analytics/companies
GET /api/v1/analytics/dashboard
GET /api/v1/analytics/salary-by-location

## Dashboard

![Dashboard](assets/dashboard.png)

## Future Improvement

- Authentication
- Live Job API Integration
- Scheduled ETL
- Docker Deployment
- Cloud Hosting

## 🚀 Quick Start

### Option 2: Local Setup

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Setup PostgreSQL**
```bash
# Create database
createdb job_market_db

# Update .env with your database URL
```

3. **Run application**
```bash
cd backend
python main.py
# API will run on http://localhost:8000
```


## 👨‍💻 Author

Jasraj Burange | RAIT, Navi Mumbai | Backend Developer | Data Science Major

---
**For detailed API documentation**, visit the Swagger UI at `http://localhost:8000/docs` after starting the application.
