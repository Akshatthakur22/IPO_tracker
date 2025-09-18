#!/usr/bin/env python3
"""
NSE IPO Scraper
Scrapes upcoming IPO data from NSE website
"""

import re
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from loguru import logger
from .base_scraper import BaseScraper

class NSEScraper(BaseScraper):
    """Scraper for NSE IPO data"""
    
    def __init__(self):
        super().__init__("NSE")
        self.base_url = "https://www.nseindia.com"
        self.ipo_page_url = "https://www.nseindia.com/ipo"
        
    def get_upcoming_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of upcoming IPOs from NSE"""
        logger.info("Scraping upcoming IPO list from NSE")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from NSE")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Look for IPO tables or sections
            ipo_elements = self._extract_ipos_from_page(soup)
            ipo_list.extend(ipo_elements)
            
            logger.info(f"Found {len(ipo_list)} upcoming IPOs from NSE")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping upcoming IPO list from NSE: {e}")
            return []
    
    def _extract_ipos_from_page(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from the NSE IPO page"""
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
            else:
                ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_cell))
        
        if len(cells) >= 2:
            # Date information (usually second column)
            date_cell = cells[1]
            date_text = self.clean_text(self.extract_text(date_cell))
            if date_text:
                # Try to extract dates
                dates = self._extract_dates_from_text(date_text)
                ipo_data.update(dates)
        
        if len(cells) >= 3:
            # Additional information
            info_cell = cells[2]
            info_text = self.clean_text(self.extract_text(info_cell))
            if info_text:
                ipo_data['additional_info'] = info_text
        
        # Set exchange to NSE
        ipo_data['exchange'] = 'NSE'
        
        # Infer IPO type
        if ipo_data.get('ipo_name'):
            ipo_data['ipo_type'] = self._infer_ipo_type(ipo_data['ipo_name'])
        
        return ipo_data
    
    def _extract_ipo_from_card(self, card) -> Dict[str, Any]:
        """Extract IPO data from card element"""
        ipo_data = {}
        
        # Look for company name
        name_elem = card.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a'])
        if name_elem:
            ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_elem))
        
        # Look for dates
        card_text = card.get_text()
        dates = self._extract_dates_from_text(card_text)
        ipo_data.update(dates)
        
        # Set exchange to NSE
        ipo_data['exchange'] = 'NSE'
        
        # Infer IPO type
        if ipo_data.get('ipo_name'):
            ipo_data['ipo_type'] = self._infer_ipo_type(ipo_data['ipo_name'])
        
        return ipo_data
    
    def _extract_dates_from_text(self, text: str) -> Dict[str, Any]:
        """Extract dates from text"""
        dates = {}
        
        # Look for date patterns
        date_patterns = [
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{4})',  # DD/MM/YYYY or DD-MM-YYYY
            r'(\d{1,2}\s+[A-Za-z]+\s+\d{4})',  # DD Month YYYY
            r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',  # YYYY/MM/DD or YYYY-MM-DD
        ]
        
        found_dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text)
            found_dates.extend(matches)
        
        # Try to assign dates to open, close, listing
        if len(found_dates) >= 1:
            dates['open_date'] = self._parse_nse_date(found_dates[0])
        if len(found_dates) >= 2:
            dates['close_date'] = self._parse_nse_date(found_dates[1])
        if len(found_dates) >= 3:
            dates['listing_date'] = self._parse_nse_date(found_dates[2])
        
        return dates
    
    def _parse_nse_date(self, date_text: str) -> str:
        """Parse NSE date format"""
        if not date_text:
            return None
        
        try:
            from datetime import datetime
            
            # Clean the date text
            date_text = date_text.strip()
            
            # Try different date formats
            date_formats = [
                '%d/%m/%Y',      # DD/MM/YYYY
                '%d-%m-%Y',      # DD-MM-YYYY
                '%Y/%m/%d',      # YYYY/MM/DD
                '%Y-%m-%d',      # YYYY-MM-DD
                '%d %b %Y',      # DD Month YYYY
                '%d %B %Y',      # DD Month YYYY
            ]
            
            for fmt in date_formats:
                try:
                    date_obj = datetime.strptime(date_text, fmt)
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
            
            return None
        except Exception as e:
            logger.debug(f"Could not parse NSE date '{date_text}': {e}")
            return None
    
    def _infer_ipo_type(self, company_name: str) -> str:
        """Infer IPO type from company name"""
        name_lower = company_name.lower()
        
        # Known SME companies
        sme_keywords = ['sme', 'small', 'startup', 'engineering', 'metals', 'chemicals', 'fashion', 'plast']
        if any(keyword in name_lower for keyword in sme_keywords):
            return 'SME'
        
        # Default to Mainboard for NSE
        return 'Mainboard'
    
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of current IPOs from NSE (not implemented for upcoming focus)"""
        logger.info("NSE current IPO scraping not implemented - focusing on upcoming IPOs")
        return []
    
    def get_ipo_details(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed information for a specific IPO from NSE (not implemented)"""
        logger.info("NSE IPO details scraping not implemented")
        return {}
