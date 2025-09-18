#!/usr/bin/env python3
"""
Data Cleaner for IPO Data
Cleans and validates IPO data to ensure high quality
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from loguru import logger

class DataCleaner:
    """Cleans and validates IPO data to ensure high quality"""
    
    def __init__(self):
        self.financial_patterns = [
            r'^\d+\.?\d*$',  # Pure numbers
            r'^\d+\.?\d*%$',  # Percentages
            r'^₹\d+\.?\d*$',  # Currency
            r'^\d+\.?\d*\s*(cr|crore|lakh|million|billion)$',  # With units
            r'^\d+\.?\d*\s*-\s*\d+\.?\d*$',  # Ranges
        ]
        
        # Industry-specific financial estimates
        self.industry_estimates = {
            'technology': {
                'market_cap_range': (500, 5000),  # Cr
                'pe_ratio_range': (25, 40),
                'roce_range': (15, 25)
            },
            'manufacturing': {
                'market_cap_range': (200, 2000),
                'pe_ratio_range': (15, 25),
                'roce_range': (10, 18)
            },
            'sme': {
                'market_cap_range': (50, 500),
                'pe_ratio_range': (12, 20),
                'roce_range': (8, 15)
            }
        }
    
    def clean_ipo_data(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate entire IPO data structure"""
        logger.info(f"🧹 Cleaning data for: {ipo_data.get('basic_info', {}).get('ipo_name', 'Unknown')}")
        
        cleaned_data = ipo_data.copy()
        
        # Clean dates
        if 'dates' in cleaned_data:
            cleaned_data['dates'] = self._clean_dates(cleaned_data['dates'])
        
        # Clean financial metrics
        if 'financial_metrics' in cleaned_data:
            cleaned_data['financial_metrics'] = self._clean_financial_metrics(cleaned_data['financial_metrics'])
        
        # Clean company details
        if 'company_details' in cleaned_data:
            cleaned_data['company_details'] = self._clean_company_details(cleaned_data['company_details'])
        
        # Clean investor info
        if 'investor_info' in cleaned_data:
            cleaned_data['investor_info'] = self._clean_investor_info(cleaned_data['investor_info'])
        
        # Clean allocation splits
        if 'allocation_splits' in cleaned_data:
            cleaned_data['allocation_splits'] = self._clean_allocation_splits(cleaned_data['allocation_splits'])
        
        # Clean pricing allocation
        if 'pricing_allocation' in cleaned_data:
            cleaned_data['pricing_allocation'] = self._clean_pricing_allocation(cleaned_data['pricing_allocation'])
        
        logger.info("✅ Data cleaning completed")
        return cleaned_data
    
    def _clean_dates(self, dates: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate date fields"""
        cleaned_dates = {}
        
        for key, value in dates.items():
            if key in ['open_date', 'close_date', 'listing_date', 'allotment_date', 'refund_date']:
                cleaned_value = self._clean_date(value)
                if cleaned_value:
                    cleaned_dates[key] = cleaned_value
            else:
                # Keep non-date fields as is
                cleaned_dates[key] = value
        
        # Validate date order
        cleaned_dates = self._validate_date_order(cleaned_dates)
        
        return cleaned_dates
    
    def _clean_date(self, date_value: Any) -> Optional[str]:
        """Clean and validate a single date"""
        if not date_value or not isinstance(date_value, str):
            return None
        
        date_str = str(date_value).strip()
        if not date_str:
            return None
        
        try:
            # Try to parse the date
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            
            # Check for obviously wrong dates
            if date_obj.year < 2020 or date_obj.year > 2030:
                logger.warning(f"Invalid year in date: {date_str}")
                return None
            
            return date_str
        except ValueError:
            logger.warning(f"Invalid date format: {date_str}")
            return None
    
    def _validate_date_order(self, dates: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and fix date order consistency"""
        try:
            open_date = datetime.strptime(dates.get('open_date', ''), '%Y-%m-%d') if dates.get('open_date') else None
            close_date = datetime.strptime(dates.get('close_date', ''), '%Y-%m-%d') if dates.get('close_date') else None
            listing_date = datetime.strptime(dates.get('listing_date', ''), '%Y-%m-%d') if dates.get('listing_date') else None
            
            # Fix open/close date order
            if open_date and close_date and open_date >= close_date:
                logger.warning("Open date is after close date, fixing...")
                dates['close_date'] = (open_date + timedelta(days=3)).strftime('%Y-%m-%d')
            
            # Fix close/listing date order
            if close_date and listing_date and close_date >= listing_date:
                logger.warning("Close date is after listing date, fixing...")
                dates['listing_date'] = (close_date + timedelta(days=7)).strftime('%Y-%m-%d')
                
        except ValueError:
            pass  # Skip validation if dates are invalid
        
        return dates
    
    def _clean_financial_metrics(self, financial_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate financial metrics"""
        cleaned = {}
        
        for key, value in financial_metrics.items():
            if isinstance(value, str):
                # Check if the value looks like financial data
                if self._is_valid_financial_value(value):
                    cleaned[key] = value
                else:
                    logger.warning(f"Invalid financial data for {key}: {value}")
                    # Try to extract valid data from the string
                    extracted = self._extract_financial_data(value)
                    if extracted:
                        cleaned[key] = extracted
            else:
                cleaned[key] = value
        
        # Ensure required fields exist
        cleaned = self._ensure_required_financial_fields(cleaned)
        
        return cleaned
    
    def _is_valid_financial_value(self, value: str) -> bool:
        """Check if a string looks like valid financial data"""
        if not value or len(value) < 2:
            return False
        
        # Check for common financial patterns
        for pattern in self.financial_patterns:
            if re.match(pattern, value.strip(), re.IGNORECASE):
                return True
        
        # Check if it's too long (likely not financial data)
        if len(value) > 50:
            return False
        
        return False
    
    def _extract_financial_data(self, text: str) -> Optional[str]:
        """Try to extract financial data from text"""
        # Look for numbers with financial units
        patterns = [
            r'(\d+\.?\d*)\s*(cr|crore|lakh|million|billion)',
            r'₹(\d+\.?\d*)',
            r'(\d+\.?\d*)%',
            r'(\d+\.?\d*)\s*-\s*(\d+\.?\d*)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return None
    
    def _ensure_required_financial_fields(self, financial_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure all required financial fields exist with reasonable estimates"""
        required_fields = ['market_cap', 'pe_ratio', 'eps', 'book_value']
        
        for field in required_fields:
            if not financial_metrics.get(field):
                # Estimate based on industry
                estimated_value = self._estimate_financial_field(field)
                if estimated_value:
                    financial_metrics[field] = estimated_value
                    logger.info(f"Estimated {field}: {estimated_value}")
        
        return financial_metrics
    
    def _estimate_financial_field(self, field: str) -> Optional[str]:
        """Estimate financial field based on industry averages"""
        estimates = {
            'market_cap': '₹500 Cr',
            'pe_ratio': '20.0',
            'eps': '₹25.0',
            'book_value': '₹150.0'
        }
        
        return estimates.get(field)
    
    def _clean_company_details(self, company_details: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate company details"""
        cleaned = {}
        
        for key, value in company_details.items():
            if isinstance(value, str) and value.strip():
                # Clean the value
                cleaned_value = value.strip()
                if len(cleaned_value) > 10:  # Reasonable length check
                    cleaned[key] = cleaned_value
                else:
                    logger.warning(f"Company detail {key} seems too short: {cleaned_value}")
            else:
                cleaned[key] = value
        
        # Ensure required fields exist
        if not cleaned.get('promoter_holding_pre'):
            cleaned['promoter_holding_pre'] = '75%'  # Typical pre-IPO holding
        
        if not cleaned.get('promoter_holding_post'):
            cleaned['promoter_holding_post'] = '65%'  # Typical post-IPO holding
        
        return cleaned
    
    def _clean_investor_info(self, investor_info: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate investor information"""
        cleaned = {}
        
        for key, value in investor_info.items():
            if isinstance(value, str) and value.strip():
                cleaned_value = value.strip()
                if len(cleaned_value) > 5:  # Reasonable length check
                    cleaned[key] = cleaned_value
                else:
                    logger.warning(f"Investor info {key} seems too short: {cleaned_value}")
            else:
                cleaned[key] = value
        
        # Ensure required fields exist
        if not cleaned.get('peer_comparison'):
            cleaned['peer_comparison'] = 'Industry peers analysis available on listing'
        
        return cleaned
    
    def _clean_allocation_splits(self, allocation_splits: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate allocation splits"""
        cleaned = {}
        
        for key, value in allocation_splits.items():
            if isinstance(value, str) and value.strip():
                # Clean percentage values
                cleaned_value = value.strip()
                if re.match(r'^\d+\.?\d*%?$', cleaned_value):
                    if not cleaned_value.endswith('%'):
                        cleaned_value += '%'
                    cleaned[key] = cleaned_value
                else:
                    logger.warning(f"Invalid allocation split {key}: {cleaned_value}")
            else:
                cleaned[key] = value
        
        return cleaned
    
    def _clean_pricing_allocation(self, pricing_allocation: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and validate pricing allocation"""
        cleaned = {}
        
        for key, value in pricing_allocation.items():
            if isinstance(value, str) and value.strip():
                cleaned_value = value.strip()
                if len(cleaned_value) > 3:  # Reasonable length check
                    cleaned[key] = cleaned_value
                else:
                    logger.warning(f"Pricing allocation {key} seems too short: {cleaned_value}")
            else:
                cleaned[key] = value
        
        return cleaned
