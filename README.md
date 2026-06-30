# 📊 Job Market Analytics Platform

An end-to-end Job Market Analytics Platform built using **FastAPI, PostgreSQL, Pandas ETL, and Power BI**. The application imports job posting data, performs analytics on skills, companies, salaries, and locations, exposes REST APIs, and visualizes insights through an interactive Power BI dashboard.

---

## 🚀 Live Demo

### 🌐 Live API
https://job-market-analytics-inql.onrender.com

### 📖 Swagger Documentation
https://job-market-analytics-inql.onrender.com/docs

### 💻 GitHub Repository
https://github.com/JasrajRBurange/job-market-analytics

---

## 📷 Dashboard


![Dashboard](assets/dashboard.png)
```

---

## ✨ Features

- REST APIs built with FastAPI
- PostgreSQL database
- ETL pipeline for importing job postings
- Skill extraction from job descriptions
- Company hiring analytics
- Salary analytics
- Location analytics
- Power BI interactive dashboard
- Swagger API documentation
- Deployed on Render

---

## 🛠 Tech Stack

### Backend
- FastAPI
- SQLAlchemy
- Pydantic

### Database
- PostgreSQL

### ETL
- Pandas

### Visualization
- Power BI

### Deployment
- Render

### Version Control
- Git & GitHub

---

## 🏗 System Architecture

```
LinkedIn Jobs Dataset
          │
          ▼
     ETL Pipeline
          │
          ▼
     PostgreSQL
          │
          ▼
     FastAPI APIs
          │
          ▼
 Power BI Dashboard
```

---

## 📂 Project Structure

```
job-market-analytics/
│
├── assets/
│   └── dashboard.png
│
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── routes.py
│   ├── schemas.py
│   └── config.py
│
├── etl/
│   ├── ingestion.py
│   └── validation.py
│
├── scripts/
│   ├── import_csv.py
│   ├── update_skill_demand.py
│   └── update_company_metrics.py
│
├── docs/
│
├── requirements.txt
├── README.md
├── ingest_jobs.py
└── .gitignore
```

---

## 📡 API Endpoints

### Jobs

- GET `/api/v1/jobs`
- POST `/api/v1/jobs`
- PUT `/api/v1/jobs/{id}`
- DELETE `/api/v1/jobs/{id}`

### Analytics

- GET `/api/v1/analytics/skills`
- GET `/api/v1/analytics/companies`
- GET `/api/v1/analytics/salary-by-location`
- GET `/api/v1/analytics/salary-by-skill`
- GET `/api/v1/analytics/dashboard`

---

## ⚙ Installation

### Clone Repository

```bash
git clone https://github.com/JasrajRBurange/job-market-analytics.git
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment

Create a `.env` file.

```env
DATABASE_URL=your_database_url
```

### Run FastAPI

```bash
uvicorn backend.main:app --reload
```

Swagger:

```
http://127.0.0.1:8000/docs
```

---

## 📈 Power BI Dashboard

The dashboard provides:

- Total Jobs
- Total Companies
- Average Salary
- Top Skills
- Top Hiring Companies
- Job Type Distribution
- Jobs by Location
- Interactive Filters

---

## 🚀 Future Improvements

- JWT Authentication
- Live Job API Integration
- Scheduled ETL using APScheduler
- Docker Deployment
- Cloud Storage
- Machine Learning based Salary Prediction

---

## 👨‍💻 Author

**Jasraj Rahul Burange**
RAIT,
Computer Engineering Student

Navi Mumbai, India

GitHub:
https://github.com/JasrajRBurange


