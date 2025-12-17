#!/usr/bin/env python3
"""
Train ML model from MySQL database data
This replaces the old train.py which required CSV files
"""

import pandas as pd
import pymysql
import joblib
import os
from sklearn.ensemble import IsolationForest
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'avoidesse'),
    'charset': 'utf8mb4'
}

MODEL_FILE = "outbreak_model.joblib"

def get_db_conn():
    return pymysql.connect(**DB_CONFIG)

def load_and_aggregate_data():
    """Load data from MySQL and aggregate"""
    print("Loading data from MySQL database...")
    
    conn = get_db_conn()
    
    try:
        # Fetch data from tables
        h_df = pd.read_sql("SELECT * FROM hospital_record", conn)
        p_df = pd.read_sql("SELECT * FROM pharma_sale", conn)
        s_df = pd.read_sql("SELECT * FROM social_post", conn)
        
        if h_df.empty or p_df.empty or s_df.empty:
            print("⚠️ Warning: One or more tables are empty. Using default model.")
            return None
        
        # Handle column name variations (snake_case vs camelCase)
        visit_date_col = "visit_date" if "visit_date" in h_df.columns else "visitDate"
        sale_date_col = "sale_date" if "sale_date" in p_df.columns else "saleDate"
        timestamp_col = "time_stamp" if "time_stamp" in s_df.columns else "timeStamp"
        patient_id_col = "patient_id" if "patient_id" in h_df.columns else "patientId"
        qty_sold_col = "qty_sold" if "qty_sold" in p_df.columns else "qtySold"
        post_id_col = "post_id" if "post_id" in s_df.columns else "postId"
        
        # Convert dates
        h_df['date'] = pd.to_datetime(h_df[visit_date_col]).dt.date
        p_df['date'] = pd.to_datetime(p_df[sale_date_col]).dt.date
        s_df['date'] = pd.to_datetime(s_df[timestamp_col]).dt.date
        
        # Aggregate by district and date
        hospital_agg = h_df.groupby(['date', 'district']).agg(
            hospitalCaseCount=(patient_id_col, 'count'),
            severeCaseCount=('severity', lambda x: (x == 'High').sum())
        ).reset_index()
        
        pharma_agg = p_df.groupby(['date', 'district']).agg(
            pharmaSalesCount=(qty_sold_col, 'sum')
        ).reset_index()
        
        social_agg = s_df.groupby(['date', 'district']).agg(
            socialPostsCount=(post_id_col, 'count'),
            negativePostsCount=('sentiment', lambda x: (x == 'Negative').sum())
        ).reset_index()
        
        # Merge all data
        merged_df = hospital_agg.merge(pharma_agg, on=['date', 'district'], how='outer').fillna(0)
        merged_df = merged_df.merge(social_agg, on=['date', 'district'], how='outer').fillna(0)
        
        # Ensure all required columns exist
        for col in ['hospitalCaseCount', 'severeCaseCount', 'pharmaSalesCount', 'socialPostsCount', 'negativePostsCount']:
            if col not in merged_df.columns:
                merged_df[col] = 0
        
        # Convert to integers
        for col in ['hospitalCaseCount', 'severeCaseCount', 'pharmaSalesCount', 'socialPostsCount', 'negativePostsCount']:
            merged_df[col] = merged_df[col].astype(int)
        
        print(f"✅ Aggregated {len(merged_df)} records from database")
        return merged_df
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return None
    finally:
        conn.close()

def train_and_save_model(df):
    """Train Isolation Forest model and save"""
    print("Training Isolation Forest model...")
    
    features = ['hospitalCaseCount', 'severeCaseCount', 'pharmaSalesCount', 'socialPostsCount', 'negativePostsCount']
    
    # Ensure all features exist
    missing_features = [f for f in features if f not in df.columns]
    if missing_features:
        print(f"⚠️ Missing features: {missing_features}. Adding with default values.")
        for f in missing_features:
            df[f] = 0
    
    X = df[features]
    
    # Train model with contamination rate based on data
    contamination = min(0.1, max(0.05, len(df[df['hospitalCaseCount'] > df['hospitalCaseCount'].quantile(0.9)]) / len(df)))
    
    iso_forest = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=100
    )
    
    iso_forest.fit(X)
    
    joblib.dump(iso_forest, MODEL_FILE)
    print(f"✅ Model trained and saved to {MODEL_FILE}")
    print(f"   - Features: {features}")
    print(f"   - Training samples: {len(X)}")
    print(f"   - Contamination rate: {contamination:.2%}")

def main():
    print("=" * 60)
    print("ML Model Training from MySQL Database")
    print("=" * 60)
    
    aggregated_data = load_and_aggregate_data()
    
    if aggregated_data is not None and len(aggregated_data) > 0:
        train_and_save_model(aggregated_data)
        print("\n✅ Model is ready for predictions!")
    else:
        print("\n⚠️ No data found in database.")
        print("   Please fetch COVID-19 data first:")
        print("   python covid_data_fetcher.py 30")
        print("\n   Or create a default model with minimal data...")
        
        # Create a default model with sample data
        print("\n   Creating default model...")
        sample_data = pd.DataFrame({
            'hospitalCaseCount': [10, 20, 15, 30, 25],
            'severeCaseCount': [1, 2, 1, 3, 2],
            'pharmaSalesCount': [50, 100, 75, 150, 125],
            'socialPostsCount': [5, 10, 7, 15, 12],
            'negativePostsCount': [1, 2, 1, 3, 2]
        })
        train_and_save_model(sample_data)
        print("   ✅ Default model created. Retrain with real data when available.")

if __name__ == "__main__":
    main()

