#!/usr/bin/env python3
"""
MoneyControl IPO Scraper using Selenium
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

class MoneyControlScraper(BaseScraper):
    """Scraper for MoneyControl.com IPO data"""
    
    def __init__(self):
        super().__init__("MoneyControl")
        self.base_url = "https://www.moneycontrol.com"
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
        """Get current IPO list from MoneyControl"""
        logger.info("🔍 Scraping current IPOs from MoneyControl...")
        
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
                    EC.presence_of_element_located((By.CLASS_NAME, "OpenIpoSec_web_ipoInfoCardHolder__zdtC5"))
                )
            except TimeoutException:
                logger.warning("⏰ Timeout waiting for page to load")
            
            # Get the page source after JavaScript has rendered
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Save the rendered HTML for debugging
            with open('moneycontrol_rendered.html', 'w', encoding='utf-8') as f:
                f.write(page_source)
            logger.info("💾 Saved rendered HTML to moneycontrol_rendered.html")
            
            # Extract IPOs from the rendered page
            ipos = self._extract_ipos_from_rendered_page(soup)
            
            logger.info(f"✅ Found {len(ipos)} IPOs from MoneyControl")
            return ipos
            
        except Exception as e:
            logger.error(f"❌ Error scraping MoneyControl: {e}")
            return []
        finally:
            self._cleanup_driver()
    
    def _extract_ipos_from_rendered_page(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPO data from the rendered page"""
        ipos = []
        
        # Look for IPO cards in the rendered content
        # Based on the debug output, MoneyControl uses specific CSS classes
        
        # Method 1: Look for IPO info card holders
        ipo_cards = soup.find_all('div', class_=re.compile(r'OpenIpoSec_web_ipoInfoCardHolder'))
        for card in ipo_cards:
            ipo_data = self._extract_ipo_from_card(card)
            if ipo_data:
                ipos.append(ipo_data)
        
        # Method 2: Look for IPO gray cards
        ipo_gray_cards = soup.find_all('a', class_=re.compile(r'OpenIpoSec_web_ipoGrayCard'))
        for card in ipo_gray_cards:
            ipo_data = self._extract_ipo_from_gray_card(card)
            if ipo_data:
                ipos.append(ipo_data)
        
        # Method 3: Look for IPO links
        ipo_links = soup.find_all('a', href=re.compile(r'ipodetail'))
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
    
    def _extract_ipo_from_card(self, card) -> Optional[Dict[str, Any]]:
        """Extract IPO data from a card element"""
        try:
            # Look for company name
            title_elem = card.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            if not title_elem:
                return None
            
            company_name = title_elem.get_text(strip=True)
            if not company_name or len(company_name) < 3:
                return None
            
            # Look for description
            desc_elem = card.find('p', class_=re.compile(r'description'))
            description = desc_elem.get_text(strip=True) if desc_elem else ""
            
            # Extract dates from description
            dates = re.findall(r'\d{4}-\d{2}-\d{2}', description)
            open_date = dates[0] if len(dates) >= 1 else ""
            close_date = dates[1] if len(dates) >= 2 else ""
            
            # Extract price band from description
            price_match = re.search(r'price band is set at ([\d\s\-\.]+)', description, re.IGNORECASE)
            price_band = price_match.group(1).strip() if price_match else ""
            
            return {
                'ipo_name': company_name,
                'open_date': open_date,
                'close_date': close_date,
                'price_band': price_band,
                'data_source': 'MoneyControl'
            }
            
        except Exception as e:
            logger.error(f"Error extracting IPO from card: {e}")
            return None
    
    def _extract_ipo_from_gray_card(self, card) -> Optional[Dict[str, Any]]:
        """Extract IPO data from a gray card element"""
        try:
            # Look for company name
            title_elem = card.find('span', class_=re.compile(r'cardTitle'))
            if not title_elem:
                return None
            
            company_name = title_elem.get_text(strip=True)
            if not company_name or len(company_name) < 3:
                return None
            
            # Look for description
            desc_elem = card.find('p', class_=re.compile(r'description'))
            description = desc_elem.get_text(strip=True) if desc_elem else ""
            
            # Extract dates from description
            dates = re.findall(r'\d{4}-\d{2}-\d{2}', description)
            open_date = dates[0] if len(dates) >= 1 else ""
            close_date = dates[1] if len(dates) >= 2 else ""
            
            # Extract price band from description
            price_match = re.search(r'price band is set at ([\d\s\-\.]+)', description, re.IGNORECASE)
            price_band = price_match.group(1).strip() if price_match else ""
            
            # Get detail URL
            detail_url = card.get('href')
            
            return {
                'ipo_name': company_name,
                'open_date': open_date,
                'close_date': close_date,
                'price_band': price_band,
                'detail_url': detail_url,
                'data_source': 'MoneyControl'
            }
            
        except Exception as e:
            logger.error(f"Error extracting IPO from gray card: {e}")
            return None
    
    def _extract_ipo_from_link(self, link) -> Optional[Dict[str, Any]]:
        """Extract IPO data from a link element"""
        try:
            company_name = link.get_text(strip=True)
            if not company_name or len(company_name) < 3:
                return None
            
            # Check if this looks like an IPO link
            href = link.get('href', '')
            if not re.search(r'ipodetail', href, re.IGNORECASE):
                return None
            
            return {
                'ipo_name': company_name,
                'detail_url': href if href.startswith('http') else f"{self.base_url}{href}",
                'data_source': 'MoneyControl'
            }
            
        except Exception as e:
            logger.error(f"Error extracting IPO from link: {e}")
            return None
    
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
        
        # Look for investor information with improved patterns
        page_text = soup.get_text()
        
        # Anchor investors with multiple patterns
        anchor_patterns = [
            r'Anchor Investors?[:\s]*([^\n\r]+)',
            r'Anchor.*?Investors?[:\s]*([^\n\r]+)',
            r'Anchor[^:]*[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?Anchor.*?Investors?'
        ]
        
        for pattern in anchor_patterns:
            anchor_match = re.search(pattern, page_text, re.IGNORECASE)
            if anchor_match:
                details['anchor_investors'] = anchor_match.group(1).strip()
                break
        
        # Peer comparison with multiple patterns
        peer_patterns = [
            r'Peer Comparison[:\s]*([^\n\r]+)',
            r'Peer.*?Analysis[:\s]*([^\n\r]+)',
            r'Competitor[^:]*[:\s]*([^\n\r]+)',
            r'Industry.*?Peer[^:]*[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?Peer.*?Comparison',
            r'([^\n\r]+).*?Competitor'
        ]
        
        for pattern in peer_patterns:
            peer_match = re.search(pattern, page_text, re.IGNORECASE)
            if peer_match:
                details['peer_comparison'] = peer_match.group(1).strip()
                logger.info(f"✅ Found peer comparison: {peer_match.group(1).strip()}")
                break
        
        # Past performance with multiple patterns
        performance_patterns = [
            r'Past Performance[:\s]*([^\n\r]+)',
            r'Historical.*?Performance[:\s]*([^\n\r]+)',
            r'Performance.*?History[:\s]*([^\n\r]+)',
            r'Track Record[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?Past.*?Performance',
            r'([^\n\r]+).*?Historical.*?Performance'
        ]
        
        for pattern in performance_patterns:
            performance_match = re.search(pattern, page_text, re.IGNORECASE)
            if performance_match:
                details['past_performance'] = performance_match.group(1).strip()
                logger.info(f"✅ Found past performance: {performance_match.group(1).strip()}")
                break
        
        # Also look for these in table structures
        tables = soup.find_all('table')
        for table in tables:
            table_text = table.get_text()
            table_headers = [th.get_text().lower() for th in table.find_all(['th', 'td']) if th.get_text().strip()]
            
            # Check for peer comparison in table
            if 'peer' in table_text.lower() and 'peer_comparison' not in details:
                # Look for table rows that might contain peer data
                rows = table.find_all('tr')
                peer_data = []
                for row in rows[1:]:  # Skip header
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        cell_text = ' '.join([cell.get_text().strip() for cell in cells])
                        if cell_text and len(cell_text) > 10:
                            peer_data.append(cell_text)
                
                if peer_data:
                    details['peer_comparison'] = ' | '.join(peer_data[:3])  # Limit to first 3 entries
            
            # Check for past performance in table
            if 'performance' in table_text.lower() and 'past_performance' not in details:
                # Look for performance metrics in table
                rows = table.find_all('tr')
                perf_data = []
                for row in rows[1:]:  # Skip header
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        cell_text = ' '.join([cell.get_text().strip() for cell in cells])
                        if cell_text and len(cell_text) > 10:
                            perf_data.append(cell_text)
                
                if perf_data:
                    details['past_performance'] = ' | '.join(perf_data[:3])  # Limit to first 3 entries
        
        # Look for financial metrics with improved patterns
        # Market cap
        market_cap_patterns = [
            r'Market Cap[:\s]*([^\n\r]+)',
            r'Market.*?Capitalization[:\s]*([^\n\r]+)',
            r'MCap[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?Market.*?Cap'
        ]
        
        for pattern in market_cap_patterns:
            market_cap_match = re.search(pattern, page_text, re.IGNORECASE)
            if market_cap_match:
                details['market_cap'] = market_cap_match.group(1).strip()
                break
        
        # PE ratio
        pe_patterns = [
            r'P/E Ratio[:\s]*([^\n\r]+)',
            r'PE Ratio[:\s]*([^\n\r]+)',
            r'Price.*?Earnings[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?P/E.*?Ratio'
        ]
        
        for pattern in pe_patterns:
            pe_match = re.search(pattern, page_text, re.IGNORECASE)
            if pe_match:
                details['pe_ratio'] = pe_match.group(1).strip()
                break
        
        # ROCE
        roce_patterns = [
            r'ROCE[:\s]*([^\n\r]+)',
            r'Return.*?Capital[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?ROCE'
        ]
        
        for pattern in roce_patterns:
            roce_match = re.search(pattern, page_text, re.IGNORECASE)
            if roce_match:
                details['roce'] = roce_match.group(1).strip()
                break
        
        # EPS
        eps_patterns = [
            r'EPS[:\s]*([^\n\r]+)',
            r'Earnings.*?Share[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?EPS'
        ]
        
        for pattern in eps_patterns:
            eps_match = re.search(pattern, page_text, re.IGNORECASE)
            if eps_match:
                details['eps'] = eps_match.group(1).strip()
                break
        
        # Book value
        book_value_patterns = [
            r'Book Value[:\s]*([^\n\r]+)',
            r'Book.*?Value[:\s]*([^\n\r]+)',
            r'([^\n\r]+).*?Book.*?Value'
        ]
        
        for pattern in book_value_patterns:
            book_value_match = re.search(pattern, page_text, re.IGNORECASE)
            if book_value_match:
                details['book_value'] = book_value_match.group(1).strip()
                break
        
        return details
