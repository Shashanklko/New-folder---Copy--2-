#!/usr/bin/env python3
"""
ML Service REST API for Spring Boot Integration
Provides REST endpoints for ML predictions
"""

import os
import sys
import pandas as pd
import pymysql
from flask import Flask, jsonify, request
from flask_cors import CORS
from dateutil import parser as dtparser
from sklearn.ensemble import IsolationForest
from prophet import Prophet
import joblib
import numpy as np
from datetime import datetime

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

app = Flask(__name__)
CORS(app)

# Database configuration from environment or defaults
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'avoidesse'),
    'charset': 'utf8mb4'
}

MODEL_FILE = os.path.join(os.path.dirname(__file__), "outbreak_model.joblib")

def get_db_conn():
    """Get MySQL database connection"""
    return pymysql.connect(**DB_CONFIG)

def fetch_table(conn, table):
    """Fetch data from MySQL table"""
    query = f'SELECT * FROM {table}'
    return pd.read_sql(query, conn)

def parse_datetime_safe(v):
    """Safely parse datetime values"""
    if pd.isna(v):
        return None
    if isinstance(v, pd.Timestamp):
        return v
    try:
        return dtparser.parse(str(v))
    except Exception:
        return None

def aggregate_data(h_df, p_df, s_df):
    """Aggregate data by district and date"""
    # MySQL uses snake_case column names (Hibernate converts camelCase to snake_case)
    # Handle both naming conventions for flexibility
    visit_date_col = "visit_date" if "visit_date" in h_df.columns else ("visitDate" if "visitDate" in h_df.columns else None)
    sale_date_col = "sale_date" if "sale_date" in p_df.columns else ("saleDate" if "saleDate" in p_df.columns else None)
    timestamp_col = "time_stamp" if "time_stamp" in s_df.columns else ("timeStamp" if "timeStamp" in s_df.columns else None)
    patient_id_col = "patient_id" if "patient_id" in h_df.columns else ("patientId" if "patientId" in h_df.columns else "id")
    qty_sold_col = "qty_sold" if "qty_sold" in p_df.columns else ("qtySold" if "qtySold" in p_df.columns else None)
    post_id_col = "post_id" if "post_id" in s_df.columns else ("postId" if "postId" in s_df.columns else "id")
    
    if not visit_date_col or not sale_date_col or not timestamp_col:
        raise ValueError("Required date columns not found in dataframes")
    
    h_df["date"] = pd.to_datetime(h_df[visit_date_col]).dt.date
    p_df["date"] = pd.to_datetime(p_df[sale_date_col]).dt.date
    s_df["date"] = pd.to_datetime(s_df[timestamp_col]).dt.date

    hosp_agg = h_df.groupby(["district", "date"]).agg(
        hospitalCaseCount=(patient_id_col, "count"),
        severeCaseCount=("severity", lambda s: (s == "High").sum()),
        diagnosis=("diagnosis", lambda s: s.mode()[0] if not s.mode().empty else "")
    ).reset_index()

    pharma_agg = p_df.groupby(["district", "date"]).agg(
        pharmaSalesCount=(qty_sold_col, "sum")
    ).reset_index()

    social_agg = s_df.groupby(["district", "date"]).agg(
        socialPostsCount=(post_id_col, "count"),
        negativePostsCount=("sentiment", lambda s: (s == "Negative").sum())
    ).reset_index()

    agg = hosp_agg.merge(pharma_agg, how="outer", on=["district", "date"]) \
                  .merge(social_agg, how="outer", on=["district", "date"]).fillna(0)

    for col in ["hospitalCaseCount", "severeCaseCount", "pharmaSalesCount", "socialPostsCount", "negativePostsCount"]:
        agg[col] = agg[col].astype(int)

    return agg

