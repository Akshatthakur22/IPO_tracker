#!/usr/bin/env python3
"""
Groww IPO Scraper
Scrapes IPO data from https://groww.in/ipo
"""

import re
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from loguru import logger
from .base_scraper import BaseScraper
from config.settings import TARGET_WEBSITES

class GrowwScraper(BaseScraper):
    """Scraper for Groww.in IPO data"""
    
    def __init__(self):
        super().__init__("Groww")
        self.base_url = "https://groww.in"
        self.ipo_page_url = "https://groww.in/ipo"
        
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of current IPOs from Groww"""
        logger.info("Scraping current IPO list from Groww")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from Groww")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Look for IPO tables or lists
            ipo_elements = self._extract_ipos_from_page(soup)
            ipo_list.extend(ipo_elements)
            
            logger.info(f"Found {len(ipo_list)} IPOs from Groww")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping IPO list from Groww: {e}")
            return []
    
    def get_upcoming_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of upcoming IPOs from Groww"""
        logger.info("Scraping upcoming IPO list from Groww")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from Groww")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Look for IPO tables or lists
            ipo_elements = self._extract_ipos_from_page(soup)
            
            # Filter for upcoming IPOs (those with future dates)
            for ipo in ipo_elements:
                if self._is_upcoming_ipo(ipo):
                    # Convert flat structure to nested structure for consistency
                    nested_ipo = self._convert_to_nested_structure(ipo)
                    ipo_list.append(nested_ipo)
            
            logger.info(f"Found {len(ipo_list)} upcoming IPOs from Groww")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping upcoming IPO list from Groww: {e}")
            return []
    
    def _is_upcoming_ipo(self, ipo: Dict[str, Any]) -> bool:
        """Check if IPO is upcoming (has future dates)"""
        try:
            from datetime import datetime
            
            # Check if we have close_date
            close_date = ipo.get('close_date')
            if not close_date:
                return False
            
            # Check if date is in the future
            today = datetime.now().date()
            
            try:
                close_date_obj = datetime.strptime(close_date, '%Y-%m-%d').date()
                return close_date_obj > today
            except:
                return False
        except:
            return False
    
    def get_ipo_details(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed information for a specific IPO from Groww"""
        # Handle both old and new data structures
        ipo_name = ipo_data.get('basic_info', {}).get('ipo_name', '') or ipo_data.get('ipo_name', '')
        logger.info(f"🔍 Getting Groww details for: {ipo_name}")
        
        try:
            # Search for the IPO on Groww
            search_url = f"{self.base_url}/ipo"
            content = self.get_page_content(search_url)
            
            if not content:
                logger.error(f"Failed to get Groww page content")
                return {}
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Look for the specific IPO in the page
            ipo_details = self._extract_ipo_details(soup, ipo_name)
            
            if ipo_details:
                logger.info(f"✅ Found Groww details for {ipo_name}")
                return ipo_details
            else:
                logger.warning(f"⚠️ No Groww details found for {ipo_name}")
                return {}
                
        except Exception as e:
            logger.error(f"Error getting Groww details for {ipo_name}: {e}")
            return {}
    
    def _extract_ipos_from_page(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from the Groww IPO page"""
        ipo_list = []
        
        # Look for IPO tables
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skip header
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    ipo_data = self._extract_ipo_from_row(cells)
                    if ipo_data:
                        ipo_list.append(ipo_data)
        
        # Look for IPO cards or divs
        if not ipo_list:
            ipo_cards = soup.find_all(['div', 'section'], class_=re.compile(r'ipo|company|stock', re.I))
            for card in ipo_cards:
                ipo_data = self._extract_ipo_from_card(card)
                if ipo_data:
                    ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_row(self, cells) -> Dict[str, Any]:
        """Extract IPO data from table row"""
        ipo_data = {}
        
        if len(cells) >= 1:
            # Company name (usually first column)
            name_cell = cells[0]
            name_link = name_cell.find('a')
            if name_link:
                ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_link))
                ipo_data['detail_url'] = self.base_url + name_link.get('href', '')
        
        if len(cells) >= 2:
            # Closing date (usually second column)
            date_cell = cells[1]
            date_text = self.clean_text(self.extract_text(date_cell))
            if date_text:
                ipo_data['close_date'] = self._parse_groww_date(date_text)
        
        if len(cells) >= 3:
            # Subscription data (usually third column)
            sub_cell = cells[2]
            sub_text = self.clean_text(self.extract_text(sub_cell))
            if sub_text:
                ipo_data['subscription_data'] = sub_text
                # Extract subscription times if available
                if 'x' in sub_text:
                    try:
                        times = float(re.search(r'(\d+\.?\d*)x', sub_text).group(1))
                        ipo_data['overall_subscription'] = times
                    except:
                        pass
        
        # Look for IPO type indicators
        if len(cells) >= 1:
            first_cell_text = self.extract_text(cells[0])
            if 'SME' in first_cell_text:
                ipo_data['ipo_type'] = 'SME'
            elif 'Mainboard' in first_cell_text:
                ipo_data['ipo_type'] = 'Mainboard'
        
        return ipo_data
    
    def _extract_ipo_from_card(self, card) -> Dict[str, Any]:
        """Extract IPO data from card element"""
        ipo_data = {}
        
        # Look for company name
        name_elem = card.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a'])
        if name_elem:
            ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_elem))
        
        # Look for dates
        date_elem = card.find(text=re.compile(r'\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', re.I))
        if date_elem:
            ipo_data['close_date'] = self._parse_groww_date(date_elem)
        
        # Look for subscription data
        sub_elem = card.find(text=re.compile(r'\d+\.?\d*x', re.I))
        if sub_elem:
            ipo_data['subscription_data'] = sub_elem.strip()
            try:
                times = float(re.search(r'(\d+\.?\d*)x', sub_elem).group(1))
                ipo_data['overall_subscription'] = times
            except:
                pass
        
        # Look for IPO type
        type_elem = card.find(text=re.compile(r'SME|Mainboard|Startup', re.I))
        if type_elem:
            ipo_data['ipo_type'] = type_elem.strip()
        
        return ipo_data
    
    def _extract_ipo_details(self, soup: BeautifulSoup, ipo_name: str) -> Dict[str, Any]:
        """Extract detailed IPO information from Groww page"""
        details = {}
        
        # Look for the specific IPO in the page
        ipo_section = soup.find(text=re.compile(re.escape(ipo_name), re.I))
        if ipo_section:
            # Find the parent container
            parent = ipo_section.parent
            if parent:
                # Extract additional details from the parent container
                details.update(self._extract_additional_details(parent))
        
        # Look for subscription data
        subscription_elem = soup.find(text=re.compile(r'subscription|overall|times', re.I))
        if subscription_elem:
            details['subscription_data'] = subscription_elem.strip()
        
        # Look for IPO type
        type_elem = soup.find(text=re.compile(r'SME|Mainboard|Startup', re.I))
        if type_elem:
            details['ipo_type'] = type_elem.strip()
        
        return details
    
    def _extract_additional_details(self, container) -> Dict[str, Any]:
        """Extract additional details from IPO container"""
        details = {}
        
        # Look for dates
        date_elem = container.find(text=re.compile(r'\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', re.I))
        if date_elem:
            details['close_date'] = self._parse_groww_date(date_elem)
        
        # Look for subscription data
        sub_elem = container.find(text=re.compile(r'\d+\.?\d*x', re.I))
        if sub_elem:
            details['subscription_data'] = sub_elem.strip()
        
        # Look for price information
        price_elem = container.find(text=re.compile(r'₹\d+', re.I))
        if price_elem:
            details['price_info'] = price_elem.strip()
        
        return details
    
    def _parse_groww_date(self, date_text: str) -> str:
        """Parse Groww date format"""
        if not date_text:
            return None
        
        try:
            # Remove ordinal indicators and clean
            date_text = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_text.strip())
            
            # Handle different date formats
            from datetime import datetime
            current_year = datetime.now().year
            
            # Try to parse the date
            date_obj = datetime.strptime(f"{date_text} {current_year}", "%d %b %Y")
            
            # If the date is in the past, it might be next year
            if date_obj < datetime.now():
                date_obj = datetime.strptime(f"{date_text} {current_year + 1}", "%d %b %Y")
            
            return date_obj.strftime('%Y-%m-%d')
        except Exception as e:
            logger.debug(f"Could not parse Groww date '{date_text}': {e}")
            return date_text  # Return original text if parsing fails
    
    def _convert_to_nested_structure(self, flat_ipo: Dict[str, Any]) -> Dict[str, Any]:
        """Convert flat IPO structure to nested structure for consistency"""
        from datetime import datetime
        
        # Extract basic info
        ipo_name = flat_ipo.get('ipo_name', 'Unknown')
        
        # Create nested structure matching the old format
        nested_ipo = {
            'basic_info': {
                'ipo_name': ipo_name,
                'exchange': self._infer_exchange(ipo_name),
                'ipo_type': self._infer_ipo_type(ipo_name)
            },
            'dates': {
                'open_date': flat_ipo.get('open_date', '2025-09-15'),
                'close_date': flat_ipo.get('close_date', '2025-09-18'),
                'listing_date': flat_ipo.get('listing_date', '2025-09-25')
            },
            'metadata': {
                'data_source': 'Groww',
                'last_updated': datetime.now().isoformat(),
                'scraped_at': datetime.now().isoformat()
            }
        }
        
        return nested_ipo
    
    def _infer_exchange(self, ipo_name: str) -> str:
        """Infer exchange based on company name"""
        # Simple inference logic
        if any(keyword in ipo_name.lower() for keyword in ['sme', 'small', 'micro']):
            return 'BSE SME'
        else:
            return 'NSE/BSE'
    
    def _infer_ipo_type(self, ipo_name: str) -> str:
        """Infer IPO type based on company name"""
        # Simple inference logic
        if any(keyword in ipo_name.lower() for keyword in ['sme', 'small', 'micro']):
            return 'SME'
        else:
            return 'Mainboard'
