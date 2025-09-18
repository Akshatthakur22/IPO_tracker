import re
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from loguru import logger
from .base_scraper import BaseScraper
from config.settings import TARGET_WEBSITES

class AngelOneScraper(BaseScraper):
    """Scraper for Angel One IPO data"""
    
    def __init__(self):
        super().__init__("Angel One")
        self.base_url = "https://www.angelone.in"
        self.ipo_page_url = "https://www.angelone.in/ipo"
        
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of current IPOs from Angel One"""
        logger.info("Scraping current IPO list from Angel One")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from Angel One")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Look for IPO data in different possible structures
            ipo_list = self._extract_ipos_from_cards(soup)
            if not ipo_list:
                ipo_list = self._extract_ipos_from_table(soup)
            
            logger.info(f"Found {len(ipo_list)} IPOs from Angel One")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping IPO list from Angel One: {e}")
            return []
    
    def _extract_ipos_from_cards(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from card-like structures"""
        ipo_list = []
        
        # Look for IPO cards
        cards = soup.find_all('div', class_=re.compile(r'ipo.*card|card.*ipo|company.*card', re.I))
        logger.debug(f"Found {len(cards)} potential IPO cards")
        
        for card in cards:
            ipo_data = self._extract_ipo_from_card(card)
            if ipo_data and ipo_data.get('ipo_name'):
                ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_card(self, card) -> Dict[str, Any]:
        """Extract IPO data from card element"""
        ipo_data = {}
        
        # Company name
        name_elem = card.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a', 'span'], 
                             class_=re.compile(r'name|title|company', re.I))
        if name_elem:
            ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_elem))
        
        # Exchange
        exchange_elem = card.find(['span', 'div'], class_=re.compile(r'exchange|bse|nse|sme', re.I))
        if exchange_elem:
            exchange_text = self.clean_text(self.extract_text(exchange_elem))
            if 'BSE' in exchange_text:
                ipo_data['exchange'] = 'BSE'
            elif 'NSE' in exchange_text:
                ipo_data['exchange'] = 'NSE'
        
        # IPO type
        type_elem = card.find(['span', 'div'], class_=re.compile(r'type|category|mainboard|sme|startup', re.I))
        if type_elem:
            ipo_data['ipo_type'] = self.clean_text(self.extract_text(type_elem))
        
        # Price band
        price_elem = card.find(['span', 'div'], class_=re.compile(r'price.*band|price.*range', re.I))
        if price_elem:
            price_text = self.extract_text(price_elem)
            if '₹' in price_text and '-' in price_text:
                ipo_data['price_band'] = self.clean_text(price_text)
        
        # Issue size
        issue_elem = card.find(['span', 'div'], class_=re.compile(r'issue.*size|total.*issue', re.I))
        if issue_elem:
            issue_text = self.extract_text(issue_elem)
            ipo_data['issue_size'] = self.extract_number(issue_text)
        
        return ipo_data
    
    def _extract_ipos_from_table(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from table structure"""
        ipo_list = []
        
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skip header
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    ipo_data = self._extract_ipo_from_table_row(cells)
                    if ipo_data and ipo_data.get('ipo_name'):
                        ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_table_row(self, cells) -> Dict[str, Any]:
        """Extract IPO data from table row cells"""
        ipo_data = {}
        
        if len(cells) >= 1:
            name_cell = cells[0]
            name_link = name_cell.find('a')
            if name_link:
                ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_link))
                ipo_data['detail_url'] = self.base_url + name_link.get('href', '')
        
        # Extract other fields based on cell position
        if len(cells) >= 2:
            price_cell = cells[1]
            price_text = self.clean_text(self.extract_text(price_cell))
            if '₹' in price_text and '-' in price_text:
                ipo_data['price_band'] = price_text
        
        if len(cells) >= 3:
            size_cell = cells[2]
            size_text = self.clean_text(self.extract_text(size_cell))
            ipo_data['issue_size'] = self.extract_number(size_text)
        
        return ipo_data
    
    def get_ipo_details(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed information for a specific IPO from Angel One"""
        # Handle both old and new data structures
        ipo_name = ipo_data.get('basic_info', {}).get('ipo_name', '') or ipo_data.get('ipo_name', '')
        logger.info(f"🔍 Getting Angel One details for: {ipo_name}")
        
        try:
            # Try to find the IPO on Angel One's IPO page
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                return {}
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Look for the specific IPO
            ipo_details = self._find_ipo_details(soup, ipo_name)
            if ipo_details:
                logger.info(f"✅ Found Angel One details for: {ipo_name}")
                return ipo_details
            
            logger.warning(f"⚠️ No Angel One data found for: {ipo_name}")
            return {}
            
        except Exception as e:
            logger.error(f"Error getting Angel One details for {ipo_name}: {e}")
            return {}
    
    def _find_ipo_details(self, soup: BeautifulSoup, ipo_name: str) -> Dict[str, Any]:
        """Find specific IPO details on the page"""
        details = {}
        
        # Look for IPO cards/sections
        ipo_sections = soup.find_all(['div', 'section'], class_=re.compile(r'ipo.*section|company.*section', re.I))
        
        for section in ipo_sections:
            section_text = self.extract_text(section)
            if ipo_name.lower() in section_text.lower():
                # Extract financial metrics
                financial_data = self._extract_financial_metrics(section)
                details.update(financial_data)
                
                # Extract other details
                other_data = self._extract_other_details(section)
                details.update(other_data)
                
                break
        
        return details
    
    def _extract_financial_metrics(self, section) -> Dict[str, Any]:
        """Extract financial metrics from section"""
        data = {}
        
        # Market cap
        mcap_elem = section.find(['span', 'div'], class_=re.compile(r'market.*cap|mcap', re.I))
        if mcap_elem:
            mcap_text = self.extract_text(mcap_elem)
            data['market_cap'] = self.extract_number(mcap_text)
        
        # PE ratio
        pe_elem = section.find(['span', 'div'], class_=re.compile(r'pe.*ratio|p/e', re.I))
        if pe_elem:
            pe_text = self.extract_text(pe_elem)
            data['pe_ratio'] = self.extract_number(pe_text)
        
        # ROCE
        roce_elem = section.find(['span', 'div'], class_=re.compile(r'roce|return.*capital', re.I))
        if roce_elem:
            roce_text = self.extract_text(roce_elem)
            data['roce'] = self.extract_number(roce_text)
        
        # EPS
        eps_elem = section.find(['span', 'div'], class_=re.compile(r'eps|earnings.*share', re.I))
        if eps_elem:
            eps_text = self.extract_text(eps_elem)
            data['eps'] = self.extract_number(eps_text)
        
        # Book value
        book_elem = section.find(['span', 'div'], class_=re.compile(r'book.*value', re.I))
        if book_elem:
            book_text = self.extract_text(book_elem)
            data['book_value'] = self.extract_number(book_text)
        
        return data
    
    def _extract_other_details(self, section) -> Dict[str, Any]:
        """Extract other details from section"""
        data = {}
        
        # Promoter holding post
        promoter_elem = section.find(['span', 'div'], class_=re.compile(r'promoter.*post|post.*holding', re.I))
        if promoter_elem:
            promoter_text = self.extract_text(promoter_elem)
            data['promoter_holding_post'] = self.extract_percentage(promoter_text)
        
        # Peer comparison
        peer_elem = section.find(['span', 'div'], class_=re.compile(r'peer.*comparison|competitor', re.I))
        if peer_elem:
            peer_text = self.extract_text(peer_elem)
            data['peer_comparison'] = self.clean_text(peer_text)
        
        return data
