#!/usr/bin/env python3
"""
Field Coverage Analysis Report
Analyzes the current IPO data to show field coverage statistics
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
from collections import defaultdict

def load_latest_ipo_data():
    """Load the latest consolidated IPO data"""
    data_dir = "data/current_ipos"
    
    # Find the latest consolidated file
    files = [f for f in os.listdir(data_dir) if f.startswith("consolidated_ipo_list_")]
    if not files:
        return None
    
    latest_file = max(files)
    filepath = os.path.join(data_dir, latest_file)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_field_coverage(ipo_data):
    """Analyze field coverage across all IPOs"""
    
    # Define all required fields by category
    field_categories = {
        "basic_info": ["ipo_name", "exchange", "ipo_type"],
        "dates": ["open_date", "close_date", "listing_date", "allotment_date", "refund_date"],
        "pricing_allocation": ["price_band", "lot_size", "issue_size"],
        "financial_metrics": ["market_cap", "pe_ratio", "roce", "eps", "book_value"],
        "allocation_splits": ["qib_split", "nii_split", "retail_split"],
        "company_details": ["objectives", "registrar", "promoter_holding_pre", "promoter_holding_post"],
        "investor_info": ["anchor_investors", "peer_comparison", "past_performance"]
    }
    
    # Initialize counters
    total_ipos = len(ipo_data["ipos"])
    field_stats = defaultdict(lambda: {"present": 0, "missing": 0, "percentage": 0})
    category_stats = defaultdict(lambda: {"present": 0, "missing": 0, "percentage": 0})
    
    # Analyze each IPO
    for ipo in ipo_data["ipos"]:
        for category, fields in field_categories.items():
            category_data = ipo.get(category, {})
            category_present = 0
            category_total = len(fields)
            
            for field in fields:
                if field in category_data and category_data[field] and category_data[field] != "":
                    field_stats[f"{category}.{field}"]["present"] += 1
                    category_present += 1
                else:
                    field_stats[f"{category}.{field}"]["missing"] += 1
            
            # Update category stats
            category_stats[category]["present"] += category_present
            category_stats[category]["missing"] += (category_total - category_present)
    
    # Calculate percentages
    for field_path, stats in field_stats.items():
        total = stats["present"] + stats["missing"]
        stats["percentage"] = (stats["present"] / total * 100) if total > 0 else 0
    
    for category, stats in category_stats.items():
        total = stats["present"] + stats["missing"]
        stats["percentage"] = (stats["present"] / total * 100) if total > 0 else 0
    
    return {
        "total_ipos": total_ipos,
        "field_stats": dict(field_stats),
        "category_stats": dict(category_stats),
        "scraped_at": ipo_data["scraped_at"]
    }

def generate_report(analysis):
    """Generate a comprehensive coverage report"""
    
    print("=" * 80)
    print("📊 IPO DATA FIELD COVERAGE ANALYSIS REPORT")
    print("=" * 80)
    print(f"📅 Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📊 Data Scraped At: {analysis['scraped_at']}")
    print(f"🏢 Total IPOs Analyzed: {analysis['total_ipos']}")
    print()
    
    # Overall statistics
    print("📈 OVERALL STATISTICS")
    print("-" * 40)
    
    total_fields = len(analysis['field_stats'])
    total_present = sum(stats['present'] for stats in analysis['field_stats'].values())
    total_possible = total_fields * analysis['total_ipos']
    overall_coverage = (total_present / total_possible * 100) if total_possible > 0 else 0
    
    print(f"Total Fields: {total_fields}")
    print(f"Total Data Points: {total_possible}")
    print(f"Present Data Points: {total_present}")
    print(f"Missing Data Points: {total_possible - total_present}")
    print(f"Overall Coverage: {overall_coverage:.1f}%")
    print()
    
    # Category-wise analysis
    print("📋 CATEGORY-WISE COVERAGE")
    print("-" * 40)
    
    for category, stats in analysis['category_stats'].items():
        print(f"{category.replace('_', ' ').title()}: {stats['percentage']:.1f}%")
        print(f"  Present: {stats['present']}, Missing: {stats['missing']}")
    print()
    
    # Field-wise analysis
    print("🔍 FIELD-WISE COVERAGE")
    print("-" * 40)
    
    # Group fields by category
    field_groups = defaultdict(list)
    for field_path, stats in analysis['field_stats'].items():
        category, field = field_path.split('.', 1)
        field_groups[category].append((field, stats))
    
    for category in ["basic_info", "dates", "pricing_allocation", "financial_metrics", 
                    "allocation_splits", "company_details", "investor_info"]:
        print(f"\n{category.replace('_', ' ').upper()}:")
        print("-" * len(category))
        
        if category in field_groups:
            for field, stats in field_groups[category]:
                status = "✅" if stats['percentage'] > 50 else "⚠️" if stats['percentage'] > 0 else "❌"
                print(f"  {status} {field}: {stats['percentage']:.1f}% ({stats['present']}/{analysis['total_ipos']})")
        else:
            print("  No data available")
    
    print()
    
    # Missing fields analysis
    print("❌ CRITICALLY MISSING FIELDS (< 10% coverage)")
    print("-" * 50)
    
    critical_missing = []
    for field_path, stats in analysis['field_stats'].items():
        if stats['percentage'] < 10:
            critical_missing.append((field_path, stats))
    
    if critical_missing:
        for field_path, stats in critical_missing:
            print(f"  {field_path}: {stats['percentage']:.1f}% ({stats['present']}/{analysis['total_ipos']})")
    else:
        print("  No critically missing fields!")
    
    print()
    
    # Recommendations
    print("💡 RECOMMENDATIONS FOR IMPROVEMENT")
    print("-" * 40)
    
    recommendations = []
    
    # Check which sources are working
    source_analysis = analyze_data_sources(analysis)
    
    if source_analysis['zerodha_coverage'] < 50:
        recommendations.append("🔧 Debug Zerodha scraper - it's not providing enough basic info")
    
    if source_analysis['screener_coverage'] < 30:
        recommendations.append("🔧 Debug Screener.in scraper - financial metrics are missing")
    
    if source_analysis['chittorgarh_coverage'] < 10:
        recommendations.append("🔧 Debug Chittorgarh scraper - allocation splits and company details missing")
    
    if source_analysis['moneycontrol_coverage'] < 10:
        recommendations.append("🔧 Debug MoneyControl scraper - investor info missing")
    
    if not recommendations:
        recommendations.append("✅ All sources are working well!")
    
    for rec in recommendations:
        print(f"  {rec}")
    
    print()
    print("🎯 PRIORITY ACTIONS:")
    print("-" * 20)
    
    # Priority based on coverage
    low_coverage_categories = []
    for category, stats in analysis['category_stats'].items():
        if stats['percentage'] < 30:
            low_coverage_categories.append((category, stats['percentage']))
    
    low_coverage_categories.sort(key=lambda x: x[1])
    
    for i, (category, coverage) in enumerate(low_coverage_categories[:3], 1):
        print(f"  {i}. Fix {category.replace('_', ' ')} coverage ({coverage:.1f}%)")
    
    print()
    print("=" * 80)

def analyze_data_sources(analysis):
    """Analyze which data sources are contributing"""
    
    # This is a simplified analysis based on field patterns
    # In a real implementation, you'd track data sources more explicitly
    
    source_coverage = {
        'zerodha_coverage': 0,
        'screener_coverage': 0,
        'chittorgarh_coverage': 0,
        'moneycontrol_coverage': 0
    }
    
    # Basic info fields (typically from Zerodha)
    basic_fields = ['basic_info.ipo_name', 'basic_info.ipo_type', 'basic_info.status']
    source_coverage['zerodha_coverage'] = sum(
        analysis['field_stats'].get(field, {}).get('percentage', 0) 
        for field in basic_fields
    ) / len(basic_fields)
    
    # Financial metrics (typically from Screener.in)
    financial_fields = ['financial_metrics.market_cap', 'financial_metrics.pe_ratio']
    source_coverage['screener_coverage'] = sum(
        analysis['field_stats'].get(field, {}).get('percentage', 0) 
        for field in financial_fields
    ) / len(financial_fields)
    
    # Allocation splits (typically from Chittorgarh)
    allocation_fields = ['allocation_splits.qib_split', 'allocation_splits.nii_split']
    source_coverage['chittorgarh_coverage'] = sum(
        analysis['field_stats'].get(field, {}).get('percentage', 0) 
        for field in allocation_fields
    ) / len(allocation_fields)
    
    # Investor info (typically from MoneyControl)
    investor_fields = ['investor_info.anchor_investors', 'investor_info.peer_comparison']
    source_coverage['moneycontrol_coverage'] = sum(
        analysis['field_stats'].get(field, {}).get('percentage', 0) 
        for field in investor_fields
    ) / len(investor_fields)
    
    return source_coverage

def main():
    """Main analysis function"""
    
    print("🔍 Loading IPO data...")
    ipo_data = load_latest_ipo_data()
    
    if not ipo_data:
        print("❌ No consolidated IPO data found!")
        return
    
    print(f"✅ Loaded data with {len(ipo_data['ipos'])} IPOs")
    
    print("📊 Analyzing field coverage...")
    analysis = analyze_field_coverage(ipo_data)
    
    print("📋 Generating report...")
    generate_report(analysis)
    
    # Save detailed analysis to file
    analysis_file = f"field_coverage_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(analysis_file, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Detailed analysis saved to: {analysis_file}")

if __name__ == "__main__":
    main()
