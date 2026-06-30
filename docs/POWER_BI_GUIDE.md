# Power BI Integration Guide

This guide walks through connecting Power BI to the Job Market Analytics PostgreSQL database and building dashboards.

## 📋 Prerequisites

- Power BI Desktop (latest version)
- PostgreSQL database running (local or remote)
- PostgreSQL ODBC driver installed
- API running and data ingested

## 🔌 Connection Setup

### Step 1: Install PostgreSQL ODBC Driver

#### Windows
1. Download: https://www.postgresql.org/ftp/odbc/versions/
2. Run installer, follow prompts
3. Restart Power BI Desktop

#### Mac
```bash
brew install psqlodbc
```

#### Linux
```bash
sudo apt-get install odbc-postgresql
```

### Step 2: Connect to Database

1. Open **Power BI Desktop**
2. Click **Get Data** → **PostgreSQL database**
3. Enter connection details:
   - **Server**: `localhost` (or your server IP)
   - **Database**: `job_market_db`
   - Click **OK**
4. When prompted, enter credentials:
   - **Username**: `postgres`
   - **Password**: (your password)
5. Click **Connect**

### Step 3: Select Tables

1. Check these tables:
   - ☑️ `job_postings`
   - ☑️ `skill_demand`
   - ☑️ `company_metrics`
   - ☑️ `ingest_logs`

2. Click **Load** or **Transform Data** (for editing)

## 📊 Dashboard Visualizations

### 1. Top In-Demand Skills

**Chart Type**: Horizontal Bar Chart

**Fields**:
- Axis: `skill_demand.skill_name`
- Value: `skill_demand.count`
- Sort: Count (descending)
- Limit: Top 20

**Formatting**:
- Title: "Top 20 In-Demand Skills"
- Data labels: On
- Color: Blue

### 2. Salary by Skill

**Chart Type**: Scatter Plot

**Fields**:
- X-Axis: `skill_demand.count`
- Y-Axis: `skill_demand.avg_salary`
- Legend: `skill_demand.skill_name`

**Formatting**:
- Title: "Salary vs Demand"
- Trendline: On
- Bubble size: Medium

### 3. Salary Distribution by Location

**Chart Type**: Box Chart (if available) or Clustered Bar

**Fields**:
- Axis: `job_postings.location`
- Value: `job_postings.salary_max`
- Aggregate: Average

**Formatting**:
- Title: "Average Salary by Location"
- Sort: Salary (descending)

### 4. Jobs by Experience Level

**Chart Type**: Pie Chart

**Fields**:
- Legend: `job_postings.seniority_level`
- Value: Count of `job_postings.id`

**Formatting**:
- Title: "Job Distribution by Experience Level"
- Data labels: Percentage
- Colors: Gradient

### 5. Top Hiring Companies

**Chart Type**: Horizontal Bar Chart

**Fields**:
- Axis: `company_metrics.company_name`
- Value: `company_metrics.total_postings`
- Sort: Descending
- Limit: Top 15

**Formatting**:
- Title: "Top 15 Hiring Companies"
- Data labels: On
- Color: Green

### 6. Jobs by Location (Map)

**Chart Type**: Map/Filled Map

**Fields**:
- Location: `job_postings.location`
- Value: Count of `job_postings.id`

**Formatting**:
- Title: "Job Postings Distribution"
- Color saturation: By count

### 7. Ingest Process Health

**Chart Type**: Table

**Fields**:
- `ingest_logs.created_date`
- `ingest_logs.status`
- `ingest_logs.records_valid`
- `ingest_logs.records_fetched`
- `ingest_logs.execution_time_seconds`

**Formatting**:
- Title: "Recent Data Ingestion Logs"
- Conditional formatting: Status (Green=success, Red=failed)

### 8. KPI Cards

Create 4 Card visuals:

**Card 1 - Total Jobs**
- Value: Count of `job_postings.id`
- Callout value: 2,456

**Card 2 - Average Salary**
- Value: Average of `job_postings.salary_max`
- Format: Currency (INR)
- Callout value: ₹13.5L

**Card 3 - Total Companies**
- Value: Distinct count of `job_postings.company`
- Callout value: 847

**Card 4 - Top Skill**
- Value: Max of `skill_demand.skill_name`
- Callout value: Python

## 🎨 Dashboard Layout

Suggested page layout (4 sections):

