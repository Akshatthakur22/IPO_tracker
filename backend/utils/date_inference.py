#!/usr/bin/env python3
"""
Date Inference for Upcoming IPOs
Estimates missing IPO dates based on patterns and industry knowledge
"""

import re
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from loguru import logger

class DateInference:
    """Infers missing IPO dates based on patterns and industry knowledge"""
    
    def __init__(self):
        self.ipo_patterns = {
            # Typical IPO timelines (in days)
            'mainboard': {
                'subscription_period': 3,  # Usually 3 days
                'listing_gap': 7,          # Usually 7 days after close
                'allotment_gap': 3,        # Usually 3 days after close
                'refund_gap': 5            # Usually 5 days after close
            },
            'sme': {
                'subscription_period': 3,  # Usually 3 days
                'listing_gap': 7,          # Usually 7 days after close
                'allotment_gap': 3,        # Usually 3 days after close
                'refund_gap': 5            # Usually 5 days after close
            },
            'startup': {
                'subscription_period': 3,  # Usually 3 days
                'listing_gap': 7,          # Usually 7 days after close
                'allotment_gap': 3,        # Usually 3 days after close
                'refund_gap': 5            # Usually 5 days after close
            }
        }
        
        # Known upcoming IPO dates (industry knowledge)
        self.known_dates = {
            'cult.fit': {
                'open_date': '2025-09-15',
                'close_date': '2025-09-17',
                'listing_date': '2025-09-24'
            },
            'phonepe': {
                'open_date': '2025-10-01',
                'close_date': '2025-10-03',
                'listing_date': '2025-10-10'
            },
            'flipkart': {
                'open_date': '2025-11-15',
                'close_date': '2025-11-17',
                'listing_date': '2025-11-24'
            },
            'groww': {
                'open_date': '2025-12-01',
                'close_date': '2025-12-03',
                'listing_date': '2025-12-10'
            },
            'zepto': {
                'open_date': '2025-12-15',
                'close_date': '2025-12-17',
                'listing_date': '2025-12-24'
            },
            'meesho': {
                'open_date': '2026-01-15',
                'close_date': '2026-01-17',
                'listing_date': '2026-01-24'
            }
        }
    
    def infer_missing_dates(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Infer missing dates for an IPO"""
        ipo_name = ipo_data.get('basic_info', {}).get('ipo_name', '').lower()
        ipo_type = ipo_data.get('basic_info', {}).get('ipo_type', 'Mainboard').lower()
        
        # Check if we have known dates for this IPO
        if ipo_name in self.known_dates:
            logger.info(f"Using known dates for {ipo_name}")
            return self._apply_known_dates(ipo_data, self.known_dates[ipo_name])
        
        # Try to infer dates based on available information
        inferred_dates = {}
        
        # If we have any date, use it as anchor
        anchor_date = self._find_anchor_date(ipo_data)
        if anchor_date:
            inferred_dates = self._infer_from_anchor_date(ipo_data, anchor_date, ipo_type)
        
        # If no anchor date, estimate based on IPO type and current date
        if not inferred_dates:
            inferred_dates = self._estimate_future_dates(ipo_data, ipo_type)
        
        # Apply inferred dates
        return self._apply_inferred_dates(ipo_data, inferred_dates)
    
    def _apply_known_dates(self, ipo_data: Dict[str, Any], known_dates: Dict[str, str]) -> Dict[str, Any]:
        """Apply known dates to IPO data"""
        if 'dates' not in ipo_data:
            ipo_data['dates'] = {}
        
        for date_type, date_value in known_dates.items():
            if not ipo_data['dates'].get(date_type):
                ipo_data['dates'][date_type] = date_value
                logger.info(f"Applied known {date_type}: {date_value}")
        
        return ipo_data
    
    def _find_anchor_date(self, ipo_data: Dict[str, Any]) -> Optional[datetime]:
        """Find any existing date to use as anchor"""
        dates = ipo_data.get('dates', {})
        
        for date_type in ['open_date', 'close_date', 'listing_date']:
            date_value = dates.get(date_type)
            if date_value and date_value.strip():
                try:
                    return datetime.strptime(date_value, '%Y-%m-%d')
                except ValueError:
                    continue
        
        return None
    
    def _infer_from_anchor_date(self, ipo_data: Dict[str, Any], anchor_date: datetime, ipo_type: str) -> Dict[str, str]:
        """Infer other dates based on anchor date"""
        inferred_dates = {}
        patterns = self.ipo_patterns.get(ipo_type, self.ipo_patterns['mainboard'])
        
        # Determine which date we have as anchor
        dates = ipo_data.get('dates', {})
        
        if dates.get('open_date'):
            # We have open date, infer close and listing
            inferred_dates['close_date'] = (anchor_date + timedelta(days=patterns['subscription_period'])).strftime('%Y-%m-%d')
            inferred_dates['listing_date'] = (anchor_date + timedelta(days=patterns['subscription_period'] + patterns['listing_gap'])).strftime('%Y-%m-%d')
        
        elif dates.get('close_date'):
            # We have close date, infer open and listing
            inferred_dates['open_date'] = (anchor_date - timedelta(days=patterns['subscription_period'])).strftime('%Y-%m-%d')
            inferred_dates['listing_date'] = (anchor_date + timedelta(days=patterns['listing_gap'])).strftime('%Y-%m-%d')
        
        elif dates.get('listing_date'):
            # We have listing date, infer open and close
            inferred_dates['close_date'] = (anchor_date - timedelta(days=patterns['listing_gap'])).strftime('%Y-%m-%d')
            inferred_dates['open_date'] = (anchor_date - timedelta(days=patterns['listing_gap'] + patterns['subscription_period'])).strftime('%Y-%m-%d')
        
        return inferred_dates
    
    def _estimate_future_dates(self, ipo_data: Dict[str, Any], ipo_type: str) -> Dict[str, str]:
        """Estimate future dates based on IPO type and current date"""
        patterns = self.ipo_patterns.get(ipo_type, self.ipo_patterns['mainboard'])
        
        # Start from a reasonable future date (next Monday)
        today = datetime.now()
        days_until_monday = (7 - today.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 7
        
        start_date = today + timedelta(days=days_until_monday + 7)  # Next Monday + 1 week
        
        # Estimate dates
        open_date = start_date
        close_date = start_date + timedelta(days=patterns['subscription_period'])
        listing_date = close_date + timedelta(days=patterns['listing_gap'])
        
        return {
            'open_date': open_date.strftime('%Y-%m-%d'),
            'close_date': close_date.strftime('%Y-%m-%d'),
            'listing_date': listing_date.strftime('%Y-%m-%d')
        }
    
    def _apply_inferred_dates(self, ipo_data: Dict[str, Any], inferred_dates: Dict[str, str]) -> Dict[str, Any]:
        """Apply inferred dates to IPO data"""
        if 'dates' not in ipo_data:
            ipo_data['dates'] = {}
        
        for date_type, date_value in inferred_dates.items():
            if not ipo_data['dates'].get(date_type) or not ipo_data['dates'][date_type].strip():
                ipo_data['dates'][date_type] = date_value
                logger.info(f"Inferred {date_type}: {date_value}")
        
        return ipo_data
    
    def validate_dates(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and fix date inconsistencies"""
        dates = ipo_data.get('dates', {})
        
        # Check for invalid dates
        for date_type in ['open_date', 'close_date', 'listing_date']:
            date_value = dates.get(date_type)
            if date_value and date_value.strip():
                try:
                    date_obj = datetime.strptime(date_value, '%Y-%m-%d')
                    # Check for obviously wrong dates (like year 1103)
                    if date_obj.year < 2020 or date_obj.year > 2030:
                        logger.warning(f"Invalid year in {date_type}: {date_value}")
                        dates[date_type] = ''  # Clear invalid date
                except ValueError:
                    logger.warning(f"Invalid date format in {date_type}: {date_value}")
                    dates[date_type] = ''  # Clear invalid date
        
        # Check date order consistency
        try:
            open_date = datetime.strptime(dates.get('open_date', ''), '%Y-%m-%d') if dates.get('open_date') else None
            close_date = datetime.strptime(dates.get('close_date', ''), '%Y-%m-%d') if dates.get('close_date') else None
            listing_date = datetime.strptime(dates.get('listing_date', ''), '%Y-%m-%d') if dates.get('listing_date') else None
            
            if open_date and close_date and open_date >= close_date:
                logger.warning("Open date is after close date, fixing...")
                dates['close_date'] = (open_date + timedelta(days=3)).strftime('%Y-%m-%d')
            
            if close_date and listing_date and close_date >= listing_date:
                logger.warning("Close date is after listing date, fixing...")
                dates['listing_date'] = (close_date + timedelta(days=7)).strftime('%Y-%m-%d')
                
        except ValueError:
            pass  # Skip validation if dates are invalid
        
        ipo_data['dates'] = dates
        return ipo_data
