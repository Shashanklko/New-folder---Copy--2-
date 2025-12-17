#!/usr/bin/env python3
"""
Generate comprehensive reports based on ML predictions and COVID-19 data
"""

import pandas as pd
import pymysql
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import json

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'avoidesse'),
    'charset': 'utf8mb4'
}

def get_db_conn():
    return pymysql.connect(**DB_CONFIG)

def generate_summary_report():
    """Generate comprehensive summary report"""
    conn = get_db_conn()
    
    try:
        # Fetch aggregated summaries
        summary_df = pd.read_sql("SELECT * FROM aggregated_summary ORDER BY date DESC, outbreak_risk_score DESC", conn)
        
        # Fetch raw data counts
        hospital_count = pd.read_sql("SELECT COUNT(*) as count FROM hospital_record", conn).iloc[0]['count']
        pharma_count = pd.read_sql("SELECT COUNT(*) as count FROM pharma_sale", conn).iloc[0]['count']
        social_count = pd.read_sql("SELECT COUNT(*) as count FROM social_post", conn).iloc[0]['count']
        
        # Calculate statistics
        report = {
            "generated_at": datetime.now().isoformat(),
            "data_summary": {
                "total_hospital_records": int(hospital_count),
                "total_pharma_sales": int(pharma_count),
                "total_social_posts": int(social_count),
                "total_districts_monitored": len(summary_df['district'].unique()) if not summary_df.empty else 0
            },
            "risk_analysis": {},
            "district_insights": [],
            "recommendations": []
        }
        
        if not summary_df.empty:
            # Overall risk statistics
            high_risk = summary_df[summary_df['outbreak_risk_score'] >= 0.7]
            medium_risk = summary_df[(summary_df['outbreak_risk_score'] >= 0.4) & (summary_df['outbreak_risk_score'] < 0.7)]
            low_risk = summary_df[summary_df['outbreak_risk_score'] < 0.4]
            
            report["risk_analysis"] = {
                "high_risk_districts": len(high_risk['district'].unique()) if not high_risk.empty else 0,
                "medium_risk_districts": len(medium_risk['district'].unique()) if not medium_risk.empty else 0,
                "low_risk_districts": len(low_risk['district'].unique()) if not low_risk.empty else 0,
                "average_risk_score": float(summary_df['outbreak_risk_score'].mean()) if not summary_df.empty else 0,
                "highest_risk_score": float(summary_df['outbreak_risk_score'].max()) if not summary_df.empty else 0
            }
            
            # District-wise insights
            for district in summary_df['district'].unique():
                district_data = summary_df[summary_df['district'] == district]
                latest = district_data.iloc[-1] if not district_data.empty else None
                
                if latest is not None:
                    report["district_insights"].append({
                        "district": district,
                        "latest_risk_score": float(latest['outbreak_risk_score']),
                        "alert_level": latest['alert_level'],
                        "total_cases": int(latest['hospital_case_count']),
                        "severe_cases": int(latest['severe_case_count']),
                        "pharma_sales": int(latest['pharma_sales_count']),
                        "negative_social_posts": int(latest['negative_posts_count']),
                        "primary_diagnosis": latest['diagnosis'],
                        "date": latest['date'].isoformat() if hasattr(latest['date'], 'isoformat') else str(latest['date'])
                    })
            
            # Generate recommendations
            high_risk_districts = summary_df[summary_df['outbreak_risk_score'] >= 0.7]
            if not high_risk_districts.empty:
                report["recommendations"].append({
                    "priority": "HIGH",
                    "action": "Immediate intervention required",
                    "districts": high_risk_districts['district'].unique().tolist(),
                    "suggestions": [
                        "Deploy medical teams to affected districts",
                        "Increase testing and surveillance",
                        "Set up temporary treatment centers",
                        "Launch public awareness campaigns"
                    ]
                })
            
            medium_risk_districts = summary_df[(summary_df['outbreak_risk_score'] >= 0.4) & (summary_df['outbreak_risk_score'] < 0.7)]
            if not medium_risk_districts.empty:
                report["recommendations"].append({
                    "priority": "MEDIUM",
                    "action": "Enhanced monitoring recommended",
                    "districts": medium_risk_districts['district'].unique().tolist(),
                    "suggestions": [
                        "Increase data collection frequency",
                        "Monitor trends closely",
                        "Prepare response teams",
                        "Stock up on essential medicines"
                    ]
                })
        
        return report
        
    except Exception as e:
        print(f"Error generating report: {e}")
        return {"error": str(e)}
    finally:
        conn.close()

def save_report_to_file(report, filename=None):
    """Save report to JSON file"""
    if filename is None:
        filename = f"reports/covid_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    os.makedirs("reports", exist_ok=True)
    
    with open(filename, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    print(f"Report saved to: {filename}")
    return filename

def print_report_summary(report):
    """Print a human-readable summary of the report"""
    print("\n" + "=" * 60)
    print("COVID-19 Health Surveillance Report")
    print("=" * 60)
    print(f"Generated: {report['generated_at']}")
    
    print("\n📊 Data Summary:")
    data = report['data_summary']
    print(f"  - Hospital Records: {data['total_hospital_records']:,}")
    print(f"  - Pharma Sales: {data['total_pharma_sales']:,}")
    print(f"  - Social Posts: {data['total_social_posts']:,}")
    print(f"  - Districts Monitored: {data['total_districts_monitored']}")
    
    if 'risk_analysis' in report and report['risk_analysis']:
        print("\n⚠️ Risk Analysis:")
        risk = report['risk_analysis']
        print(f"  - High Risk Districts: {risk.get('high_risk_districts', 0)}")
        print(f"  - Medium Risk Districts: {risk.get('medium_risk_districts', 0)}")
        print(f"  - Low Risk Districts: {risk.get('low_risk_districts', 0)}")
        print(f"  - Average Risk Score: {risk.get('average_risk_score', 0):.2f}")
        print(f"  - Highest Risk Score: {risk.get('highest_risk_score', 0):.2f}")
    
    if report.get('recommendations'):
        print("\n💡 Recommendations:")
        for rec in report['recommendations']:
            print(f"\n  [{rec['priority']}] {rec['action']}")
            print(f"  Districts: {', '.join(rec['districts'])}")
            for suggestion in rec['suggestions']:
                print(f"    • {suggestion}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    report = generate_summary_report()
    if "error" not in report:
        print_report_summary(report)
        save_report_to_file(report)
    else:
        print(f"Error: {report['error']}")

