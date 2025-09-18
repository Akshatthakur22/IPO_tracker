import re
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from loguru import logger
from .base_scraper import BaseScraper
from config.settings import TARGET_WEBSITES

class ScreenerScraper(BaseScraper):
    """Scraper for Screener.in IPO data"""
    
    def __init__(self):
        super().__init__("Screener.in")
        self.base_url = TARGET_WEBSITES["screener"]["base_url"]
        self.ipo_page_url = TARGET_WEBSITES["screener"]["ipo_page"]
        
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of current IPOs from Screener.in"""
        logger.info("Scraping current IPO list from Screener.in")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from Screener.in")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Debug: Log the page content to understand structure
            logger.debug(f"Page content length: {len(content)}")
            
            # Look for IPO data in different possible structures
            ipo_list = self._extract_ipos_from_table(soup)
            if not ipo_list:
                ipo_list = self._extract_ipos_from_cards(soup)
            if not ipo_list:
                ipo_list = self._extract_ipos_from_list(soup)
            
            # If still no IPOs found, try to extract from any company links
            if not ipo_list:
                ipo_list = self._extract_ipos_from_links(soup)
            
            logger.info(f"Found {len(ipo_list)} IPOs from Screener.in")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping IPO list from Screener.in: {e}")
            return []
    
    def _extract_ipos_from_table(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from table structure"""
        ipo_list = []
        
        # Look for tables with class "data-table" (Screener.in specific)
        tables = soup.find_all('table', class_='data-table')
        logger.debug(f"Found {len(tables)} data tables on the page")
        
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skip header row
                cells = row.find_all(['td', 'th'])
                logger.debug(f"Row has {len(cells)} cells")
                
                if len(cells) >= 3:  # Need at least name, subscription period, listing date
                    ipo_data = self._extract_ipo_from_table_row(cells)
                    if ipo_data and ipo_data.get('ipo_name'):
                        ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_table_row(self, cells) -> Dict[str, Any]:
        """Extract IPO data from table row cells"""
        ipo_data = {}
        
        logger.debug(f"Processing row with {len(cells)} cells")
        
        if len(cells) >= 1:
            # First cell contains company name and exchange info
            name_cell = cells[0]
            name_link = name_cell.find('a', class_='font-weight-500')
            if name_link:
                ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_link))
                ipo_data['detail_url'] = self.base_url + name_link.get('href', '')
            
            # Extract exchange info from the same cell
            exchange_link = name_cell.find('a', href=re.compile(r'bseindia\.com|nseindia\.com', re.I))
            if exchange_link:
                exchange_text = self.clean_text(self.extract_text(exchange_link))
                if 'BSE' in exchange_text:
                    ipo_data['exchange'] = 'BSE'
                elif 'NSE' in exchange_text:
                    ipo_data['exchange'] = 'NSE'
        
        # Extract subscription period (2nd cell)
        if len(cells) >= 2:
            subscription_cell = cells[1]
            subscription_text = self.clean_text(self.extract_text(subscription_cell))
            if subscription_text and '-' in subscription_text:
                # Parse subscription dates
                dates = subscription_text.split('-')
                if len(dates) >= 2:
                    open_date = self._parse_screener_date(dates[0].strip())
                    close_date = self._parse_screener_date(dates[1].strip())
                    if open_date:
                        ipo_data['open_date'] = open_date
                    if close_date:
                        ipo_data['close_date'] = close_date
        
        # Extract listing date (3rd cell)
        if len(cells) >= 3:
            listing_cell = cells[2]
            listing_text = self.clean_text(self.extract_text(listing_cell))
            if listing_text:
                listing_date = self._parse_screener_date(listing_text)
                if listing_date:
                    ipo_data['listing_date'] = listing_date
        
        # Extract market cap (4th cell)
        if len(cells) >= 4:
            mcap_cell = cells[3]
            mcap_text = self.clean_text(self.extract_text(mcap_cell))
            if mcap_text:
                ipo_data['market_cap'] = self.extract_number(mcap_text)
        
        # Extract PE ratio (from the end of the row - usually around cell 25)
        if len(cells) >= 25:
            pe_cell = cells[24]  # Cell 25 (0-indexed)
            pe_text = self.clean_text(self.extract_text(pe_cell))
            logger.debug(f"PE cell text: '{pe_text}'")
            if pe_text and pe_text.replace('.', '').replace(',', '').isdigit():
                ipo_data['pe_ratio'] = self.extract_number(pe_text)
                logger.debug(f"Extracted PE ratio: {ipo_data['pe_ratio']}")
        
        # Extract ROCE (from the end of the row - usually around cell 26)
        if len(cells) >= 26:
            roce_cell = cells[25]  # Cell 26 (0-indexed)
            roce_text = self.clean_text(self.extract_text(roce_cell))
            logger.debug(f"ROCE cell text: '{roce_text}'")
            if roce_text and '%' in roce_text:
                # Remove % and convert to number
                roce_clean = roce_text.replace('%', '').strip()
                if roce_clean.replace('.', '').replace(',', '').isdigit():
                    ipo_data['roce'] = self.extract_number(roce_clean)
                    logger.debug(f"Extracted ROCE: {ipo_data['roce']}")
        
        # Extract EPS (not available in this table structure)
        # Extract Book Value (not available in this table structure)
        
        logger.debug(f"Extracted data: {ipo_data}")
        return ipo_data
    
    def _extract_ipos_from_cards(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from card-like structures"""
        ipo_list = []
        
        # Look for div containers that might be cards
        cards = soup.find_all('div', class_=re.compile(r'card|company|stock|ipo', re.I))
        logger.debug(f"Found {len(cards)} potential card elements")
        
        for card in cards:
            ipo_data = self._extract_ipo_from_card(card)
            if ipo_data and ipo_data.get('ipo_name'):
                ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_card(self, card) -> Dict[str, Any]:
        """Extract IPO data from card element"""
        ipo_data = {}
        
        # Look for company name in various elements
        name_selectors = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a', 'span', 'div']
        for selector in name_selectors:
            name_elem = card.find(selector, class_=re.compile(r'name|title|company', re.I))
            if name_elem:
                ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_elem))
                if selector == 'a':
                    ipo_data['detail_url'] = self.base_url + name_elem.get('href', '')
                break
        
        # Look for exchange information
        exchange_elem = card.find(['span', 'div'], class_=re.compile(r'exchange|bse|nse|sme', re.I))
        if exchange_elem:
            ipo_data['exchange'] = self.clean_text(self.extract_text(exchange_elem))
        
        # Look for IPO type
        type_elem = card.find(['span', 'div'], class_=re.compile(r'type|category|mainboard|sme|startup', re.I))
        if type_elem:
            ipo_data['ipo_type'] = self.clean_text(self.extract_text(type_elem))
        
        return ipo_data
    
    def _extract_ipos_from_list(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from list structures"""
        ipo_list = []
        
        # Look for list items
        list_items = soup.find_all(['li', 'div'], class_=re.compile(r'item|company|stock', re.I))
        logger.debug(f"Found {len(list_items)} potential list items")
        
        for item in list_items:
            ipo_data = self._extract_ipo_from_list_item(item)
            if ipo_data and ipo_data.get('ipo_name'):
                ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_list_item(self, item) -> Dict[str, Any]:
        """Extract IPO data from list item"""
        ipo_data = {}
        
        # Look for company name
        name_link = item.find('a')
        if name_link:
            ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_link))
            ipo_data['detail_url'] = self.base_url + name_link.get('href', '')
        else:
            name_elem = item.find(['span', 'div'], class_=re.compile(r'name|title', re.I))
            if name_elem:
                ipo_data['ipo_name'] = self.clean_text(self.extract_text(name_elem))
        
        return ipo_data
    
    def _extract_ipos_from_links(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract IPOs from any company links on the page"""
        ipo_list = []
        
        # Look for all links that might be company links
        links = soup.find_all('a', href=re.compile(r'/company/|/stock/|/ipo/', re.I))
        logger.debug(f"Found {len(links)} potential company links")
        
        for link in links:
            link_text = self.clean_text(self.extract_text(link))
            if link_text and len(link_text) > 2:  # Filter out very short text
                ipo_data = {
                    'ipo_name': link_text,
                    'detail_url': self.base_url + link.get('href', ''),
                    'data_source': 'Screener.in'
                }
                ipo_list.append(ipo_data)
        
        return ipo_list
    
    def get_ipo_details(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed information for a specific IPO from Screener.in"""
        # Handle both old and new data structures
        ipo_name = ipo_data.get('basic_info', {}).get('ipo_name', '') or ipo_data.get('ipo_name', '')
        logger.info(f"🔍 Getting Screener.in financial data for: {ipo_name}")
        
        # Check if we already have financial data from the IPO table
        financial_data = {}
        
        # Market cap
        market_cap = ipo_data.get('financial_metrics', {}).get('market_cap') or ipo_data.get('market_cap')
        if market_cap:
            financial_data['market_cap'] = market_cap
            logger.info(f"✅ Found market cap: {market_cap}")
        
        # PE ratio
        pe_ratio = ipo_data.get('financial_metrics', {}).get('pe_ratio') or ipo_data.get('pe_ratio')
        if pe_ratio:
            financial_data['pe_ratio'] = pe_ratio
            logger.info(f"✅ Found PE ratio: {pe_ratio}")
        
        # ROCE
        roce = ipo_data.get('financial_metrics', {}).get('roce') or ipo_data.get('roce')
        if roce:
            financial_data['roce'] = roce
            logger.info(f"✅ Found ROCE: {roce}")
        
        # EPS
        eps = ipo_data.get('financial_metrics', {}).get('eps') or ipo_data.get('eps')
        if eps:
            financial_data['eps'] = eps
            logger.info(f"✅ Found EPS: {eps}")
        
        # Book Value
        book_value = ipo_data.get('financial_metrics', {}).get('book_value') or ipo_data.get('book_value')
        if book_value:
            financial_data['book_value'] = book_value
            logger.info(f"✅ Found Book Value: {book_value}")
        
        # If we have financial data, return it immediately
        if financial_data:
            logger.info(f"✅ Using financial data already extracted from IPO table: {list(financial_data.keys())}")
            return financial_data
        
        # If no financial data in IPO table, try to get more details (but don't waste time)
        logger.info(f"⚠️ No financial data found in IPO table for {ipo_name}, skipping detailed search")
        return {}
    
    def _search_company_directly(self, company_name: str, max_attempts: int = 3) -> Dict[str, Any]:
        """Try to search for company directly on Screener.in with limited attempts"""
        try:
            # Try different search URL patterns (LIMITED)
            search_patterns = [
                f"{self.base_url}/search?q={company_name.replace(' ', '+')}",
                f"{self.base_url}/company/{company_name.replace(' ', '-').lower()}"
            ]
            
            for search_url in search_patterns[:max_attempts]:  # Limit attempts
                logger.debug(f"Trying search URL: {search_url}")
                content = self.get_page_content(search_url)
                
                if content and len(content) > 1000:  # Ensure we got meaningful content
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    # Check if this is a company page
                    if self._is_company_page(soup):
                        logger.info(f"Found company page at: {search_url}")
                        return self._extract_financial_info(soup)
                    
                    # Check if this is a search results page
                    company_links = soup.find_all('a', href=re.compile(r'/company/'))
                    if company_links:
                        # Try the first company link
                        first_company = company_links[0]
                        company_url = self.base_url + first_company.get('href', '')
                        company_content = self.get_page_content(company_url)
                        
                        if company_content:
                            company_soup = BeautifulSoup(company_content, 'html.parser')
                            if self._is_company_page(company_soup):
                                logger.info(f"Found company via search results: {company_url}")
                                return self._extract_financial_info(company_soup)
            
            return {}
            
        except Exception as e:
            logger.error(f"Error in direct search for {company_name}: {e}")
            return {}
    
    def _is_company_page(self, soup: BeautifulSoup) -> bool:
        """Check if the page is a company detail page"""
        # Look for indicators that this is a company page
        indicators = [
            soup.find('div', class_=re.compile(r'company.*info|stock.*info', re.I)),
            soup.find('h1', class_=re.compile(r'company.*name|stock.*name', re.I)),
            soup.find('div', class_=re.compile(r'financial.*metrics|key.*ratios', re.I)),
            soup.find('table', class_=re.compile(r'financial.*table|ratios.*table', re.I))
        ]
        return any(indicators)
    
    def _normalize_company_name(self, company_name: str) -> str:
        """Normalize company name by removing common suffixes and cleaning"""
        if not company_name:
            return company_name
        
        # Remove common company suffixes
        suffixes_to_remove = [
            ' Ltd', ' Limited', ' Pvt Ltd', ' Private Limited', ' Inc', ' Corporation',
            ' Corp', ' Company', ' Co', ' & Co', ' & Company', ' & Sons', ' & Brothers'
        ]
        
        normalized = company_name
        for suffix in suffixes_to_remove:
            if normalized.endswith(suffix):
                normalized = normalized[:-len(suffix)]
                break
        
        # Remove extra spaces and clean
        normalized = re.sub(r'\s+', ' ', normalized.strip())
        
        return normalized
    
    def _generate_company_variations(self, company_name: str) -> List[str]:
        """Generate common variations of company name for better matching"""
        variations = []
        
        if not company_name:
            return variations
        
        # Remove common words that might not be in Screener.in
        words_to_remove = ['IPO', 'Initial', 'Public', 'Offering', 'Company']
        base_name = company_name
        for word in words_to_remove:
            base_name = base_name.replace(word, '').strip()
        
        if base_name and base_name != company_name:
            variations.append(base_name)
        
        # Try with just the first word (often the main company name)
        words = company_name.split()
        if len(words) > 1:
            variations.append(words[0])
        
        # Try with first two words
        if len(words) > 2:
            variations.append(' '.join(words[:2]))
        
        # Try acronym version
        if len(words) > 1:
            acronym = ''.join(word[0].upper() for word in words if word)
            if len(acronym) > 1:
                variations.append(acronym)
        
        return variations
    
    def _find_company_from_main_page(self, ipo_name: str) -> Dict[str, Any]:
        """Find company from main page with improved matching"""
        try:
            main_page_url = self.base_url
            content = self.get_page_content(main_page_url)
            
            if not content:
                logger.error(f"Failed to get Screener.in main page content")
                return {}
            
            soup = BeautifulSoup(content, 'html.parser')
            
            # Look for company links on the main page
            company_links = soup.find_all('a', href=re.compile(r'/company/'))
            
            if not company_links:
                logger.warning(f"No company links found on Screener.in main page")
                return {}
            
            # Try to find a company with improved matching
            target_company = None
            best_match_score = 0
            
            for link in company_links:
                link_text = self.clean_text(self.extract_text(link))
                if not link_text:  # Skip empty links
                    continue
                    
                match_score = self._calculate_name_similarity(ipo_name, link_text)
                
                if match_score > best_match_score and match_score > 0.6:  # Lower threshold
                    best_match_score = match_score
                    target_company = link
            
            if not target_company:
                logger.warning(f"No similar company found on Screener.in main page for: {ipo_name}")
                return {}
            
            # Get the company detail page
            company_url = self.base_url + target_company.get('href', '')
            logger.info(f"Found similar company URL: {company_url} (match score: {best_match_score:.2f})")
            
            company_content = self.get_page_content(company_url)
            if not company_content:
                logger.error(f"Failed to get company detail page content from {company_url}")
                return {}
            
            company_soup = BeautifulSoup(company_content, 'html.parser')
            
            # Extract financial metrics
            financial_data = self._extract_financial_info(company_soup)
            
            logger.info(f"✅ Extracted financial data from Screener.in: {list(financial_data.keys())}")
            return financial_data
            
        except Exception as e:
            logger.error(f"Error finding company from main page for {ipo_name}: {e}")
            return {}
    
    def _calculate_name_similarity(self, ipo_name: str, company_name: str) -> float:
        """Calculate similarity score between IPO name and company name"""
        if not ipo_name or not company_name:
            return 0.0
        
        # Clean and normalize names
        ipo_clean = re.sub(r'[^\w\s]', '', ipo_name.lower())
        company_clean = re.sub(r'[^\w\s]', '', company_name.lower())
        
        # Split into words
        ipo_words = set(ipo_clean.split())
        company_words = set(company_clean.split())
        
        if not ipo_words or not company_words:
            return 0.0
        
        # Calculate Jaccard similarity
        intersection = len(ipo_words.intersection(company_words))
        union = len(ipo_words.union(company_words))
        
        if union == 0:
            return 0.0
        
        jaccard_similarity = intersection / union
        
        # Bonus for containment
        containment_bonus = 0.0
        if ipo_clean in company_clean or company_clean in ipo_clean:
            containment_bonus = 0.2
        
        # Bonus for exact word matches
        exact_word_bonus = 0.0
        if len(intersection) >= 2:
            exact_word_bonus = 0.1
        
        total_score = min(1.0, jaccard_similarity + containment_bonus + exact_word_bonus)
        
        return total_score
    
    # Old method removed - replaced with _calculate_name_similarity
    
    def _get_company_detail_url(self, company_url: str) -> str:
        """Convert company URL to proper detail URL"""
        # The URLs from the table are company URLs, we need to use them as-is
        # They should work for getting company details
        return company_url
    
    def _extract_basic_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract basic information"""
        data = {}
        
        # Company name
        name_elem = soup.find(['h1', 'h2', 'h3'], class_=re.compile(r'name|title|company', re.I))
        if name_elem:
            data['ipo_name'] = self.clean_text(self.extract_text(name_elem))
        
        # Exchange
        exchange_elem = soup.find(['span', 'div'], 
                                class_=re.compile(r'exchange|bse|nse|sme', re.I))
        if exchange_elem:
            data['exchange'] = self.clean_text(self.extract_text(exchange_elem))
        
        # IPO type
        type_elem = soup.find(['span', 'div'], 
                            class_=re.compile(r'type|category|mainboard|sme|startup', re.I))
        if type_elem:
            data['ipo_type'] = self.clean_text(self.extract_text(type_elem))
        
        return data
    
    def _parse_screener_date(self, date_text: str) -> str:
        """Parse Screener.in date format (e.g., '28th Aug', '4th Sep')"""
        if not date_text:
            return None
        
        try:
            # Remove ordinal indicators (th, st, nd, rd)
            date_text = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_text.strip())
            
            # Parse date like "28 Aug" or "4 Sep"
            from datetime import datetime
            current_year = datetime.now().year
            
            # Try to parse the date
            date_obj = datetime.strptime(f"{date_text} {current_year}", "%d %b %Y")
            
            # If the date is in the past, it might be next year
            if date_obj < datetime.now():
                date_obj = datetime.strptime(f"{date_text} {current_year + 1}", "%d %b %Y")
            
            return date_obj.strftime('%Y-%m-%d')
        except Exception as e:
            logger.debug(f"Could not parse date '{date_text}': {e}")
            return date_text  # Return original text if parsing fails
    
    def _extract_date_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract date information"""
        data = {}
        
        # Look for date patterns in the page
        date_patterns = {
            'open_date': [r'open.*date', r'issue.*open', r'subscription.*open'],
            'close_date': [r'close.*date', r'issue.*close', r'subscription.*close'],
            'listing_date': [r'listing.*date', r'list.*date'],
            'allotment_date': [r'allotment.*date', r'allot.*date'],
            'refund_date': [r'refund.*date', r'refund.*process']
        }
        
        page_text = soup.get_text()
        
        for field, patterns in date_patterns.items():
            for pattern in patterns:
                # Look for the pattern and extract nearby text
                matches = re.finditer(pattern, page_text, re.I)
                for match in matches:
                    # Extract text around the match
                    start = max(0, match.start() - 50)
                    end = min(len(page_text), match.end() + 50)
                    context = page_text[start:end]
                    
                    # Try to extract date from context
                    date = self.extract_date(context)
                    if date:
                        data[field] = date
                        break
                if field in data:
                    break
        
        return data
    
    def _extract_pricing_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract pricing information"""
        data = {}
        
        # Price band
        price_elem = soup.find(['span', 'div'], 
                             class_=re.compile(r'price.*band|price.*range', re.I))
        if price_elem:
            price_text = self.extract_text(price_elem)
            if '₹' in price_text and '-' in price_text:
                data['price_band'] = self.clean_text(price_text)
        
        # Lot size
        lot_elem = soup.find(['span', 'div'], 
                           class_=re.compile(r'lot.*size|minimum.*shares', re.I))
        if lot_elem:
            lot_text = self.extract_text(lot_elem)
            data['lot_size'] = self.extract_number(lot_text)
        
        # Issue size
        issue_elem = soup.find(['span', 'div'], 
                             class_=re.compile(r'issue.*size|total.*issue', re.I))
        if issue_elem:
            issue_text = self.extract_text(issue_elem)
            data['issue_size'] = self.extract_number(issue_text)
        
        return data
    
    def _extract_financial_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract financial metrics"""
        data = {}
        
        # Market cap
        market_cap_elem = soup.find(['span', 'div'], 
                                  class_=re.compile(r'market.*cap|mcap', re.I))
        if market_cap_elem:
            market_cap_text = self.extract_text(market_cap_elem)
            data['market_cap'] = self.extract_number(market_cap_text)
        
        # PE ratio
        pe_elem = soup.find(['span', 'div'], 
                          class_=re.compile(r'pe.*ratio|p/e', re.I))
        if pe_elem:
            pe_text = self.extract_text(pe_elem)
            data['pe_ratio'] = self.extract_number(pe_text)
        
        # ROCE
        roce_elem = soup.find(['span', 'div'], 
                            class_=re.compile(r'roce|return.*capital', re.I))
        if roce_elem:
            roce_text = self.extract_text(roce_elem)
            data['roce'] = self.extract_number(roce_text)
        
        # EPS
        eps_elem = soup.find(['span', 'div'], 
                           class_=re.compile(r'eps|earnings.*share', re.I))
        if eps_elem:
            eps_text = self.extract_text(eps_elem)
            data['eps'] = self.extract_number(eps_text)
        
        # Book value
        book_elem = soup.find(['span', 'div'], 
                            class_=re.compile(r'book.*value', re.I))
        if book_elem:
            book_text = self.extract_text(book_elem)
            data['book_value'] = self.extract_number(book_text)
        
        return data
    
    def _extract_allocation_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract allocation splits"""
        data = {}
        
        # QIB split
        qib_elem = soup.find(['span', 'div'], 
                           class_=re.compile(r'qib|qualified.*institutional', re.I))
        if qib_elem:
            qib_text = self.extract_text(qib_elem)
            data['qib_split'] = self.extract_percentage(qib_text)
        
        # NII split
        nii_elem = soup.find(['span', 'div'], 
                           class_=re.compile(r'nii|non.*institutional', re.I))
        if nii_elem:
            nii_text = self.extract_text(nii_elem)
            data['nii_split'] = self.extract_percentage(nii_text)
        
        # Retail split
        retail_elem = soup.find(['span', 'div'], 
                              class_=re.compile(r'retail|individual', re.I))
        if retail_elem:
            retail_text = self.extract_text(retail_elem)
            data['retail_split'] = self.extract_percentage(retail_text)
        
        return data
    
    def _extract_company_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract company details"""
        data = {}
        
        # Objectives
        obj_elem = soup.find(['div', 'p'], 
                           class_=re.compile(r'objectives|purpose|utilization', re.I))
        if obj_elem:
            data['objectives'] = self.clean_text(self.extract_text(obj_elem))
        
        # Registrar
        reg_elem = soup.find(['span', 'div'], 
                           class_=re.compile(r'registrar', re.I))
        if reg_elem:
            data['registrar'] = self.clean_text(self.extract_text(reg_elem))
        
        # Promoter holding
        promoter_elem = soup.find(['span', 'div'], 
                                class_=re.compile(r'promoter.*holding', re.I))
        if promoter_elem:
            promoter_text = self.extract_text(promoter_elem)
            data['promoter_holding_pre'] = self.extract_percentage(promoter_text)
        
        return data
    
    def _extract_investor_info(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract investor information"""
        data = {}
        
        # Anchor investors
        anchor_elem = soup.find(['div', 'ul'], 
                              class_=re.compile(r'anchor.*investor', re.I))
        if anchor_elem:
            anchor_list = anchor_elem.find_all(['li', 'span'])
            if anchor_list:
                data['anchor_investors'] = [self.clean_text(self.extract_text(item)) for item in anchor_list]
        
        # Peer comparison
        peer_elem = soup.find(['div', 'table'], 
                            class_=re.compile(r'peer.*comparison|competitor', re.I))
        if peer_elem:
            data['peer_comparison'] = self.clean_text(self.extract_text(peer_elem))
        
        # Past performance
        perf_elem = soup.find(['div', 'table'], 
                            class_=re.compile(r'past.*performance|historical', re.I))
        if perf_elem:
            data['past_performance'] = self.clean_text(self.extract_text(perf_elem))
        
        return data
