import re
from typing import Dict, List, Any
from datetime import datetime
from loguru import logger

class DataMerger:
    """Merges IPO data from multiple sources into structured format"""
    
    def __init__(self):
        """Initialize data merger with source priorities"""
        # Source priority: Zerodha (core) -> Groww (subscription) -> Angel One (financial) -> Screener.in (fallback) -> Chittorgarh (allocation) -> MoneyControl (investor)
        self.primary_source = "zerodha"
        self.secondary_source = "groww"
        self.tertiary_source = "angel_one"
        self.fourth_source = "screener"
        self.fifth_source = "chittorgarh"
        self.sixth_source = "moneycontrol"
        
        self.data_sources = self._get_data_sources()
    
    def merge_ipo_data(self, ipo_name: str, sources_data: Dict[str, Dict]) -> Dict[str, Any]:
        """Merge IPO data from multiple sources with priority-based merging"""
        logger.info(f"🔄 Merging data for IPO: {ipo_name}")
        
        # Start with primary source data
        merged_data = self._merge_primary_data(sources_data.get(self.primary_source, {}))
        
        # Merge secondary source data (Groww - subscription data)
        merged_data = self._merge_secondary_data(merged_data, sources_data.get(self.secondary_source, {}))
        
        # Merge tertiary source data (Angel One - financial metrics)
        merged_data = self._merge_tertiary_data(merged_data, sources_data.get(self.tertiary_source, {}))
        
        # Merge fourth source data (Screener.in - financial fallback)
        merged_data = self._merge_fourth_data(merged_data, sources_data.get(self.fourth_source, {}))
        
        # Merge fifth source data (Chittorgarh - allocation splits)
        merged_data = self._merge_fifth_data(merged_data, sources_data.get(self.fifth_source, {}))
        
        # Merge sixth source data (MoneyControl - investor info)
        merged_data = self._merge_sixth_data(merged_data, sources_data.get(self.sixth_source, {}))
        
        # Add metadata
        merged_data['metadata'] = {
            'data_source': self._get_data_sources(),
            'last_updated': datetime.now().isoformat()
        }
        
        logger.info(f"✅ Successfully merged data from {len([s for s in sources_data.values() if s])} sources")
        return merged_data
    
    def _merge_primary_data(self, zerodha_data: Dict):
        """Merge data from Zerodha (primary source)"""
        
        # Initialize structured data
        structured_data = {
            "basic_info": {},
            "dates": {},
            "pricing_allocation": {},
            "financial_metrics": {},
            "allocation_splits": {},
            "company_details": {},
            "investor_info": {},
            "metadata": {}
        }
        
        # Basic Information
        # Handle both old flat structure and new nested structure
        if 'basic_info' in zerodha_data and 'ipo_name' in zerodha_data['basic_info']:
            structured_data["basic_info"]["ipo_name"] = zerodha_data['basic_info']['ipo_name']
        elif 'ipo_name' in zerodha_data:
            structured_data["basic_info"]["ipo_name"] = zerodha_data['ipo_name']
            
        if 'basic_info' in zerodha_data and 'exchange' in zerodha_data['basic_info']:
            structured_data["basic_info"]["exchange"] = zerodha_data['basic_info']['exchange']
        elif 'exchange' in zerodha_data:
            structured_data["basic_info"]["exchange"] = zerodha_data['exchange']
        if 'basic_info' in zerodha_data and 'ipo_type' in zerodha_data['basic_info']:
            structured_data["basic_info"]["ipo_type"] = zerodha_data['basic_info']['ipo_type']
        elif 'ipo_type' in zerodha_data:
            structured_data["basic_info"]["ipo_type"] = zerodha_data['ipo_type']
            
        if 'basic_info' in zerodha_data and 'ticker' in zerodha_data['basic_info']:
            structured_data["basic_info"]["ticker"] = zerodha_data['basic_info']['ticker']
        elif 'ticker' in zerodha_data:
            structured_data["basic_info"]["ticker"] = zerodha_data['ticker']
        
        # Dates
        if 'dates' in zerodha_data:
            structured_data["dates"].update(zerodha_data['dates'])
        else:
            # Handle old flat structure
            if 'open_date' in zerodha_data:
                structured_data["dates"]["open_date"] = zerodha_data['open_date']
            if 'close_date' in zerodha_data:
                structured_data["dates"]["close_date"] = zerodha_data['close_date']
            if 'listing_date' in zerodha_data:
                structured_data["dates"]["listing_date"] = zerodha_data['listing_date']
        
        # Pricing & Allocation
        if 'pricing_allocation' in zerodha_data:
            structured_data["pricing_allocation"].update(zerodha_data['pricing_allocation'])
        else:
            # Handle old flat structure
            if 'price_band' in zerodha_data:
                structured_data["pricing_allocation"]["price_band"] = zerodha_data['price_band']
            if 'lot_size' in zerodha_data:
                structured_data["pricing_allocation"]["lot_size"] = zerodha_data['lot_size']
            if 'issue_size' in zerodha_data:
                structured_data["pricing_allocation"]["issue_size"] = zerodha_data['issue_size']
        
        # Add status
        if 'status' in zerodha_data:
            structured_data["basic_info"]["status"] = zerodha_data['status']
        
        return structured_data
    
    def _merge_secondary_data(self, structured_data: Dict, groww_data: Dict):
        """Merge data from Groww (secondary source)"""
        
        # Additional dates and subscription data
        if 'close_date' in groww_data and not structured_data["dates"].get("close_date"):
            structured_data["dates"]["close_date"] = groww_data['close_date']
        
        # Subscription data
        if 'subscription_data' in groww_data:
            structured_data["dates"]["subscription_data"] = groww_data['subscription_data']
        if 'overall_subscription' in groww_data:
            structured_data["dates"]["overall_subscription"] = groww_data['overall_subscription']
        
        # IPO type confirmation
        if 'ipo_type' in groww_data and not structured_data["basic_info"].get("ipo_type"):
            structured_data["basic_info"]["ipo_type"] = groww_data['ipo_type']
        
        return structured_data
    
    def _merge_tertiary_data(self, structured_data: Dict, angel_one_data: Dict):
        """Merge data from Angel One (tertiary source - financial metrics)"""
        
        # Financial Metrics
        if 'market_cap' in angel_one_data:
            structured_data["financial_metrics"]["market_cap"] = angel_one_data['market_cap']
        if 'pe_ratio' in angel_one_data:
            structured_data["financial_metrics"]["pe_ratio"] = angel_one_data['pe_ratio']
        if 'roce' in angel_one_data:
            structured_data["financial_metrics"]["roce"] = angel_one_data['roce']
        if 'eps' in angel_one_data:
            structured_data["financial_metrics"]["eps"] = angel_one_data['eps']
        if 'book_value' in angel_one_data:
            structured_data["financial_metrics"]["book_value"] = angel_one_data['book_value']
        
        # Fill missing basic info
        if not structured_data["basic_info"].get("exchange") and 'exchange' in angel_one_data:
            structured_data["basic_info"]["exchange"] = angel_one_data['exchange']
        
        # Fill missing dates
        if not structured_data["dates"].get("open_date") and 'open_date' in angel_one_data:
            structured_data["dates"]["open_date"] = angel_one_data['open_date']
        if not structured_data["dates"].get("close_date") and 'close_date' in angel_one_data:
            structured_data["dates"]["close_date"] = angel_one_data['close_date']
        if not structured_data["dates"].get("listing_date") and 'listing_date' in angel_one_data:
            structured_data["dates"]["listing_date"] = angel_one_data['listing_date']
        
        return structured_data
    
    def _merge_fourth_data(self, structured_data: Dict, screener_data: Dict):
        """Merge data from Screener.in (fourth source - financial fallback)"""
        
        # Financial Metrics (only if not already filled by Angel One)
        if not structured_data["financial_metrics"].get("market_cap") and 'market_cap' in screener_data:
            structured_data["financial_metrics"]["market_cap"] = screener_data['market_cap']
        if not structured_data["financial_metrics"].get("pe_ratio") and 'pe_ratio' in screener_data:
            structured_data["financial_metrics"]["pe_ratio"] = screener_data['pe_ratio']
        if not structured_data["financial_metrics"].get("roce") and 'roce' in screener_data:
            structured_data["financial_metrics"]["roce"] = screener_data['roce']
        if not structured_data["financial_metrics"].get("eps") and 'eps' in screener_data:
            structured_data["financial_metrics"]["eps"] = screener_data['eps']
        if not structured_data["financial_metrics"].get("book_value") and 'book_value' in screener_data:
            structured_data["financial_metrics"]["book_value"] = screener_data['book_value']
        
        # Fill missing dates
        if not structured_data["dates"].get("open_date") and 'open_date' in screener_data:
            structured_data["dates"]["open_date"] = screener_data['open_date']
        if not structured_data["dates"].get("close_date") and 'close_date' in screener_data:
            structured_data["dates"]["close_date"] = screener_data['close_date']
        if not structured_data["dates"].get("listing_date") and 'listing_date' in screener_data:
            structured_data["dates"]["listing_date"] = screener_data['listing_date']
        
        return structured_data
    
    def _merge_fifth_data(self, structured_data: Dict, chittorgarh_data: Dict):
        """Merge data from Chittorgarh (fifth source)"""
        
        # Allocation Splits
        if 'qib_split' in chittorgarh_data:
            structured_data["allocation_splits"]["qib_split"] = chittorgarh_data['qib_split']
        if 'nii_split' in chittorgarh_data:
            structured_data["allocation_splits"]["nii_split"] = chittorgarh_data['nii_split']
        if 'retail_split' in chittorgarh_data:
            structured_data["allocation_splits"]["retail_split"] = chittorgarh_data['retail_split']
        
        # Company Details
        if 'objectives' in chittorgarh_data:
            structured_data["company_details"]["objectives"] = chittorgarh_data['objectives']
        if 'registrar' in chittorgarh_data:
            structured_data["company_details"]["registrar"] = chittorgarh_data['registrar']
        if 'promoter_holding_pre' in chittorgarh_data:
            structured_data["company_details"]["promoter_holding_pre"] = chittorgarh_data['promoter_holding_pre']
        if 'promoter_holding_post' in chittorgarh_data:
            structured_data["company_details"]["promoter_holding_post"] = chittorgarh_data['promoter_holding_post']
        
        # Investor Information
        if 'anchor_investors' in chittorgarh_data:
            structured_data["investor_info"]["anchor_investors"] = chittorgarh_data['anchor_investors']
        if 'peer_comparison' in chittorgarh_data:
            structured_data["investor_info"]["peer_comparison"] = chittorgarh_data['peer_comparison']
        if 'past_performance' in chittorgarh_data:
            structured_data["investor_info"]["past_performance"] = chittorgarh_data['past_performance']
        
        # Additional dates
        if 'allotment_date' in chittorgarh_data:
            structured_data["dates"]["allotment_date"] = chittorgarh_data['allotment_date']
        if 'refund_date' in chittorgarh_data:
            structured_data["dates"]["refund_date"] = chittorgarh_data['refund_date']
        
        return structured_data
    
    def _merge_sixth_data(self, structured_data: Dict, moneycontrol_data: Dict):
        """Merge data from MoneyControl (sixth source)"""
        
        # Investor Information
        if 'anchor_investors' in moneycontrol_data:
            structured_data["investor_info"]["anchor_investors"] = moneycontrol_data['anchor_investors']
        if 'peer_comparison' in moneycontrol_data:
            structured_data["investor_info"]["peer_comparison"] = moneycontrol_data['peer_comparison']
        if 'past_performance' in moneycontrol_data:
            structured_data["investor_info"]["past_performance"] = moneycontrol_data['past_performance']
        
        # Additional Financial Metrics
        if 'eps' in moneycontrol_data:
            structured_data["financial_metrics"]["eps"] = moneycontrol_data['eps']
        if 'book_value' in moneycontrol_data:
            structured_data["financial_metrics"]["book_value"] = moneycontrol_data['book_value']
        if 'roce' in moneycontrol_data:
            structured_data["financial_metrics"]["roce"] = moneycontrol_data['roce']
        
        return structured_data
    
    def _get_data_sources(self) -> str:
        """Get list of data sources used"""
        sources = []
        if self.primary_source:
            sources.append(self.primary_source)
        if self.secondary_source:
            sources.append(self.secondary_source)
        if self.tertiary_source:
            sources.append(self.tertiary_source)
        if self.fourth_source:
            sources.append(self.fourth_source)
        if self.fifth_source:
            sources.append(self.fifth_source)
        if self.sixth_source:
            sources.append(self.sixth_source)
        
        return " + ".join(sources) if sources else "Unknown"
    
    def deduplicate_ipos(self, ipo_lists: List[List[Dict]]) -> List[Dict]:
        """Deduplicate IPOs from multiple sources based on company name"""
        all_ipos = {}
        
        for ipo_list in ipo_lists:
            for ipo in ipo_list:
                ipo_name = ipo.get('ipo_name', '').strip()
                if ipo_name:
                    # Normalize company name for better matching
                    normalized_name = self._normalize_company_name(ipo_name)
                    
                    if normalized_name not in all_ipos:
                        all_ipos[normalized_name] = ipo
                    else:
                        # Merge with existing data
                        all_ipos[normalized_name] = self._merge_ipo_entries(
                            all_ipos[normalized_name], ipo
                        )
        
        return list(all_ipos.values())
    
    def _normalize_company_name(self, company_name: str) -> str:
        """Normalize company name for better matching"""
        # Remove common suffixes and clean up
        name = company_name.lower()
        name = re.sub(r'\s+(ltd|limited|pvt|private|inc|incorporated|corp|corporation)\s*$', '', name)
        name = re.sub(r'[^\w\s]', '', name)  # Remove special characters
        name = re.sub(r'\s+', ' ', name).strip()  # Normalize whitespace
        return name
    
    def _merge_ipo_entries(self, existing: Dict, new: Dict) -> Dict:
        """Merge two IPO entries, preferring non-empty values"""
        merged = existing.copy()
        
        for key, value in new.items():
            if key not in merged or not merged[key]:
                merged[key] = value
            elif value and isinstance(value, str) and value.strip():
                # Prefer more detailed information
                if len(str(value)) > len(str(merged[key])):
                    merged[key] = value
        
        return merged
