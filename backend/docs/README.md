# IPO Data Scraper

A comprehensive Python tool for scraping IPO (Initial Public Offering) data from multiple financial websites. This tool collects detailed information about current IPOs and saves the data in structured JSON format for easy analysis and processing.

## Features

### 📊 Data Collection
- **Current IPOs**: Collects all active IPO information
- **8 Field Categories**: Comprehensive data collection across all IPO aspects
- **Multiple Sources**: Scrapes from Screener.in, MoneyControl, Angel One, and more
- **Data Validation**: Ensures data quality and completeness
- **Rate Limiting**: Respectful scraping with configurable delays

### 📁 Data Storage
- **JSON Format**: Easy to read and process data files
- **Organized Structure**: Separate files for current, upcoming, and past IPOs
- **Daily Snapshots**: Historical data tracking
- **Individual IPO Files**: Detailed information for each IPO

### 🔧 Technical Features
- **Modular Design**: Easy to add new scrapers and data sources
- **Error Handling**: Robust error handling and logging
- **Data Cleaning**: Automatic data standardization and cleaning
- **Configurable**: Easy configuration through settings file

## Data Fields Collected

### 1. Basic Information
- `ipo_name`: Company name
- `exchange`: Stock exchange (NSE/BSE/SME)
- `ipo_type`: IPO category (Mainboard/SME/Startup)

### 2. Date Fields
- `open_date`: IPO subscription opening date
- `close_date`: IPO subscription closing date
- `listing_date`: Stock exchange listing date
- `allotment_date`: Share allotment date
- `refund_date`: Refund processing date

### 3. Pricing & Allocation
- `price_band`: Min-max price range (₹100-120)
- `lot_size`: Minimum shares per lot
- `issue_size`: Total issue size in crores

### 4. Financial Metrics
- `market_cap`: Market capitalization in crores
- `pe_ratio`: Price-to-Earnings ratio
- `roce`: Return on Capital Employed
- `eps`: Earnings per Share
- `book_value`: Book value per share

### 5. Allocation Splits
- `qib_split`: Qualified Institutional Buyers percentage
- `nii_split`: Non-Institutional Investors percentage
- `retail_split`: Retail investors percentage

### 6. Company Details
- `objectives`: IPO fund utilization objectives
- `registrar`: IPO registrar company name
- `promoter_holding_pre`: Promoter stake before IPO
- `promoter_holding_post`: Promoter stake after IPO

### 7. Investor Information
- `anchor_investors`: List of anchor investors
- `peer_comparison`: Industry peer analysis data
- `past_performance`: Historical performance metrics

### 8. Metadata
- `data_source`: Source of the data
- `last_updated`: Last update timestamp
- `scraped_at`: When data was scraped

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ipo-scraper
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create necessary directories**
   ```bash
   mkdir -p logs data/current_ipos data/upcoming_ipos data/past_ipos
   ```

## Usage

### Basic Usage

Run the scraper to collect current IPO data:

```bash
python main.py
```

### Configuration

Edit `config/settings.py` to customize:
- Target websites
- Scraping parameters
- File naming conventions
- Data field configurations

### Output Structure

```
ipo-scraper/
├── data/
│   ├── current_ipos/
│   │   ├── current_ipo_20241201.json
│   │   ├── ipo_CompanyName_20241201.json
│   │   └── ...
│   ├── upcoming_ipos/
│   └── past_ipos/
├── logs/
│   └── ipo_scraper.log
└── ...
```

## Project Structure

```
ipo-scraper/
├── config/
│   ├── __init__.py
│   └── settings.py          # Configuration settings
├── scrapers/
│   ├── __init__.py
│   ├── base_scraper.py      # Base scraper class
│   └── screener_scraper.py  # Screener.in scraper
├── utils/
│   ├── __init__.py
│   ├── file_manager.py      # File operations
│   └── data_validator.py    # Data validation
├── data/                    # Scraped data storage
├── logs/                    # Application logs
├── main.py                  # Main application
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Adding New Scrapers

To add a new website scraper:

1. **Create a new scraper class** in `scrapers/`:
   ```python
   from .base_scraper import BaseScraper
   
   class NewWebsiteScraper(BaseScraper):
       def __init__(self):
           super().__init__("NewWebsite")
           
       def get_current_ipo_list(self):
           # Implementation here
           pass
           
       def get_ipo_details(self, ipo_url):
           # Implementation here
           pass
   ```

2. **Add to configuration** in `config/settings.py`:
   ```python
   TARGET_WEBSITES = {
       "newwebsite": {
           "base_url": "https://newwebsite.com",
           "ipo_page": "https://newwebsite.com/ipo",
           "enabled": True
       }
   }
   ```

3. **Register in main.py**:
   ```python
   from scrapers import NewWebsiteScraper
   
   self.scrapers = [
       ScreenerScraper(),
       NewWebsiteScraper(),
   ]
   ```

## Data Validation

The tool includes comprehensive data validation:

- **Required Fields**: Ensures all essential fields are present
- **Format Validation**: Validates dates, numbers, percentages
- **Data Cleaning**: Standardizes data formats
- **Completeness Score**: Calculates data completeness percentage

## Logging

The application provides detailed logging:

- **File Logging**: Daily rotating log files
- **Console Output**: Real-time progress updates
- **Error Tracking**: Detailed error information
- **Statistics**: Scraping success rates and metrics

## Future Enhancements

- [ ] **Database Integration**: PostgreSQL/MongoDB support
- [ ] **Web Interface**: Dashboard for viewing scraped data
- [ ] **API Endpoints**: REST API for data access
- [ ] **Scheduled Scraping**: Automated daily scraping
- [ ] **Email Notifications**: Alerts for new IPOs
- [ ] **Data Analytics**: Built-in analysis tools
- [ ] **More Sources**: Additional financial websites
- [ ] **Real-time Updates**: Live data streaming

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This tool is for educational and research purposes only. Please respect the terms of service of the websites being scraped and use the data responsibly. The authors are not responsible for any misuse of this tool.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the logs in `logs/ipo_scraper.log`
- Review the configuration in `config/settings.py`
