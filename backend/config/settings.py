import os
from datetime import datetime

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CURRENT_IPOS_DIR = os.path.join(DATA_DIR, "current_ipos")
UPCOMING_IPOS_DIR = os.path.join(DATA_DIR, "upcoming_ipos")
PAST_IPOS_DIR = os.path.join(DATA_DIR, "past_ipos")

# Create directories if they don't exist
for directory in [DATA_DIR, CURRENT_IPOS_DIR, UPCOMING_IPOS_DIR, PAST_IPOS_DIR]:
    os.makedirs(directory, exist_ok=True)

# IPO Data Fields Configuration
CURRENT_IPO_FIELDS = {
    # 1. BASIC INFORMATION
    "basic_info": {
        "ipo_name": "Company name",
        "exchange": "Stock exchange (NSE/BSE/SME)",
        "ipo_type": "IPO category (Mainboard/SME/Startup)"
    },
    
    # 2. DATE FIELDS
    "dates": {
        "open_date": "IPO subscription opening date",
        "close_date": "IPO subscription closing date",
        "listing_date": "Stock exchange listing date",
        "allotment_date": "Share allotment date",
        "refund_date": "Refund processing date"
    },
    
    # 3. PRICING & ALLOCATION
    "pricing": {
        "price_band": "Min-max price range (₹100-120)",
        "lot_size": "Minimum shares per lot",
        "issue_size": "Total issue size in crores"
    },
    
    # 4. FINANCIAL METRICS
    "financial": {
        "market_cap": "Market capitalization in crores",
        "pe_ratio": "Price-to-Earnings ratio",
        "roce": "Return on Capital Employed",
        "eps": "Earnings per Share",
        "book_value": "Book value per share"
    },
    
    # 5. ALLOCATION SPLITS
    "allocation": {
        "qib_split": "Qualified Institutional Buyers percentage",
        "nii_split": "Non-Institutional Investors percentage",
        "retail_split": "Retail investors percentage"
    },
    
    # 6. COMPANY DETAILS
    "company": {
        "objectives": "IPO fund utilization objectives",
        "registrar": "IPO registrar company name",
        "promoter_holding_pre": "Promoter stake before IPO",
        "promoter_holding_post": "Promoter stake after IPO"
    },
    
    # 7. INVESTOR INFORMATION
    "investors": {
        "anchor_investors": "List of anchor investors",
        "peer_comparison": "Industry peer analysis data",
        "past_performance": "Historical performance metrics"
    },
    
    # 8. METADATA
    "metadata": {
        "data_source": "Source of the data",
        "last_updated": "Last update timestamp",
        "scraped_at": "When data was scraped"
    }
}

# Upcoming IPO Fields Configuration (Simplified)
UPCOMING_IPO_FIELDS = {
    # 1. BASIC INFORMATION
    "basic_info": {
        "ipo_name": "Company name",
        "exchange": "Stock exchange (NSE/BSE/SME)",
        "ipo_type": "IPO category (Mainboard/SME/Startup)"
    },
    
    # 2. DATE FIELDS
    "dates": {
        "open_date": "IPO subscription opening date",
        "close_date": "IPO subscription closing date",
        "listing_date": "Stock exchange listing date"
    },
    
    # 3. METADATA
    "metadata": {
        "data_source": "Source of the data",
        "last_updated": "Last update timestamp",
        "scraped_at": "When data was scraped"
    }
}

# Target websites for scraping
TARGET_WEBSITES = {
    "screener": {
        "base_url": "https://www.screener.in",
        "ipo_page": "https://www.screener.in/ipo/",
        "enabled": True
    },
    "moneycontrol": {
        "base_url": "https://www.moneycontrol.com",
        "ipo_page": "https://www.moneycontrol.com/ipo/",
        "enabled": True
    },
    "angelone": {
        "base_url": "https://www.angelone.in",
        "ipo_page": "https://www.angelone.in/ipo",
        "enabled": True
    }
}

# Scraping settings
SCRAPING_CONFIG = {
    "request_delay": 2,  # seconds between requests
    "timeout": 30,  # request timeout
    "max_retries": 3,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

# File naming convention
FILE_CONFIG = {
    "current_ipo_format": "current_ipo_{date}.json",
    "ipo_detail_format": "ipo_{ipo_name}_{date}.json",
    "date_format": "%Y%m%d"
}
