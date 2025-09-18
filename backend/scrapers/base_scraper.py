import time
import requests
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
from loguru import logger
from fake_useragent import UserAgent
from config.settings import SCRAPING_CONFIG

class BaseScraper(ABC):
    """Base class for all IPO scrapers"""
    
    def __init__(self, website_name: str):
        self.website_name = website_name
        self.session = requests.Session()
        self.ua = UserAgent()
        self.setup_session()
        
    def setup_session(self):
        """Setup session with headers and configuration"""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
    def make_request(self, url: str, method: str = 'GET', **kwargs) -> Optional[requests.Response]:
        """Make HTTP request with retry logic and rate limiting"""
        max_retries = SCRAPING_CONFIG.get('max_retries', 3)
        timeout = SCRAPING_CONFIG.get('timeout', 30)
        delay = SCRAPING_CONFIG.get('request_delay', 2)
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Making {method} request to {url} (attempt {attempt + 1})")
                
                # Add delay between requests
                if attempt > 0:
                    time.sleep(delay)
                
                response = self.session.request(
                    method=method,
                    url=url,
                    timeout=timeout,
                    **kwargs
                )
                
                response.raise_for_status()
                logger.success(f"Successfully fetched {url}")
                return response
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    logger.error(f"Failed to fetch {url} after {max_retries} attempts")
                    return None
                
                # Exponential backoff
                time.sleep(delay * (2 ** attempt))
        
        return None
    
    def get_page_content(self, url: str) -> Optional[str]:
        """Get page content as text"""
        response = self.make_request(url)
        if response:
            return response.text
        return None
    
    def is_valid_response(self, response: requests.Response) -> bool:
        """Check if response is valid"""
        return (
            response is not None and
            response.status_code == 200 and
            len(response.content) > 0
        )
    
    @abstractmethod
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of current IPOs - to be implemented by subclasses"""
        pass
    
    @abstractmethod
    def get_ipo_details(self, ipo_url: str) -> Dict[str, Any]:
        """Get detailed information for a specific IPO - to be implemented by subclasses"""
        pass
    
    def extract_text(self, element) -> str:
        """Extract text from HTML element safely"""
        if element is None:
            return ""
        return element.get_text(strip=True) if hasattr(element, 'get_text') else str(element).strip()
    
    def extract_number(self, text: str) -> Optional[str]:
        """Extract numeric value from text"""
        if not text:
            return None
        
        import re
        # Remove currency symbols, commas, and extract number
        cleaned = re.sub(r'[₹,,\s]', '', text)
        match = re.search(r'\d+(?:\.\d+)?', cleaned)
        return match.group() if match else None
    
    def extract_percentage(self, text: str) -> Optional[str]:
        """Extract percentage value from text"""
        if not text:
            return None
        
        import re
        # Remove % symbol and extract number
        cleaned = re.sub(r'[%\s]', '', text)
        match = re.search(r'\d+(?:\.\d+)?', cleaned)
        return match.group() if match else None
    
    def extract_date(self, text: str) -> Optional[str]:
        """Extract and standardize date from text"""
        if not text:
            return None
        
        import re
        from datetime import datetime
        
        # Common date patterns
        date_patterns = [
            r'(\d{1,2})/(\d{1,2})/(\d{4})',  # DD/MM/YYYY
            r'(\d{1,2})-(\d{1,2})-(\d{4})',  # DD-MM-YYYY
            r'(\d{4})-(\d{1,2})-(\d{1,2})',  # YYYY-MM-DD
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    if len(match.group(1)) == 4:  # YYYY-MM-DD
                        date_obj = datetime.strptime(match.group(0), '%Y-%m-%d')
                    else:  # DD/MM/YYYY or DD-MM-YYYY
                        separator = '/' if '/' in match.group(0) else '-'
                        date_obj = datetime.strptime(match.group(0), f'%d{separator}%m{separator}%Y')
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
        
        return None
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        import re
        # Remove extra whitespace and normalize
        cleaned = re.sub(r'\s+', ' ', text.strip())
        return cleaned
    
    def log_scraping_stats(self, total_ipos: int, successful_scrapes: int, failed_scrapes: int):
        """Log scraping statistics"""
        logger.info(f"Scraping completed for {self.website_name}")
        logger.info(f"Total IPOs found: {total_ipos}")
        logger.info(f"Successfully scraped: {successful_scrapes}")
        logger.info(f"Failed scrapes: {failed_scrapes}")
        logger.info(f"Success rate: {(successful_scrapes/total_ipos*100):.1f}%" if total_ipos > 0 else "N/A")
