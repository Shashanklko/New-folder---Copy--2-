#!/usr/bin/env python3
"""
COVID-19 Data Fetcher and Transformer
Fetches real COVID-19 data from disease.sh API and transforms it to match our database schema
"""

import requests
import pandas as pd
import pymysql
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import random

load_dotenv()

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'avoidesse'),
    'charset': 'utf8mb4'
}

# Districts in North-Eastern India
DISTRICTS = [
    "Kamrup", "Dibrugarh", "Jorhat", "Barpeta", "Cachar", "Sonitpur",
    "East Khasi Hills", "West Khasi Hills", "Ri-Bhoi", "Shillong",
    "Imphal East", "Imphal West", "Aizawl", "Kohima", "Mokokchung"
]

DISEASES = ["COVID-19", "Cholera", "Typhoid", "Hepatitis A", "Diarrhea", "Dysentery"]
MEDICINES = ["ORS", "Antibiotics", "Paracetamol", "Probiotics", "Electrolyte Powder", "Anti-diarrheal"]
PLATFORMS = ["Twitter", "Facebook", "News", "Whatsapp", "Forum"]
SENTIMENTS = ["Positive", "Neutral", "Negative"]

def fetch_covid_data(days=30):
    """Fetch COVID-19 historical data from disease.sh API"""
    try:
        url = f"https://disease.sh/v3/covid-19/historical/all?lastdays={days}"
        print(f"Fetching COVID-19 data from: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        print(f"✅ Successfully fetched COVID-19 data")
        return data
    except Exception as e:
        print(f"❌ Error fetching COVID-19 data: {e}")
        return None

def transform_to_hospital_records(covid_data):
    """Transform COVID-19 data to hospital_record format"""
    hospital_records = []
    
    if not covid_data or 'cases' not in covid_data:
        return hospital_records
    
    cases_data = covid_data.get('cases', {})
    deaths_data = covid_data.get('deaths', {})
    
    record_id = 1
    for date_str, total_cases in cases_data.items():
        try:
            date = datetime.strptime(date_str, '%m/%d/%y')
            
            # Calculate daily new cases (difference from previous day)
            prev_date = date - timedelta(days=1)
            prev_date_str = prev_date.strftime('%m/%d/%y')
            prev_cases = cases_data.get(prev_date_str, 0)
            daily_cases = total_cases - prev_cases if prev_cases > 0 else total_cases
            
            # Distribute cases across districts (weighted distribution)
            # Some districts get more cases (hotspots)
            hotspot_districts = ["Kamrup", "Dibrugarh", "Jorhat"]
            
            # Distribute daily cases across districts
            cases_per_district = max(1, daily_cases // len(DISTRICTS))
            remaining_cases = daily_cases % len(DISTRICTS)
            
            for district in DISTRICTS:
                # Hotspot districts get more cases
                multiplier = 1.5 if district in hotspot_districts else 1.0
                district_cases = int(cases_per_district * multiplier)
                
                if remaining_cases > 0:
                    district_cases += 1
                    remaining_cases -= 1
                
                # Create records for each case
                for i in range(min(district_cases, 50)):  # Limit per district per day
                    severity = random.choices(
                        ["Low", "Medium", "High"],
                        weights=[0.5, 0.3, 0.2] if district in hotspot_districts else [0.7, 0.2, 0.1]
                    )[0]
                    
                    hospital_records.append({
                        'patient_id': f"P{record_id:06d}",
                        'district': district,
                        'hospital_id': f"H{random.randint(100, 999)}",
                        'doctor_id': f"D{random.randint(1000, 9999)}",
                        'reported_by': random.choice(["ASHA Worker", "Clinic", "Hospital"]),
                        'age': random.randint(1, 90),
                        'gender': random.choice(["Male", "Female", "Other"]),
                        'symptoms': random.choice(["Fever", "Cough", "Difficulty breathing", "Fatigue"]),
                        'diagnosis': "COVID-19",
                        'severity': severity,
                        'outcome': random.choice(["Recovered", "Hospitalized", "Deceased"]),
                        'visit_date': date,
                        'created_at': datetime.now()
                    })
                    record_id += 1
                    
        except Exception as e:
            print(f"Error processing date {date_str}: {e}")
            continue
    
    return hospital_records

def transform_to_pharma_sales(covid_data):
    """Transform COVID-19 data to pharma_sale format"""
    pharma_sales = []
    
    if not covid_data or 'cases' not in covid_data:
        return pharma_sales
    
    cases_data = covid_data.get('cases', {})
    sale_id = 1
    
    for date_str, total_cases in cases_data.items():
        try:
            date = datetime.strptime(date_str, '%m/%d/%y')
            
            # More cases = more medicine sales
            # Estimate sales based on cases (roughly 2-3x cases)
            estimated_sales = int(total_cases * random.uniform(1.5, 3.0))
            sales_per_district = max(1, estimated_sales // len(DISTRICTS))
            
            for district in DISTRICTS:
                # Hotspot districts have more sales
                multiplier = 1.3 if district in ["Kamrup", "Dibrugarh"] else 1.0
                district_sales = int(sales_per_district * multiplier)
                
                for i in range(min(district_sales, 30)):  # Limit per district per day
                    medicine = random.choice(MEDICINES)
                    pharma_sales.append({
                        'pharmacy_id': f"PH{random.randint(100, 999)}",
                        'district': district,
                        'medicine': medicine,
                        'diagnosis': "COVID-19",
                        'qty_sold': random.randint(1, 50),
                        'price': round(random.uniform(10, 500), 2),
                        'pharmacy_type': random.choice(["Rural", "Urban", "Govt", "Private"]),
                        'sale_date': date,
                        'created_at': datetime.now()
                    })
                    sale_id += 1
                    
        except Exception as e:
            print(f"Error processing date {date_str}: {e}")
            continue
    
    return pharma_sales

def transform_to_social_posts(covid_data):
    """Transform COVID-19 data to social_post format"""
    social_posts = []
    
    if not covid_data or 'cases' not in covid_data:
        return social_posts
    
    cases_data = covid_data.get('cases', {})
    post_id = 1
    
    social_templates = [
        "COVID-19 cases rising in {district}. Stay safe!",
        "Hospitals in {district} seeing more patients with COVID symptoms.",
        "Is the situation under control in {district}? Cases increasing.",
        "Awareness about COVID-19 prevention needed in {district}.",
        "Shortage of {medicine} reported in {district} pharmacies.",
        "People in {district} worried about rising COVID cases."
    ]
    
    for date_str, total_cases in cases_data.items():
        try:
            date = datetime.strptime(date_str, '%m/%d/%y')
            
            # More cases = more social media activity
            posts_count = max(1, int(total_cases / 100))  # Roughly 1 post per 100 cases
            posts_per_district = max(1, posts_count // len(DISTRICTS))
            
            for district in DISTRICTS:
                # Hotspot districts have more negative posts
                multiplier = 1.5 if district in ["Kamrup", "Dibrugarh"] else 1.0
                district_posts = int(posts_per_district * multiplier)
                
                for i in range(min(district_posts, 20)):  # Limit per district per day
                    template = random.choice(social_templates)
                    medicine = random.choice(MEDICINES)
                    content = template.format(district=district, medicine=medicine)
                    
                    # More cases = more negative sentiment
                    sentiment_weights = [0.2, 0.3, 0.5] if total_cases > 1000 else [0.4, 0.4, 0.2]
                    sentiment = random.choices(SENTIMENTS, weights=sentiment_weights)[0]
                    
                    social_posts.append({
                        'post_id': f"S{post_id:06d}",
                        'district': district,
                        'platform': random.choice(PLATFORMS),
                        'content': content,
                        'sentiment': sentiment,
                        'reach': random.choice(["Low", "Medium", "High"]),
                        'time_stamp': date,
                        'created_at': datetime.now()
                    })
                    post_id += 1
                    
        except Exception as e:
            print(f"Error processing date {date_str}: {e}")
            continue
    
    return social_posts

def import_to_database(hospital_records, pharma_sales, social_posts):
    """Import transformed data to MySQL database"""
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    try:
        # Clear existing data (optional - comment out if you want to keep old data)
        print("Clearing existing data...")
        cursor.execute("DELETE FROM hospital_record")
        cursor.execute("DELETE FROM pharma_sale")
        cursor.execute("DELETE FROM social_post")
        
        # Insert Hospital Records
        print(f"Inserting {len(hospital_records)} hospital records...")
        hospital_query = """
            INSERT INTO hospital_record 
            (patient_id, district, hospital_id, doctor_id, reported_by, age, gender, 
             symptoms, diagnosis, severity, outcome, visit_date, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        for record in hospital_records:
            cursor.execute(hospital_query, (
                record['patient_id'], record['district'], record.get('hospital_id'),
                record.get('doctor_id'), record.get('reported_by'), record.get('age'),
                record.get('gender'), record.get('symptoms'), record.get('diagnosis'),
                record.get('severity'), record.get('outcome'), record['visit_date'],
                record['created_at']
            ))
        
        # Insert Pharma Sales
        print(f"Inserting {len(pharma_sales)} pharma sales...")
        pharma_query = """
            INSERT INTO pharma_sale 
            (pharmacy_id, district, medicine, diagnosis, qty_sold, price, 
             pharmacy_type, sale_date, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        for sale in pharma_sales:
            cursor.execute(pharma_query, (
                sale['pharmacy_id'], sale['district'], sale['medicine'],
                sale.get('diagnosis'), sale['qty_sold'], sale['price'],
                sale.get('pharmacy_type'), sale['sale_date'], sale['created_at']
            ))
        
        # Insert Social Posts
        print(f"Inserting {len(social_posts)} social posts...")
        social_query = """
            INSERT INTO social_post 
            (post_id, district, platform, content, sentiment, reach, 
             time_stamp, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        for post in social_posts:
            cursor.execute(social_query, (
                post['post_id'], post['district'], post['platform'],
                post['content'], post.get('sentiment'), post.get('reach'),
                post['time_stamp'], post['created_at']
            ))
        
        conn.commit()
        print(f"✅ Successfully imported data to MySQL:")
        print(f"   - {len(hospital_records)} hospital records")
        print(f"   - {len(pharma_sales)} pharma sales")
        print(f"   - {len(social_posts)} social posts")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error importing data: {e}")
        raise
    finally:
        cursor.close()
        conn.close()

def main(days=30, clear_existing=True):
    """Main function to fetch and import COVID-19 data"""
    print("=" * 60)
    print("COVID-19 Data Fetcher and Importer")
    print("=" * 60)
    
    # Fetch COVID-19 data
    covid_data = fetch_covid_data(days)
    if not covid_data:
        print("❌ Failed to fetch COVID-19 data. Exiting.")
        return
    
    # Transform data
    print("\nTransforming data to match database schema...")
    hospital_records = transform_to_hospital_records(covid_data)
    pharma_sales = transform_to_pharma_sales(covid_data)
    social_posts = transform_to_social_posts(covid_data)
    
    print(f"✅ Transformed data:")
    print(f"   - {len(hospital_records)} hospital records")
    print(f"   - {len(pharma_sales)} pharma sales")
    print(f"   - {len(social_posts)} social posts")
    
    # Import to database
    print("\nImporting to MySQL database...")
    import_to_database(hospital_records, pharma_sales, social_posts)
    
    print("\n" + "=" * 60)
    print("✅ Data import complete! Ready for ML predictions.")
    print("=" * 60)

if __name__ == "__main__":
    import sys
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    main(days=days)

