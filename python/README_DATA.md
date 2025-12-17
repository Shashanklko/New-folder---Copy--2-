# 📊 COVID-19 Data Integration Guide

## Overview

The ML system now uses **real COVID-19 data** from the `disease.sh` API instead of synthetic data. This provides accurate, up-to-date information for outbreak detection and reporting.

## 🔄 Data Flow

```
COVID-19 API (disease.sh)
    ↓
covid_data_fetcher.py (Transforms & Imports)
    ↓
MySQL Database (hospital_record, pharma_sale, social_post)
    ↓
ml_service.py (ML Predictions)
    ↓
aggregated_summary table
    ↓
Frontend Dashboard (Real-time Display)
```

## 🚀 Quick Start

### Step 1: Fetch COVID-19 Data

**Option A: Using Python Script**
```bash
cd python
venv\Scripts\activate
python covid_data_fetcher.py 30  # Fetch last 30 days
```

**Option B: Using API Endpoint**
```bash
# Via Spring Boot backend
curl -X POST "http://localhost:3000/api/data/fetch-covid?days=30" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Option C: Using ML Service Directly**
```bash
curl -X POST "http://localhost:5000/fetch-covid-data" \
  -H "Content-Type: application/json" \
  -d '{"days": 30}'
```

### Step 2: Train ML Model (if needed)

```bash
cd python
venv\Scripts\activate
python train.py
```

### Step 3: Run Predictions

The ML service automatically runs predictions every 5 minutes, or trigger manually:

```bash
curl -X POST "http://localhost:3000/api/ml/predict"
```

### Step 4: Generate Report

```bash
curl -X GET "http://localhost:5000/generate-report"
```

Or via Spring Boot:
```bash
curl -X GET "http://localhost:3000/api/data/report" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📋 API Endpoints

### ML Service (Python Flask)

- `POST /fetch-covid-data` - Fetch and import COVID-19 data
  ```json
  {"days": 30}
  ```

- `GET /generate-report` - Generate comprehensive report
  - Returns JSON with risk analysis, district insights, and recommendations

- `POST /predict-and-save` - Run ML predictions (uses data from MySQL)

### Spring Boot Backend

- `POST /api/data/fetch-covid?days=30` - Fetch COVID data (requires auth)
- `GET /api/data/report` - Generate report (requires auth)

## 📊 Data Transformation

The COVID-19 API data is transformed to match our schema:

### Hospital Records
- **Cases** → Distributed across districts
- **Daily new cases** → Individual patient records
- **Severity** → Based on case trends and district hotspots

### Pharma Sales
- **Estimated** based on case numbers (2-3x cases)
- **Distributed** across districts proportionally
- **Hotspot districts** get more sales

### Social Posts
- **Generated** based on case activity
- **Sentiment** → More negative with higher cases
- **Content** → COVID-19 related messages

## 🎯 Report Structure

The generated report includes:

1. **Data Summary**
   - Total records in each table
   - Districts monitored

2. **Risk Analysis**
   - High/Medium/Low risk district counts
   - Average and highest risk scores

3. **District Insights**
   - Latest risk score per district
   - Case counts, sales, social activity
   - Primary diagnosis

4. **Recommendations**
   - Priority actions for high-risk districts
   - Monitoring suggestions for medium-risk
   - Preventive measures

## 🔄 Automated Updates

The system can be set up to:
- Fetch new data daily (cron job or scheduled task)
- Run predictions automatically (every 5 minutes)
- Generate reports on demand

## 📝 Example Usage

```python
# Fetch 30 days of COVID data
python covid_data_fetcher.py 30

# Generate report
python generate_report.py

# The report will be saved to reports/ directory
```

## ⚠️ Important Notes

1. **Database Connection**: Ensure MySQL is running and credentials are correct in `.env`
2. **API Rate Limits**: The disease.sh API is free but has rate limits
3. **Data Freshness**: Fetch new data regularly for accurate predictions
4. **Model Training**: Retrain model after significant data updates

## 🐛 Troubleshooting

**No data in database?**
- Run `python covid_data_fetcher.py`
- Check database connection in `.env`
- Verify API is accessible

**ML predictions failing?**
- Ensure data exists in database
- Check model file exists (`outbreak_model.joblib`)
- Verify all required columns are present

**Report generation fails?**
- Ensure aggregated_summary table has data
- Run predictions first: `POST /api/ml/predict`

---

**The system now uses real COVID-19 data for accurate outbreak detection!** 🎯

