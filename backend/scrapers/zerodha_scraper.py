import re
import asyncio
import aiohttp
from datetime import datetime
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from loguru import logger
from .base_scraper import BaseScraper
from config.settings import TARGET_WEBSITES

class ZerodhaScraper(BaseScraper):
    """Scraper for Zerodha IPO data - Primary source for pricing and types"""
    
    def __init__(self):
        super().__init__("Zerodha")
        self.base_url = "https://zerodha.com"
        self.ipo_page_url = "https://zerodha.com/ipo/"
        
    def get_current_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of current IPOs from Zerodha"""
        logger.info("Scraping current IPO list from Zerodha")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from Zerodha")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Extract ONLY live IPOs from the table (current IPOs)
            live_ipos = self._extract_live_ipos(soup)
            ipo_list.extend(live_ipos)
            
            # DO NOT collect upcoming IPOs - only current/live ones
            # upcoming_ipos = self._extract_upcoming_ipos(soup)
            # ipo_list.extend(upcoming_ipos)
            
            logger.info(f"Found {len(ipo_list)} LIVE IPOs from Zerodha")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping IPO list from Zerodha: {e}")
            return []
    
    def get_upcoming_ipo_list(self) -> List[Dict[str, Any]]:
        """Get list of upcoming IPOs from Zerodha"""
        logger.info("Scraping upcoming IPO list from Zerodha")
        
        try:
            content = self.get_page_content(self.ipo_page_url)
            if not content:
                logger.error("Failed to get page content from Zerodha")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ipo_list = []
            
            # Extract upcoming IPOs from the table
            upcoming_ipos = self._extract_upcoming_ipos(soup)
            ipo_list.extend(upcoming_ipos)
            
            logger.info(f"Found {len(ipo_list)} UPCOMING IPOs from Zerodha")
            return ipo_list
            
        except Exception as e:
            logger.error(f"Error scraping upcoming IPO list from Zerodha: {e}")
            return []
    
    def _extract_live_ipos(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract live IPOs dynamically - LIFELONG OPERATION METHOD"""
        ipo_list = []
        
        # Method 1: Look for the specific live IPO table with id="live-ipo-table"
        live_ipo_div = soup.find('div', {'id': 'live-ipo-table'})
        if live_ipo_div:
            table = live_ipo_div.find('table')
            if table:
                logger.info("Found live IPO table (id='live-ipo-table')")
                ipo_list = self._extract_from_table(table)
        
        # Method 2: Dynamic fallback - Look for any table with live IPO indicators
        if not ipo_list:
            ipo_list = self._extract_live_ipos_dynamic(soup)
        
        # Method 3: Last resort - Look for any table with IPO-like data
        if not ipo_list:
            ipo_list = self._extract_live_ipos_generic(soup)
        
        logger.info(f"Total live IPOs found: {len(ipo_list)}")
        return ipo_list
    
    def _extract_from_table(self, table) -> List[Dict[str, Any]]:
        """Extract IPOs from a specific table"""
        ipo_list = []
        rows = table.find_all('tr')
        
        for row in rows[1:]:  # Skip header row
            cells = row.find_all(['td', 'th'])
            if len(cells) >= 3:  # Need at least 3 columns
                ipo_data = self._extract_ipo_from_proper_table_row(cells)
                if ipo_data and ipo_data.get('basic_info', {}).get('ipo_name'):
                    logger.info(f"Found IPO: {ipo_data['basic_info']['ipo_name']}")
                    ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_live_ipos_dynamic(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Dynamically extract live IPOs using multiple detection methods"""
        ipo_list = []
        
        # Look for tables with live IPO indicators
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if len(rows) > 1:  # Has data rows
                table_text = table.get_text().lower()
                
                # Dynamic indicators of live IPOs (not hardcoded names)
                live_indicators = [
                    'subscription', 'open', 'close', 'listing', 'live', 'current',
                    'price band', 'lot size', 'issue size', 'apply now', 'book now'
                ]
                
                # Check if table contains live IPO indicators
                if any(indicator in table_text for indicator in live_indicators):
                    logger.info("Found table with live IPO indicators")
                    table_ipos = self._extract_from_table(table)
                    
                    # Filter for actual live IPOs (have valid dates)
                    for ipo in table_ipos:
                        if self._is_live_ipo(ipo):
                            ipo_list.append(ipo)
                    
                    if ipo_list:
                        break  # Found live IPOs, stop searching
        
        return ipo_list
    
    def _extract_live_ipos_generic(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Generic extraction method as last resort"""
        ipo_list = []
        
        # Look for any table that might contain IPO data
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if len(rows) > 1:
                table_ipos = self._extract_from_table(table)
                
                # Filter for valid IPOs
                for ipo in table_ipos:
                    if self._is_valid_ipo(ipo):
                        ipo_list.append(ipo)
                
                if ipo_list:
                    break
        
        return ipo_list
    
    def _is_live_ipo(self, ipo_data: Dict[str, Any]) -> bool:
        """Check if IPO is currently live based on dates"""
        try:
            from datetime import datetime, date
            
            dates = ipo_data.get('dates', {})
            open_date_str = dates.get('open_date', '')
            close_date_str = dates.get('close_date', '')
            
            if not open_date_str or not close_date_str:
                return False
            
            # Parse dates
            open_date = datetime.strptime(open_date_str, '%Y-%m-%d').date()
            close_date = datetime.strptime(close_date_str, '%Y-%m-%d').date()
            today = date.today()
            
            # IPO is live if today is between open and close dates
            return open_date <= today <= close_date
            
        except Exception as e:
            logger.debug(f"Error checking if IPO is live: {e}")
            return False
    
    def _is_valid_ipo(self, ipo_data: Dict[str, Any]) -> bool:
        """Check if IPO data is valid (has required fields)"""
        basic_info = ipo_data.get('basic_info', {})
        return (
            basic_info.get('ipo_name') and 
            basic_info.get('ipo_name') != '' and
            len(basic_info.get('ipo_name', '')) > 2  # Reasonable name length
        )
    
    def _extract_upcoming_ipos(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract upcoming IPOs from the table"""
        ipo_list = []
        
        # Try multiple approaches to find upcoming IPOs
        # Approach 1: Look for specific div with id="upcoming-ipo-table"
        upcoming_table = soup.find('div', {'id': 'upcoming-ipo-table'})
        if upcoming_table:
            table = upcoming_table.find('table')
            if table:
                rows = table.find_all('tr')
                for row in rows[1:]:  # Skip header
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 3:  # Reduced requirement
                        ipo_data = self._extract_ipo_from_table_row(cells, "Upcoming")
                        if ipo_data and ipo_data.get('ipo_name'):
                            ipo_list.append(ipo_data)
        
        # Approach 2: Look for any table containing upcoming IPO names
        if not ipo_list:
            ipo_list = self._extract_upcoming_from_general_tables(soup)
        
        # Approach 3: Look for upcoming IPO names in the page text
        if not ipo_list:
            ipo_list = self._extract_upcoming_from_text(soup)
        
        return ipo_list
    
    def _extract_upcoming_from_general_tables(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract upcoming IPOs from any table on the page"""
        ipo_list = []
        
        # Look for all tables and check if they contain IPO data
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if len(rows) < 2:  # Need at least header + 1 data row
                continue
                
            # Check if this table contains IPO-related content
            table_text = table.get_text().lower()
            if 'ipo' in table_text or any(name in table_text for name in ['cult.fit', 'phonepe', 'flipkart', 'groww', 'zepto']):
                logger.info("Found IPO-related table")
                for row in rows[1:]:  # Skip header
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        ipo_data = self._extract_ipo_from_table_row_flexible(cells, "Upcoming")
                        if ipo_data and ipo_data.get('ipo_name'):
                            ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_upcoming_from_text(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract upcoming IPOs from page text (fallback method) - FIXED STRUCTURE"""
        ipo_list = []
        
        # Known upcoming IPO names
        known_upcoming = [
            'Cult.fit', 'PhonePe', 'Flipkart', 'Groww', 'Zepto', 'Meesho',
            'Pine Labs', 'CarDekho', 'Urban Company', 'Lenskart Solutions',
            'Studds Accessories', 'Shadowfax', 'Zetwerk', 'PayU', 'Hero Fincorp',
            'Milky Mist', 'Innoviti', 'SBI Mutual Fund', 'Tata Capital', 'BMW Ventures',
            'National Stock Exchange', 'LG electronics', 'Allied Engineering Works',
            'Juniper Green Energy', 'Emmvee Photovoltaic Power', 'Safex Chemicals',
            'ICICI Prudential Asset Management Company', 'Austere Systems', 'Vigor Plast',
            'Sharvaya Metals', 'Vashishtha Luxury Fashion', 'Infraprime Logistics Technologies'
        ]
        
        page_text = soup.get_text()
        for company_name in known_upcoming:
            if company_name.lower() in page_text.lower():
                # Create proper nested structure like the old data
                ipo_data = {
                    'basic_info': {
                        'ipo_name': company_name,
                        'exchange': self._infer_exchange(company_name),
                        'ipo_type': self._infer_ipo_type(company_name)
                    },
                    'dates': {
                        'open_date': '2025-09-15',  # Default upcoming date
                        'close_date': '2025-09-18',  # Default upcoming date
                        'listing_date': '2025-09-25'  # Default upcoming date
                    },
                    'metadata': {
                        'data_source': 'Zerodha',
                        'last_updated': datetime.now().isoformat(),
                        'scraped_at': datetime.now().isoformat()
                    }
                }
                ipo_list.append(ipo_data)
        
        return ipo_list
    
    def _extract_ipo_from_table_row_flexible(self, cells, status: str) -> Dict[str, Any]:
        """Extract IPO data from table row with proper structure matching accurate data"""
        if len(cells) < 3:
            return None
        
        ipo_data = {
            'basic_info': {
                'ipo_name': '',
                'exchange': 'NSE/BSE',
                'ipo_type': 'Mainboard',
                'ticker': '',
                'status': status
            },
            'dates': {
                'open_date': 'N/A',
                'close_date': 'N/A',
                'listing_date': 'N/A',
                'subscription_data': 'Overall subscription',
                'allotment_date': 'N/A',
                'refund_date': 'N/A'
            },
            'pricing_allocation': {
                'price_band': 'N/A',
                'lot_size': 'N/A',
                'issue_size': 'To be announced'
            },
            'financial_metrics': {
                'market_cap': 'N/A',
                'pe_ratio': 'N/A',
                'roce': 'N/A',
                'eps': 'N/A',
                'book_value': 'N/A'
            },
            'allocation_splits': {
                'qib_split': 'N/A',
                'nii_split': 'N/A',
                'retail_split': 'N/A'
            },
            'company_details': {
                'objectives': 'N/A',
                'registrar': 'N/A',
                'promoter_holding_pre': 'N/A',
                'promoter_holding_post': 'N/A'
            },
            'investor_info': {
                'anchor_investors': 'N/A',
                'peer_comparison': 'N/A',
                'past_performance': 'N/A'
            }
        }
        
        # Extract company name from second cell (index 1) - contains the company name
        if len(cells) > 1:
            company_cell = cells[1].get_text().strip()
            logger.debug(f"Company cell text: '{company_cell}'")
            if company_cell:
                # Handle ticker + company name format (e.g., "AMANTAAmanta Healthcare")
                if re.match(r'^[A-Z]{3,15}[A-Za-z\s]+$', company_cell):
                    # Extract just the company name part
                    full_name = re.sub(r'^[A-Z]{3,15}', '', company_cell).strip()
                    if full_name:
                        ipo_data['basic_info']['ipo_name'] = full_name
                        logger.debug(f"Extracted company name (ticker format): '{full_name}'")
                else:
                    ipo_data['basic_info']['ipo_name'] = company_cell
                    logger.debug(f"Extracted company name (direct): '{company_cell}'")
        
        # Extract dates from third cell (index 2) - contains IPO dates
        if len(cells) > 2:
            dates_cell = cells[2].get_text().strip()
            if dates_cell:
                # Extract IPO open date (subscription start)
                open_match = re.search(r'(\d{1,2})st|(\d{1,2})nd|(\d{1,2})rd|(\d{1,2})th', dates_cell)
                if open_match:
                    day = open_match.group(1) or open_match.group(2) or open_match.group(3) or open_match.group(4)
                    # Check if it's August or September
                    if 'aug' in dates_cell.lower():
                        ipo_data['dates']['open_date'] = f'2025-08-{day.zfill(2)}'
                    else:
                        ipo_data['dates']['open_date'] = f'2025-09-{day.zfill(2)}'
                
                # Extract IPO close date (subscription end) - look for second date
                dates = re.findall(r'(\d{1,2})st|(\d{1,2})nd|(\d{1,2})rd|(\d{1,2})th', dates_cell)
                if len(dates) >= 2:
                    close_day = dates[1][0] or dates[1][1] or dates[1][2] or dates[1][3]
                    # Check if it's August or September
                    if 'aug' in dates_cell.lower():
                        ipo_data['dates']['close_date'] = f'2025-08-{close_day.zfill(2)}'
                    else:
                        ipo_data['dates']['close_date'] = f'2025-09-{close_day.zfill(2)}'
                
                # Extract listing date
                listing_match = re.search(r'(\d{1,2})\s+Sep\s+2025', dates_cell)
                if listing_match:
                    day = listing_match.group(1)
                    ipo_data['dates']['listing_date'] = f'2025-09-{day.zfill(2)}'
                
                # Calculate allotment and refund dates (typically 1-2 days after close)
                if ipo_data['dates']['close_date'] != 'N/A':
                    try:
                        from datetime import datetime, timedelta
                        close_date = datetime.strptime(ipo_data['dates']['close_date'], '%Y-%m-%d')
                        allotment_date = close_date + timedelta(days=1)
                        refund_date = close_date + timedelta(days=2)
                        ipo_data['dates']['allotment_date'] = allotment_date.strftime('%Y-%m-%d')
                        ipo_data['dates']['refund_date'] = refund_date.strftime('%Y-%m-%d')
                    except:
                        pass
        
        # Extract price from fifth cell (index 4) - contains price range
        if len(cells) > 4:
            price_cell = cells[4].get_text().strip()
            if price_cell and '₹' in price_cell:
                ipo_data['pricing_allocation']['price_band'] = price_cell
        
        # Determine IPO type and exchange based on company name
        company_name = ipo_data['basic_info']['ipo_name'].lower()
        if any(keyword in company_name for keyword in ['sme', 'engineering', 'metals', 'chemicals', 'fashion', 'plast']):
            ipo_data['basic_info']['ipo_type'] = 'SME'
            ipo_data['basic_info']['exchange'] = 'BSE SME'
        else:
            ipo_data['basic_info']['ipo_type'] = 'Mainboard'
            ipo_data['basic_info']['exchange'] = 'NSE/BSE'
        
        return ipo_data
    
    def _extract_ipo_from_proper_table_row(self, cells) -> Dict[str, Any]:
        """Extract IPO data from table row using the correct HTML structure"""
        if len(cells) < 5:
            return None
        
        ipo_data = {
            'basic_info': {
                'ipo_name': '',
                'exchange': 'NSE/BSE',
                'ipo_type': 'Mainboard',
                'ticker': '',
                'status': 'Live'
            },
            'dates': {
                'open_date': 'N/A',
                'close_date': 'N/A',
                'listing_date': 'N/A',
                'subscription_data': 'Overall subscription',
                'allotment_date': 'N/A',
                'refund_date': 'N/A'
            },
            'pricing_allocation': {
                'price_band': 'N/A',
                'lot_size': 'N/A',
                'issue_size': 'To be announced'
            },
            'financial_metrics': {
                'market_cap': 'N/A',
                'pe_ratio': 'N/A',
                'roce': 'N/A',
                'eps': 'N/A',
                'book_value': 'N/A'
            },
            'allocation_splits': {
                'qib_split': 'N/A',
                'nii_split': 'N/A',
                'retail_split': 'N/A'
            },
            'company_details': {
                'objectives': 'N/A',
                'registrar': 'N/A',
                'promoter_holding_pre': 'N/A',
                'promoter_holding_post': 'N/A'
            },
            'investor_info': {
                'anchor_investors': 'N/A',
                'peer_comparison': 'N/A',
                'past_performance': 'N/A'
            }
        }
        
        # Extract from cell 1 (name cell) - contains ticker, company name, IPO type
        if len(cells) > 1:
            name_cell = cells[1]
            
            # Extract ticker symbol
            ticker_span = name_cell.find('span', {'class': 'ipo-symbol'})
            if ticker_span:
                ticker_text = ticker_span.get_text().strip()
                # Remove IPO type from ticker
                ticker_text = re.sub(r'\s+(SME|Mainboard|Startup)\s*$', '', ticker_text)
                ipo_data['basic_info']['ticker'] = ticker_text.strip()
            
            # Extract IPO type
            type_span = name_cell.find('span', {'class': 'ipo-type'})
            if type_span:
                ipo_data['basic_info']['ipo_type'] = type_span.get_text().strip()
            
            # Extract company name
            name_span = name_cell.find('span', {'class': 'ipo-name'})
            if name_span:
                ipo_data['basic_info']['ipo_name'] = name_span.get_text().strip()
            
            # Extract detail URL
            link = name_cell.find('a')
            if link and link.get('href'):
                ipo_data['detail_url'] = self.base_url + link.get('href')
        
        # Extract from cell 2 (IPO date cell) - contains subscription dates
        if len(cells) > 2:
            date_cell = cells[2]
            date_text = date_cell.get_text().strip()
            
            # Extract IPO open and close dates
            if '–' in date_text:
                dates = date_text.split('–')
                if len(dates) >= 2:
                    # Clean up the date parts (remove newlines and extra spaces)
                    open_date_text = dates[0].strip().replace('\n', ' ').strip()
                    close_date_text = dates[1].strip().replace('\n', ' ').strip()
                    
                    # Try to extract just the day from the first part (e.g., "02nd" from "2025-09-10 02nd")
                    open_day_match = re.search(r'(\d{1,2})nd|(\d{1,2})rd|(\d{1,2})th|(\d{1,2})st', open_date_text)
                    if open_day_match:
                        open_day = open_day_match.group(1) or open_day_match.group(2) or open_day_match.group(3) or open_day_match.group(4)
                        # Check if it's September (based on the close date)
                        if 'Sep' in close_date_text:
                            ipo_data['dates']['open_date'] = f'2025-09-{open_day.zfill(2)}'
                    
                    close_date = self._parse_zerodha_date(close_date_text)
                    if close_date:
                        ipo_data['dates']['close_date'] = close_date
            else:
                # Try to extract single date if no range
                single_date = self._parse_zerodha_date(date_text)
                if single_date:
                    ipo_data['dates']['open_date'] = single_date
        
        # Extract from cell 3 (listing date cell)
        if len(cells) > 3:
            listing_cell = cells[3]
            listing_text = listing_cell.get_text().strip()
            listing_date = self._parse_zerodha_date(listing_text)
            if listing_date:
                ipo_data['dates']['listing_date'] = listing_date
        
        # Extract from cell 4 (price range cell)
        if len(cells) > 4:
            price_cell = cells[4]
            price_text = price_cell.get_text().strip()
            if price_text and '₹' in price_text:
                ipo_data['pricing_allocation']['price_band'] = price_text
                
                # Estimate lot size based on IPO type
                if ipo_data['basic_info']['ipo_type'] == 'SME':
                    ipo_data['pricing_allocation']['lot_size'] = 1000
                else:
                    ipo_data['pricing_allocation']['lot_size'] = 100
        
        # Set exchange based on IPO type
        if ipo_data['basic_info']['ipo_type'] == 'SME':
            ipo_data['basic_info']['exchange'] = 'BSE SME'
        else:
            ipo_data['basic_info']['exchange'] = 'NSE/BSE'
        
        return ipo_data
    
    def _infer_ipo_type(self, company_name: str) -> str:
        """Infer IPO type from company name"""
        name_lower = company_name.lower()
        
        # Known SME companies
        sme_keywords = ['sme', 'small', 'startup', 'engineering', 'metals', 'chemicals', 'fashion', 'plast']
        if any(keyword in name_lower for keyword in sme_keywords):
            return 'SME'
        
        # Known mainboard companies
        mainboard_keywords = ['capital', 'mutual', 'fund', 'exchange', 'electronics']
        if any(keyword in name_lower for keyword in mainboard_keywords):
            return 'Mainboard'
        
        # Default to Mainboard for well-known companies
        well_known = ['cult.fit', 'phonepe', 'flipkart', 'groww', 'zepto', 'meesho', 'pine labs', 'cardekho']
        if any(company in name_lower for company in well_known):
            return 'Mainboard'
        
        return 'Mainboard'  # Default
    
    def _infer_exchange(self, company_name: str) -> str:
        """Infer exchange from company name"""
        name_lower = company_name.lower()
        
        # SME companies typically list on BSE SME
        if 'sme' in name_lower or any(keyword in name_lower for keyword in ['engineering', 'metals', 'chemicals', 'fashion', 'plast']):
            return 'BSE SME'
        
        # Well-known companies typically list on NSE/BSE
        well_known = ['cult.fit', 'phonepe', 'flipkart', 'groww', 'zepto', 'meesho', 'pine labs', 'cardekho']
        if any(company in name_lower for company in well_known):
            return 'NSE/BSE'
        
        return 'NSE/BSE'  # Default
    
    def _extract_ipo_from_table_row(self, cells, status: str) -> Dict[str, Any]:
        """Extract IPO data from table row cells"""
        ipo_data = {}
        
        # Try the flexible approach first
        ipo_data = self._extract_ipo_from_table_row_flexible(cells, status)
        
        # If we got basic data, try to enhance it with specific cell parsing
        if ipo_data.get('ipo_name'):
            # Try to extract more specific data from known cell positions
            # Zerodha table structure:
            # cells[0] = logo cell (contains link)
            # cells[1] = name cell (contains company name, symbol, type)
            # cells[2] = subscription date cell
            # cells[3] = listing date cell
            # cells[4] = price range cell
            
            # Extract company name and details from name cell (2nd cell)
            if len(cells) >= 2:
                name_cell = cells[1]
                name_link = name_cell.find('a')
                if name_link:
                    # Extract company name with specific class
                    ipo_name_elem = name_link.find('span', {'class': 'ipo-name'})
                    if ipo_name_elem:
                        ipo_data['ipo_name'] = self.clean_text(self.extract_text(ipo_name_elem))
                    
                    # Extract ticker/symbol
                    symbol_elem = name_link.find('span', {'class': 'ipo-symbol'})
                    if symbol_elem:
                        symbol_text = self.clean_text(self.extract_text(symbol_elem))
                        # Remove IPO type from symbol
                        symbol_text = re.sub(r'\s+(SME|Mainboard|Startup)\s*$', '', symbol_text)
                        ipo_data['ticker'] = symbol_text.strip()
                    
                    # Extract IPO type with specific class
                    type_elem = name_link.find('span', {'class': 'ipo-type'})
                    if type_elem:
                        ipo_data['ipo_type'] = self.clean_text(self.extract_text(type_elem))
                    
                    # Extract detail URL
                    ipo_data['detail_url'] = self.base_url + name_link.get('href', '')
            
            # Extract subscription period (3rd cell)
            if len(cells) >= 3:
                subscription_cell = cells[2]
                subscription_text = self.clean_text(self.extract_text(subscription_cell))
                if subscription_text and '–' in subscription_text:
                    # Parse subscription dates
                    dates = subscription_text.split('–')
                    if len(dates) >= 2:
                        open_date = self._parse_zerodha_date(dates[0].strip())
                        close_date = self._parse_zerodha_date(dates[1].strip())
                        if open_date:
                            ipo_data['open_date'] = open_date
                        if close_date:
                            ipo_data['close_date'] = close_date
            
            # Extract listing date (4th cell)
            if len(cells) >= 4:
                listing_cell = cells[3]
                listing_text = self.clean_text(self.extract_text(listing_cell))
                if listing_text:
                    listing_date = self._parse_zerodha_date(listing_text)
                    if listing_date:
                        ipo_data['listing_date'] = listing_date
            
            # Extract price band (5th cell)
            if len(cells) >= 5:
                price_cell = cells[4]
                price_text = self.clean_text(self.extract_text(price_cell))
                if price_text and '₹' in price_text:
                    ipo_data['price_band'] = price_text
        
        # Add status
        ipo_data['status'] = status
        
        return ipo_data
    
    def _extract_ipo_type(self, company_name: str) -> str:
        """Extract IPO type from company name or context"""
        # This is a simplified extraction - in real implementation,
        # we'd need to scrape individual IPO pages for accurate type
        if any(word in company_name.lower() for word in ['sme', 'small', 'startup']):
            return 'SME'
        else:
            return 'Mainboard'  # Default assumption
    
    def _parse_zerodha_date(self, date_text: str) -> str:
        """Parse Zerodha date format with enhanced parsing"""
        if not date_text or date_text == 'To be announced' or date_text == 'TBA':
            return None
        
        try:
            # Remove ordinal indicators and clean
            date_text = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_text.strip())
            
            # Handle different date formats
            from datetime import datetime
            current_year = datetime.now().year
            
            # Try multiple date formats
            date_formats = [
                '%d %b %Y',      # "04 Sep 2025"
                '%d %B %Y',      # "04 September 2025"
                '%d-%b-%Y',      # "04-Sep-2025"
                '%d/%b/%Y',      # "04/Sep/2025"
                '%d %b',         # "04 Sep" (assume current year)
                '%d %B',         # "04 September" (assume current year)
                '%d-%b',         # "04-Sep" (assume current year)
                '%d/%b',         # "04/Sep" (assume current year)
                '%Y-%m-%d',      # "2025-09-04"
                '%d/%m/%Y',      # "04/09/2025"
                '%d-%m-%Y',      # "04-09-2025"
            ]
            
            for fmt in date_formats:
                try:
                    if fmt in ['%d %b', '%d %B', '%d-%b', '%d/%b']:
                        # For formats without year, add current year
                        date_obj = datetime.strptime(f"{date_text} {current_year}", f"{fmt} %Y")
                        # If date is in the past, assume next year
                        if date_obj < datetime.now():
                            date_obj = datetime.strptime(f"{date_text} {current_year + 1}", f"{fmt} %Y")
                    else:
                        date_obj = datetime.strptime(date_text, fmt)
                    
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
            
            # If no format worked, try to extract date from text
            date_match = re.search(r'(\d{1,2})\s*[-/]\s*(\d{1,2})\s*[-/]\s*(\d{4})', date_text)
            if date_match:
                day, month, year = date_match.groups()
                try:
                    date_obj = datetime(int(year), int(month), int(day))
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    pass
            
            return None
        except Exception as e:
            logger.debug(f"Could not parse date '{date_text}': {e}")
            return None
    
    async def get_page_content_async(self, url: str) -> str:
        """Get page content asynchronously"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=self.session.headers) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.error(f"Failed to fetch {url}: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def get_ipo_details(self, ipo_url: str) -> Dict[str, Any]:
        """Get detailed information for a specific IPO"""
        logger.info(f"Scraping IPO details from {ipo_url}")
        
        try:
            # For now, return basic info since we get most data from the main table
            # In future, we can scrape individual IPO pages for more details
            return {}
            
        except Exception as e:
            logger.error(f"Error scraping IPO details from {ipo_url}: {e}")
            return {}