def predict_outbreak_risk(agg_df):
    """Predict outbreak risk using ML models"""
    if not os.path.exists(MODEL_FILE):
        print(f"⚠️ Model file not found: {MODEL_FILE}. Creating default model...")
        # Create a default model on the fly
        from sklearn.ensemble import IsolationForest
        import pandas as pd
        
        # Create sample training data
        sample_data = pd.DataFrame({
            'hospitalCaseCount': [10, 20, 15, 30, 25, 50, 40, 35],
            'severeCaseCount': [1, 2, 1, 3, 2, 5, 4, 3],
            'pharmaSalesCount': [50, 100, 75, 150, 125, 200, 175, 150],
            'socialPostsCount': [5, 10, 7, 15, 12, 20, 18, 15],
            'negativePostsCount': [1, 2, 1, 3, 2, 5, 4, 3]
        })
        
        iso_forest = IsolationForest(contamination=0.1, random_state=42)
        iso_forest.fit(sample_data)
        joblib.dump(iso_forest, MODEL_FILE)
        print(f"✅ Default model created at {MODEL_FILE}")
    
    if not os.path.exists(MODEL_FILE):
        raise FileNotFoundError(f"Failed to create model file: {MODEL_FILE}")

    iso_forest = joblib.load(MODEL_FILE)
    results = []

    for district in agg_df["district"].unique():
        df = agg_df[agg_df["district"] == district].sort_values("date").reset_index(drop=True)
        
        if len(df) == 0:
            continue
            
        features = ["hospitalCaseCount", "severeCaseCount", "pharmaSalesCount", "socialPostsCount", "negativePostsCount"]
        
        # Ensure all features exist
        for f in features:
            if f not in df.columns:
                df[f] = 0

        X = df[features].values
        
        # Handle case where all values are zero
        if X.sum() == 0:
            latest = df.iloc[-1] if len(df) > 0 else None
            if latest is not None:
                results.append({
                    "district": str(latest["district"]),
                    "date": latest["date"].isoformat() if hasattr(latest["date"], "isoformat") else str(latest["date"]),
                    "hospitalCaseCount": 0,
                    "severeCaseCount": 0,
                    "pharmaSalesCount": 0,
                    "socialPostsCount": 0,
                    "negativePostsCount": 0,
                    "outbreakRiskScore": 0.0,
                    "alertLevel": "Low",
                    "diagnosis": str(latest.get("diagnosis", "")),
                    "explanation": "No data available"
                })
            continue
        
        df["is_anomaly"] = iso_forest.predict(X)
        df["is_anomaly"] = df["is_anomaly"].apply(lambda x: 1 if x == -1 else 0)

        # Forecast hospital cases with Prophet (need at least 2 data points)
        future_cases = df["hospitalCaseCount"].iloc[-1] if len(df) > 0 else 0
        if len(df) >= 2:
            try:
                forecast_df = df[["date", "hospitalCaseCount"]].rename(columns={"date": "ds", "hospitalCaseCount": "y"})
                forecast_df["ds"] = pd.to_datetime(forecast_df["ds"])
                
                # Ensure y values are positive
                forecast_df["y"] = forecast_df["y"].clip(lower=0.1)
                
                m = Prophet(daily_seasonality=True)
                m.fit(forecast_df)
                future = m.make_future_dataframe(periods=2)
                forecast = m.predict(future)
                future_cases = max(0, forecast["yhat"].iloc[-1])
            except Exception as e:
                print(f"Warning: Prophet forecast failed for {district}: {e}")
                future_cases = df["hospitalCaseCount"].iloc[-1] if len(df) > 0 else 0

        latest = df.iloc[-1]
        recent_avg = df["hospitalCaseCount"].tail(7).mean() or 1
        recent_social_avg = df["negativePostsCount"].tail(7).mean() or 1

        # Dynamic scoring
        outbreak_score = 0.0
        explanation = "Normal trends detected."

        # Anomaly spike
        if latest["is_anomaly"] == 1:
            anomaly_factor = latest["hospitalCaseCount"] / recent_avg
            outbreak_score += 0.5 * min(1.0, anomaly_factor)
            explanation = "Anomalous spike detected."

        # Social spike
        social_factor = latest["negativePostsCount"] / recent_social_avg
        if social_factor > 1.5:
            outbreak_score += 0.2 * min(1.0, social_factor)
            explanation += " and negative social posts spike."

        # Forecast spike
        forecast_factor = future_cases / max(latest["hospitalCaseCount"], 1)
        if forecast_factor > 1.2:
            outbreak_score += 0.1 * min(1.0, forecast_factor - 1)
            explanation += f" Forecast predicts rise to {future_cases:.0f} cases."

        outbreak_score = min(1.0, outbreak_score)

        # Alert level
        if outbreak_score > 0.7:
            risk_label = "High"
        elif outbreak_score > 0.4:
            risk_label = "Medium"
        else:
            risk_label = "Low"

        results.append({
            "district": str(latest["district"]),
            "date": latest["date"].isoformat() if hasattr(latest["date"], "isoformat") else str(latest["date"]),
            "hospitalCaseCount": int(latest["hospitalCaseCount"]),
            "severeCaseCount": int(latest["severeCaseCount"]),
            "pharmaSalesCount": int(latest["pharmaSalesCount"]),
            "socialPostsCount": int(latest["socialPostsCount"]),
            "negativePostsCount": int(latest["negativePostsCount"]),
            "outbreakRiskScore": float(round(outbreak_score, 2)),
            "alertLevel": str(risk_label),
            "diagnosis": str(latest.get("diagnosis", "")),
            "explanation": str(explanation)
        })

    return results

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "model_exists": os.path.exists(MODEL_FILE)})

