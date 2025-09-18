import re
from datetime import datetime
from typing import Dict, List, Any, Tuple
from loguru import logger
from config.settings import CURRENT_IPO_FIELDS, UPCOMING_IPO_FIELDS

class DataValidator:
    """Validates and cleans IPO data"""
    
    def __init__(self):
        self.required_fields = self._get_required_fields()
        
    def _get_required_fields(self) -> List[str]:
        """Get list of required fields from configuration"""
        required = []
        for category, fields in CURRENT_IPO_FIELDS.items():
            if category == "metadata":
                continue  # Metadata is auto-generated
            for field in fields.keys():
                required.append(field)
        return required
    
    def validate_ipo_data(self, ipo_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate IPO data and return validation status and errors"""
        errors = []
        
        # Check if data is in nested format
        if "basic_info" in ipo_data or "dates" in ipo_data or "pricing_allocation" in ipo_data:
            # Nested format - check fields within categories
            errors.extend(self._validate_nested_data(ipo_data))
        else:
            # Flat format - check fields at root level
            for field in self.required_fields:
                if field not in ipo_data or ipo_data[field] is None or ipo_data[field] == "":
                    errors.append(f"Missing required field: {field}")
            
            # Validate specific field formats
            errors.extend(self._validate_field_formats(ipo_data))
        
        return len(errors) == 0, errors
    
    def _validate_nested_data(self, ipo_data: Dict[str, Any]) -> List[str]:
        """Validate nested IPO data structure"""
        errors = []
        
        # Check basic_info fields
        basic_info = ipo_data.get("basic_info", {})
        basic_fields = ["ipo_name", "exchange", "ipo_type"]
        for field in basic_fields:
            if field not in basic_info or basic_info[field] is None or basic_info[field] == "":
                errors.append(f"Missing required field: basic_info.{field}")
        
        # Check dates fields
        dates = ipo_data.get("dates", {})
        date_fields = ["open_date", "close_date", "listing_date", "allotment_date", "refund_date"]
        for field in date_fields:
            if field not in dates or dates[field] is None or dates[field] == "":
                errors.append(f"Missing required field: dates.{field}")
        
        # Check pricing_allocation fields
        pricing = ipo_data.get("pricing_allocation", {})
        pricing_fields = ["price_band", "lot_size", "issue_size"]
        for field in pricing_fields:
            if field not in pricing or pricing[field] is None or pricing[field] == "":
                errors.append(f"Missing required field: pricing_allocation.{field}")
        
        # Check financial_metrics fields
        financial = ipo_data.get("financial_metrics", {})
        financial_fields = ["market_cap", "pe_ratio", "roce", "eps", "book_value"]
        for field in financial_fields:
            if field not in financial or financial[field] is None or financial[field] == "":
                errors.append(f"Missing required field: financial_metrics.{field}")
        
        # Check allocation_splits fields
        allocation = ipo_data.get("allocation_splits", {})
        allocation_fields = ["qib_split", "nii_split", "retail_split"]
        for field in allocation_fields:
            if field not in allocation or allocation[field] is None or allocation[field] == "":
                errors.append(f"Missing required field: allocation_splits.{field}")
        
        # Check company_details fields
        company = ipo_data.get("company_details", {})
        company_fields = ["objectives", "registrar", "promoter_holding_pre", "promoter_holding_post"]
        for field in company_fields:
            if field not in company or company[field] is None or company[field] == "":
                errors.append(f"Missing required field: company_details.{field}")
        
        # Check investor_info fields
        investor = ipo_data.get("investor_info", {})
        investor_fields = ["anchor_investors", "peer_comparison", "past_performance"]
        for field in investor_fields:
            if field not in investor or investor[field] is None or investor[field] == "":
                errors.append(f"Missing required field: investor_info.{field}")
        
        return errors
    
    def _validate_field_formats(self, ipo_data: Dict[str, Any]) -> List[str]:
        """Validate specific field formats"""
        errors = []
        
        # Validate dates
        date_fields = ["open_date", "close_date", "listing_date", "allotment_date", "refund_date"]
        for field in date_fields:
            if field in ipo_data and ipo_data[field]:
                if not self._is_valid_date(ipo_data[field]):
                    errors.append(f"Invalid date format for {field}: {ipo_data[field]}")
        
        # Validate numeric fields
        numeric_fields = ["lot_size", "issue_size", "market_cap", "pe_ratio", "roce", "eps", "book_value"]
        for field in numeric_fields:
            if field in ipo_data and ipo_data[field]:
                if not self._is_valid_number(ipo_data[field]):
                    errors.append(f"Invalid numeric format for {field}: {ipo_data[field]}")
        
        # Validate percentage fields
        percentage_fields = ["qib_split", "nii_split", "retail_split", "promoter_holding_pre", "promoter_holding_post"]
        for field in percentage_fields:
            if field in ipo_data and ipo_data[field]:
                if not self._is_valid_percentage(ipo_data[field]):
                    errors.append(f"Invalid percentage format for {field}: {ipo_data[field]}")
        
        # Validate price band format
        if "price_band" in ipo_data and ipo_data["price_band"]:
            if not self._is_valid_price_band(ipo_data["price_band"]):
                errors.append(f"Invalid price band format: {ipo_data['price_band']}")
        
        return errors
    
    def _is_valid_date(self, date_str: str) -> bool:
        """Check if date string is valid"""
        try:
            # Try multiple date formats
            date_formats = [
                "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", 
                "%Y/%m/%d", "%d/%m/%y", "%d-%m-%y"
            ]
            
            for fmt in date_formats:
                try:
                    datetime.strptime(date_str, fmt)
                    return True
                except ValueError:
                    continue
            
            return False
        except:
            return False
    
    def _is_valid_number(self, value: str) -> bool:
        """Check if value is a valid number"""
        try:
            # Remove common currency symbols and commas
            cleaned = re.sub(r'[₹,,\s]', '', str(value))
            float(cleaned)
            return True
        except:
            return False
    
    def _is_valid_percentage(self, value: str) -> bool:
        """Check if value is a valid percentage"""
        try:
            # Remove % symbol and spaces
            cleaned = re.sub(r'[%\s]', '', str(value))
            percentage = float(cleaned)
            return 0 <= percentage <= 100
        except:
            return False
    
    def _is_valid_price_band(self, price_band: str) -> bool:
        """Check if price band is in correct format (e.g., ₹100-120)"""
        pattern = r'₹?\s*\d+(?:\.\d+)?\s*-\s*₹?\s*\d+(?:\.\d+)?'
        return bool(re.match(pattern, str(price_band)))
    
    def clean_ipo_data(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Clean and standardize IPO data"""
        cleaned_data = {}
        
        for field, value in ipo_data.items():
            if value is None or value == "":
                continue
                
            cleaned_value = self._clean_field_value(field, value)
            if cleaned_value is not None:
                cleaned_data[field] = cleaned_value
        
        # Add metadata
        cleaned_data["metadata"] = {
            "data_source": ipo_data.get("metadata", {}).get("data_source", "unknown"),
            "last_updated": datetime.now().isoformat(),
            "scraped_at": datetime.now().isoformat()
        }
        
        return cleaned_data
    
    def _clean_field_value(self, field: str, value: Any) -> Any:
        """Clean specific field values"""
        if isinstance(value, str):
            value = value.strip()
            
            # Remove extra whitespace
            value = re.sub(r'\s+', ' ', value)
            
            # Clean numeric fields
            if field in ["lot_size", "issue_size", "market_cap", "pe_ratio", "roce", "eps", "book_value"]:
                return self._clean_numeric_value(value)
            
            # Clean percentage fields
            if field in ["qib_split", "nii_split", "retail_split", "promoter_holding_pre", "promoter_holding_post"]:
                return self._clean_percentage_value(value)
            
            # Clean date fields
            if field in ["open_date", "close_date", "listing_date", "allotment_date", "refund_date"]:
                return self._clean_date_value(value)
        
        return value
    
    def _clean_numeric_value(self, value: str) -> str:
        """Clean numeric values"""
        # Remove currency symbols, commas, and extra text
        cleaned = re.sub(r'[₹,,\s]', '', value)
        # Extract first number found
        match = re.search(r'\d+(?:\.\d+)?', cleaned)
        return match.group() if match else value
    
    def _clean_percentage_value(self, value: str) -> str:
        """Clean percentage values"""
        # Remove % symbol and extract number
        cleaned = re.sub(r'[%\s]', '', value)
        match = re.search(r'\d+(?:\.\d+)?', cleaned)
        return match.group() if match else value
    
    def _clean_date_value(self, value: str) -> str:
        """Clean date values"""
        # Try to standardize date format
        date_formats = [
            ("%d/%m/%Y", "%Y-%m-%d"),
            ("%d-%m-%Y", "%Y-%m-%d"),
            ("%Y/%m/%d", "%Y-%m-%d"),
            ("%d/%m/%y", "%Y-%m-%d"),
            ("%d-%m-%y", "%Y-%m-%d")
        ]
        
        for input_fmt, output_fmt in date_formats:
            try:
                parsed_date = datetime.strptime(value, input_fmt)
                return parsed_date.strftime(output_fmt)
            except ValueError:
                continue
        
        return value
    
    def validate_upcoming_ipo_data(self, ipo_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate upcoming IPO data (simplified structure)"""
        errors = []
        
        # Check if data is in nested format
        if "basic_info" in ipo_data or "dates" in ipo_data or "metadata" in ipo_data:
            # Nested format - check fields within categories
            errors.extend(self._validate_upcoming_nested_data(ipo_data))
        else:
            # Flat format - check fields at root level
            upcoming_fields = ["ipo_name", "exchange", "ipo_type", "open_date", "close_date", "listing_date"]
            for field in upcoming_fields:
                if field not in ipo_data or ipo_data[field] is None or ipo_data[field] == "":
                    errors.append(f"Missing required field: {field}")
            
            # Validate specific field formats
            errors.extend(self._validate_field_formats(ipo_data))
        
        return len(errors) == 0, errors
    
    def _validate_upcoming_nested_data(self, ipo_data: Dict[str, Any]) -> List[str]:
        """Validate nested upcoming IPO data structure"""
        errors = []
        
        # Check basic_info fields
        basic_info = ipo_data.get("basic_info", {})
        basic_fields = ["ipo_name", "exchange", "ipo_type"]
        for field in basic_fields:
            if field not in basic_info or basic_info[field] is None or basic_info[field] == "":
                errors.append(f"Missing required field: basic_info.{field}")
        
        # Check dates fields (only essential ones for upcoming IPOs)
        dates = ipo_data.get("dates", {})
        date_fields = ["open_date", "close_date", "listing_date"]
        for field in date_fields:
            if field not in dates or dates[field] is None or dates[field] == "":
                errors.append(f"Missing required field: dates.{field}")
        
        return errors
    
    def get_data_completeness_score(self, ipo_data: Dict[str, Any]) -> float:
        """Calculate data completeness score (0-100)"""
        if not ipo_data:
            return 0.0
        
        filled_fields = 0
        total_fields = len(self.required_fields)
        
        for field in self.required_fields:
            if field in ipo_data and ipo_data[field] and str(ipo_data[field]).strip():
                filled_fields += 1
        
        return (filled_fields / total_fields) * 100 if total_fields > 0 else 0.0
    
    def get_upcoming_data_completeness_score(self, ipo_data: Dict[str, Any]) -> float:
        """Calculate upcoming IPO data completeness score (0-100)"""
        if not ipo_data:
            return 0.0
        
        # Get upcoming IPO required fields
        upcoming_fields = []
        for category, fields in UPCOMING_IPO_FIELDS.items():
            if category != "metadata":
                upcoming_fields.extend(fields.keys())
        
        filled_fields = 0
        total_fields = len(upcoming_fields)
        
        for field in upcoming_fields:
            if field in ipo_data and ipo_data[field] and str(ipo_data[field]).strip():
                filled_fields += 1
        
        return (filled_fields / total_fields) * 100 if total_fields > 0 else 0.0
