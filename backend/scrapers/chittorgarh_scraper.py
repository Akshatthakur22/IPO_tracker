#!/usr/bin/env python3
"""
Chittorgarh IPO Scraper using Selenium
"""

import time
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
from loguru import logger

from .base_scraper import BaseScraper
from config.settings import SCRAPING_CONFIG

class ChittorgarhScraper(BaseScraper):
    """Scraper for Chittorgarh.com IPO data"""
    
    def __init__(self):
        super().__init__("Chittorgarh")
        self.base_url = "https://www.chittorgarh.com"
        self.ipo_url = f"{self.base_url}/ipo/"
        self.driver = None
        
    def _setup_driver(self):
        """Setup Chrome driver with options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument(f"user-agent={SCRAPING_CONFIG['user_agent']}")
        
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.service import Service
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(30)
            return True
        except Exception as e:
            logger.error(f"Failed to setup Chrome driver: {e}")
            return False
    
    def _cleanup_driver(self):
        """Clean up the driver"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get current IPO list from Chittorgarh"""
        logger.info("🔍 Scraping current IPOs from Chittorgarh...")
        
        if not self._setup_driver():
            return []
        
        try:
            # Navigate to the IPO page
            self.driver.get(self.ipo_url)
            logger.info(f"📄 Loaded page: {self.ipo_url}")
            
            # Wait for the page to load
            time.sleep(5)
            
            # Wait for the main content to load
            try:
                WebDriverWait(self.driver, 20).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "card"))
                )
            except TimeoutException:
                logger.warning("⏰ Timeout waiting for page to load")
            
            # Get the page source after JavaScript has rendered
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Save the rendered HTML for debugging
            with open('chittorgarh_rendered.html', 'w', encoding='utf-8') as f:
                f.write(page_source)
            logger.info("💾 Saved rendered HTML to chittorgarh_rendered.html")
            
            # Extract IPOs from the rendered page
            ipos = self._extract_ipos_from_rendered_page(soup)
            
            logger.info(f"✅ Found {len(ipos)} IPOs from Chittorgarh")
            return ipos
            
        except Exception as e:
            logger.error(f"❌ Error scraping Chittorgarh: {e}")
            return []
        finally:
            self._cleanup_driver()
    
    def _extract_ipos_from_rendered_page(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPO data from the rendered page"""
        ipos = []
        
        # Look for IPO cards in the rendered content
        # Based on the debug output, we need to look for specific patterns
        
        # Method 1: Look for table rows with IPO data
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skip header row
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    ipo_data = self._extract_ipo_from_table_row(cells)
                    if ipo_data:
                        ipos.append(ipo_data)
        
        # Method 2: Look for IPO cards/divs
        ipo_cards = soup.find_all(['div', 'article'], class_=re.compile(r'ipo|card|item'))
        for card in ipo_cards:
            ipo_data = self._extract_ipo_from_card(card)
            if ipo_data:
                ipos.append(ipo_data)
        
        # Method 3: Look for links containing IPO information
        ipo_links = soup.find_all('a', href=re.compile(r'ipo'))
        for link in ipo_links:
            ipo_data = self._extract_ipo_from_link(link)
            if ipo_data:
                ipos.append(ipo_data)
        
        # Remove duplicates based on company name
        unique_ipos = {}
        for ipo in ipos:
            name = ipo.get('ipo_name', '').strip()
            if name and name not in unique_ipos:
                unique_ipos[name] = ipo
        
        return list(unique_ipos.values())
    
    def _extract_ipo_from_table_row(self, cells: List) -> Optional[Dict[str, Any]]:
        """Extract IPO data from a table row"""
        try:
            if len(cells) < 3:
                return None
            
            # Extract company name from first cell
            company_cell = cells[0]
            company_link = company_cell.find('a')
            company_name = company_link.get_text(strip=True) if company_link else company_cell.get_text(strip=True)
            
            if not company_name:
                return None
            
            # Extract dates from subsequent cells
            open_date = ""
            close_date = ""
            
            for i, cell in enumerate(cells[1:], 1):
                cell_text = cell.get_text(strip=True)
                if re.search(r'\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', cell_text, re.IGNORECASE):
                    if not open_date:
                        open_date = self._parse_chittorgarh_date(cell_text)
                    elif not close_date:
                        close_date = self._parse_chittorgarh_date(cell_text)
            
            return {
                'ipo_name': company_name,
                'open_date': open_date,
                'close_date': close_date,
                'data_source': 'Chittorgarh',
                'detail_url': company_link.get('href') if company_link else None
            }
            
        except Exception as e:
            logger.error(f"Error extracting IPO from table row: {e}")
            return None
    
    def _extract_ipo_from_card(self, card) -> Optional[Dict[str, Any]]:
        """Extract IPO data from a card element"""
        try:
            # Look for company name
            name_elem = card.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'strong', 'b'])
            if not name_elem:
                return None
            
            company_name = name_elem.get_text(strip=True)
            if not company_name or len(company_name) < 3:
                return None
            
            # Look for dates
            card_text = card.get_text()
            dates = re.findall(r'\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', card_text, re.IGNORECASE)
            
            open_date = ""
            close_date = ""
            if len(dates) >= 1:
                open_date = self._parse_chittorgarh_date(dates[0])
            if len(dates) >= 2:
                close_date = self._parse_chittorgarh_date(dates[1])
            
            return {
                'ipo_name': company_name,
                'open_date': open_date,
                'close_date': close_date,
                'data_source': 'Chittorgarh'
            }
            
        except Exception as e:
            logger.error(f"Error extracting IPO from card: {e}")
            return None
    
    def _extract_ipo_from_link(self, link) -> Optional[Dict[str, Any]]:
        """Extract IPO data from a link element"""
        try:
            company_name = link.get_text(strip=True)
            if not company_name or len(company_name) < 3:
                return None
            
            # Check if this looks like an IPO link
            href = link.get('href', '')
            if not re.search(r'ipo', href, re.IGNORECASE):
                return None
            
            return {
                'ipo_name': company_name,
                'detail_url': href if href.startswith('http') else f"{self.base_url}{href}",
                'data_source': 'Chittorgarh'
            }
            
        except Exception as e:
            logger.error(f"Error extracting IPO from link: {e}")
            return None
    
    def _parse_chittorgarh_date(self, date_str: str) -> str:
        """Parse date string from Chittorgarh"""
        try:
            # Handle formats like "01 Sep", "Sep 01", etc.
            date_patterns = [
                r'(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)',
                r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{1,2})'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, date_str, re.IGNORECASE)
                if match:
                    if match.group(1).isdigit():
                        day = match.group(1)
                        month = match.group(2)
                    else:
                        day = match.group(2)
                        month = match.group(1)
                    
                    # Convert month name to number
                    month_map = {
                        'jan': '01', 'feb': '02', 'mar': '03', 'apr': '04',
                        'may': '05', 'jun': '06', 'jul': '07', 'aug': '08',
                        'sep': '09', 'oct': '10', 'nov': '11', 'dec': '12'
                    }
                    
                    month_num = month_map.get(month.lower(), '01')
                    current_year = datetime.now().year
                    
                    return f"{current_year}-{month_num}-{day.zfill(2)}"
            
            return ""
            
        except Exception as e:
            logger.error(f"Error parsing date '{date_str}': {e}")
            return ""
    
    def get_ipo_details(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed IPO information"""
        # Handle both old and new data structures
        ipo_name = ipo_data.get('basic_info', {}).get('ipo_name', '') or ipo_data.get('ipo_name', '')
        logger.info(f"🔍 Getting details for {ipo_name}")
        
        detail_url = ipo_data.get('detail_url')
        if not detail_url:
            logger.warning("No detail URL provided")
            return ipo_data
        
        if not self._setup_driver():
            return ipo_data
        
        try:
            # Navigate to the detail page
            self.driver.get(detail_url)
            time.sleep(3)
            
            # Wait for page to load
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
            except TimeoutException:
                logger.warning("⏰ Timeout waiting for detail page to load")
            
            # Get the rendered page
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Extract additional details
            details = self._extract_ipo_details_from_page(soup)
            
            # Merge with existing data
            ipo_data.update(details)
            
            return ipo_data
            
        except Exception as e:
            logger.error(f"❌ Error getting IPO details: {e}")
            return ipo_data
        finally:
            self._cleanup_driver()
    
    def _extract_ipo_details_from_page(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract detailed IPO information from the page"""
        details = {}
        
        # Look for allocation splits with improved patterns
        allocation_text = soup.get_text()
        
        # QIB allocation - multiple patterns for better coverage
        qib_patterns = [
            r'QIB[:\s]*(\d+(?:\.\d+)?%?)',
            r'Qualified Institutional[:\s]*(\d+(?:\.\d+)?%?)',
            r'Institutional[:\s]*(\d+(?:\.\d+)?%?)',
            r'QIB.*?(\d+(?:\.\d+)?%?)',
            r'(\d+(?:\.\d+)?%?).*?QIB'
        ]
        
        for pattern in qib_patterns:
            qib_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if qib_match:
                details['qib_split'] = qib_match.group(1)
                logger.info(f"✅ Found QIB allocation: {qib_match.group(1)}")
                break
        
        # NII allocation
        nii_patterns = [
            r'NII[:\s]*(\d+(?:\.\d+)?%?)',
            r'Non-Institutional[:\s]*(\d+(?:\.\d+)?%?)',
            r'Non Institutional[:\s]*(\d+(?:\.\d+)?%?)',
            r'NII.*?(\d+(?:\.\d+)?%?)',
            r'(\d+(?:\.\d+)?%?).*?NII'
        ]
        
        for pattern in nii_patterns:
            nii_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if nii_match:
                details['nii_split'] = nii_match.group(1)
                break
        
        # Retail allocation
        retail_patterns = [
            r'Retail[:\s]*(\d+(?:\.\d+)?%?)',
            r'Individual[:\s]*(\d+(?:\.\d+)?%?)',
            r'Retail.*?(\d+(?:\.\d+)?%?)',
            r'(\d+(?:\.\d+)?%?).*?Retail'
        ]
        
        for pattern in retail_patterns:
            retail_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if retail_match:
                details['retail_split'] = retail_match.group(1)
                break
        
        # Look for registrar information with multiple patterns
        registrar_patterns = [
            r'Registrar[:\s]*([^\n\r]+)',
            r'Registrar to the Issue[:\s]*([^\n\r]+)',
            r'Share Registrar[:\s]*([^\n\r]+)',
            r'Registrar.*?([^\n\r]+)'
        ]
        
        for pattern in registrar_patterns:
            registrar_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if registrar_match:
                details['registrar'] = registrar_match.group(1).strip()
                break
        
        # Look for objectives with multiple patterns
        objectives_patterns = [
            r'Objectives?[:\s]*([^\n\r]+)',
            r'Purpose[:\s]*([^\n\r]+)',
            r'Utilization[:\s]*([^\n\r]+)',
            r'Use of Proceeds[:\s]*([^\n\r]+)',
            r'Fund Utilization[:\s]*([^\n\r]+)'
        ]
        
        for pattern in objectives_patterns:
            objectives_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if objectives_match:
                details['objectives'] = objectives_match.group(1).strip()
                break
        
        # Look for promoter holdings with multiple patterns
        promoter_pre_patterns = [
            r'Promoter[^:]*pre[^:]*[:\s]*(\d+(?:\.\d+)?%?)',
            r'Promoter.*?before[^:]*[:\s]*(\d+(?:\.\d+)?%?)',
            r'Promoter.*?holding[^:]*[:\s]*(\d+(?:\.\d+)?%?)',
            r'(\d+(?:\.\d+)?%?).*?Promoter.*?pre'
        ]
        
        for pattern in promoter_pre_patterns:
            promoter_pre_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if promoter_pre_match:
                details['promoter_holding_pre'] = promoter_pre_match.group(1)
                break
        
        promoter_post_patterns = [
            r'Promoter[^:]*post[^:]*[:\s]*(\d+(?:\.\d+)?%?)',
            r'Promoter.*?after[^:]*[:\s]*(\d+(?:\.\d+)?%?)',
            r'Promoter.*?post.*?holding[^:]*[:\s]*(\d+(?:\.\d+)?%?)',
            r'(\d+(?:\.\d+)?%?).*?Promoter.*?post'
        ]
        
        for pattern in promoter_post_patterns:
            promoter_post_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if promoter_post_match:
                details['promoter_holding_post'] = promoter_post_match.group(1)
                break
        
        # NEW: Extract allotment date and refund date
        # Look for allotment date patterns
        allotment_patterns = [
            r'Allotment[^:]*[:\s]*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            r'Allotment[^:]*[:\s]*(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^\d]*\d{4})',
            r'Allotment[^:]*[:\s]*(\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2})',
            r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4}).*?Allotment',
            r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^\d]*\d{4}).*?Allotment'
        ]
        
        for pattern in allotment_patterns:
            allotment_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if allotment_match:
                allotment_date = self._parse_chittorgarh_date(allotment_match.group(1))
                if allotment_date:
                    details['allotment_date'] = allotment_date
                    logger.info(f"✅ Found allotment date: {allotment_date}")
                break
        
        # Look for refund date patterns
        refund_patterns = [
            r'Refund[^:]*[:\s]*(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})',
            r'Refund[^:]*[:\s]*(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^\d]*\d{4})',
            r'Refund[^:]*[:\s]*(\d{4}[\/\-]\d{1,2}[\/\-]\d{1,2})',
            r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4}).*?Refund',
            r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[^\d]*\d{4}).*?Refund'
        ]
        
        for pattern in refund_patterns:
            refund_match = re.search(pattern, allocation_text, re.IGNORECASE)
            if refund_match:
                refund_date = self._parse_chittorgarh_date(refund_match.group(1))
                if refund_date:
                    details['refund_date'] = refund_date
                    logger.info(f"✅ Found refund date: {refund_date}")
                break
        
        # Also look for these dates in table structures
        tables = soup.find_all('table')
        for table in tables:
            table_text = table.get_text()
            
            # Check for allotment date in table
            if 'allotment' in table_text.lower() and 'allotment_date' not in details:
                allotment_match = re.search(r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})', table_text)
                if allotment_match:
                    allotment_date = self._parse_chittorgarh_date(allotment_match.group(1))
                    if allotment_date:
                        details['allotment_date'] = allotment_date
            
            # Check for refund date in table
            if 'refund' in table_text.lower() and 'refund_date' not in details:
                refund_match = re.search(r'(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{4})', table_text)
                if refund_match:
                    refund_date = self._parse_chittorgarh_date(refund_match.group(1))
                    if refund_date:
                        details['refund_date'] = refund_date
        
        return details