@app.route('/fetch-covid-data', methods=['POST'])
def fetch_and_import_covid_data():
    """Fetch COVID-19 data from API and import to database"""
    try:
        days = request.json.get('days', 30) if request.json else 30
        
        # Import the fetcher module
        from covid_data_fetcher import main as fetch_main
        fetch_main(days=days)
        
        return jsonify({
            "success": True,
            "message": f"COVID-19 data fetched and imported successfully (last {days} days)"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/predict', methods=['POST'])
def predict():
    """Run ML prediction and return results"""
    try:
        conn = get_db_conn()
        h_df = fetch_table(conn, "hospital_record")
        p_df = fetch_table(conn, "pharma_sale")
        s_df = fetch_table(conn, "social_post")

        agg_df = aggregate_data(h_df, p_df, s_df)
        results = predict_outbreak_risk(agg_df)

        conn.close()
        return jsonify({"success": True, "data": results, "count": len(results)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/predict-and-save', methods=['POST'])
def predict_and_save():
    """Run prediction and save to database"""
    try:
        conn = get_db_conn()
        h_df = fetch_table(conn, "hospital_record")
        p_df = fetch_table(conn, "pharma_sale")
        s_df = fetch_table(conn, "social_post")

        if h_df.empty or p_df.empty or s_df.empty:
            return jsonify({
                "success": False,
                "error": "No data found in database. Please fetch COVID-19 data first using /fetch-covid-data"
            }), 400

        agg_df = aggregate_data(h_df, p_df, s_df)
        results = predict_outbreak_risk(agg_df)

        # Save to database
        cursor = conn.cursor()
        cursor.execute('DELETE FROM aggregated_summary')
        
        insert_query = """
            INSERT INTO aggregated_summary 
            (district, date, hospital_case_count, severe_case_count, pharma_sales_count,
             social_posts_count, negative_posts_count, outbreak_risk_score, diagnosis, alert_level, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        now = datetime.now()
        for r in results:
            cursor.execute(insert_query, (
                r["district"], r["date"], r["hospitalCaseCount"], r["severeCaseCount"],
                r["pharmaSalesCount"], r["socialPostsCount"], r["negativePostsCount"],
                r["outbreakRiskScore"], r["diagnosis"], r["alertLevel"], now
            ))
        
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"success": True, "data": results, "count": len(results), "saved": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/generate-report', methods=['GET'])
def generate_report():
    """Generate comprehensive report based on ML predictions"""
    try:
        from generate_report import generate_summary_report
        report = generate_summary_report()
        
        if "error" in report:
            return jsonify({"success": False, "error": report["error"]}), 500
        
        return jsonify({"success": True, "report": report})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv('ML_SERVICE_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)