```
┌─────────────────────────────────────────────────────────┐
│  [KPI Cards]                                            │
│  Total Jobs | Avg Salary | Companies | Top Skill       │
├─────────────────────────────────────────────────────────┤
│  [Top Skills]          │  [Salary by Skill]            │
│  (20 items)            │  (Scatter plot)               │
├─────────────────────────────────────────────────────────┤
│  [Top Companies]       │  [Jobs by Location]           │
│  (15 items)            │  (Map)                        │
├─────────────────────────────────────────────────────────┤
│  [Salary by Location]  │  [Experience Level]           │
│  (Bar chart)           │  (Pie chart)                  │
├─────────────────────────────────────────────────────────┤
│  [Ingest Logs]                                          │
│  (Table - recent ingestion health)                      │
└─────────────────────────────────────────────────────────┘
```

## 🔄 Setting Up Auto-Refresh

1. Click **File** → **Options and settings** → **Options**
2. Go to **Current file** → **Data load**
3. Set **Automatic page refresh**: Every 1 hour
4. Click **OK**

## 📤 Publishing to Power BI Service

1. Click **Publish** (top right)
2. Select workspace
3. Wait for upload to complete
4. Open in Power BI Service (powerbi.com)

## 🎯 Key Metrics to Monitor

- **Total Jobs Trend**: Should increase daily
- **Skill Demand**: Python, SQL, AWS trending?
- **Salary Movements**: Are top skills getting higher pay?
- **Company Activity**: Are same companies hiring repeatedly?
- **Ingestion Health**: Are ETL jobs running successfully?

## 🔧 Troubleshooting

### Connection Error: "Authentication Failed"

**Solution**: Check credentials in Power BI
```bash
# Test connection from command line
psql -h localhost -U postgres -d job_market_db
```

### Data Not Updating

**Solution**: Refresh data manually
1. Click **Refresh** in Power BI Desktop
2. Or set automatic refresh schedule in Power BI Service

### Slow Dashboard Performance

**Solution**: 
- Limit table rows (use filters)
- Remove unnecessary columns
- Use DirectQuery for large tables
- Create aggregated views in PostgreSQL

## 📋 SQL Views for Power BI (Optional)

Create these views in PostgreSQL for optimized querying:

```sql
-- Skills Trend
CREATE VIEW skills_monthly_trend AS
SELECT 
    DATE_TRUNC('month', fetched_date) as month,
    skill,
    COUNT(*) as count
FROM job_postings, unnest(extracted_skills) as skill
GROUP BY DATE_TRUNC('month', fetched_date), skill
ORDER BY month DESC, count DESC;

-- Salary Percentiles
CREATE VIEW salary_percentiles AS
SELECT 
    seniority_level,
    location,
    PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY salary_max) as p25,
    PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY salary_max) as p50,
    PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY salary_max) as p75
FROM job_postings
WHERE is_valid = true AND salary_max IS NOT NULL
GROUP BY seniority_level, location;

-- Company Hiring Velocity
CREATE VIEW company_hiring_velocity AS
SELECT 
    company,
    DATE_TRUNC('week', fetched_date) as week,
    COUNT(*) as weekly_postings
FROM job_postings
WHERE is_valid = true
GROUP BY company, DATE_TRUNC('week', fetched_date)
ORDER BY company, week DESC;
```

Then reference these in Power BI for better performance.

## 🚀 Advanced Features

### Drillthrough Pages

1. Right-click a visual element
2. Enable **Drillthrough**
3. Add detail page for deeper analysis
4. Filter by selected dimension

### R/Python Scripts

If you want to add ML predictions:
1. Click **Transform data** → **New source** → **R script**
2. Add prediction code
3. Load results into Power BI

### Bookmarks for Filtering

1. Make a filter selection
2. Click **Bookmarks** → **Add**
3. Name it (e.g., "Top 100 Companies")
4. Use bookmark buttons for quick filtering

---

## 📊 Expected Dashboard Output

Once set up, your dashboard should show:
- ✓ Comprehensive job market overview
- ✓ Trending skills with salary insights
- ✓ Geographic distribution of jobs
- ✓ Company hiring patterns
- ✓ Data quality metrics

Perfect for:
- ✓ Impressing interviewers with data visualization skills
- ✓ Understanding job market trends
- ✓ Making informed career decisions
- ✓ Demonstrating analytics proficiency

---

**Last Updated**: June 2026
