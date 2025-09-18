import json
import os
from datetime import datetime
from typing import Dict, List, Any
from loguru import logger
from config.settings import CURRENT_IPOS_DIR, UPCOMING_IPOS_DIR, PAST_IPOS_DIR, FILE_CONFIG

class FileManager:
    """Handles all file operations for IPO data storage"""
    
    def __init__(self):
        self.current_ipos_dir = CURRENT_IPOS_DIR
        self.upcoming_ipos_dir = UPCOMING_IPOS_DIR
        self.past_ipos_dir = PAST_IPOS_DIR
        
    def save_current_ipo_list(self, ipo_list: List[Dict[str, Any]], date: str = None) -> str:
        """Save current IPO list to JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = FILE_CONFIG["current_ipo_format"].format(date=date)
        filepath = os.path.join(self.current_ipos_dir, filename)
        
        data = {
            "scraped_at": datetime.now().isoformat(),
            "total_ipos": len(ipo_list),
            "ipos": ipo_list
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved current IPO list to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving current IPO list: {e}")
            raise
    
    def save_ipo_detail(self, ipo_name: str, ipo_data: Dict[str, Any], date: str = None) -> str:
        """Save individual IPO detail to JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        # Clean ipo_name for filename
        clean_name = "".join(c for c in ipo_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        clean_name = clean_name.replace(' ', '_')
        
        filename = FILE_CONFIG["ipo_detail_format"].format(ipo_name=clean_name, date=date)
        filepath = os.path.join(self.current_ipos_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(ipo_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved IPO detail for {ipo_name} to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving IPO detail for {ipo_name}: {e}")
            raise
    
    def load_current_ipo_list(self, date: str = None) -> Dict[str, Any]:
        """Load current IPO list from JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = FILE_CONFIG["current_ipo_format"].format(date=date)
        filepath = os.path.join(self.current_ipos_dir, filename)
        
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Loaded current IPO list from {filepath}")
                return data
            else:
                logger.warning(f"File not found: {filepath}")
                return {"scraped_at": None, "total_ipos": 0, "ipos": []}
        except Exception as e:
            logger.error(f"Error loading current IPO list: {e}")
            return {"scraped_at": None, "total_ipos": 0, "ipos": []}
    
    def load_ipo_detail(self, ipo_name: str, date: str = None) -> Dict[str, Any]:
        """Load individual IPO detail from JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        clean_name = "".join(c for c in ipo_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
        clean_name = clean_name.replace(' ', '_')
        
        filename = FILE_CONFIG["ipo_detail_format"].format(ipo_name=clean_name, date=date)
        filepath = os.path.join(self.current_ipos_dir, filename)
        
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Loaded IPO detail for {ipo_name} from {filepath}")
                return data
            else:
                logger.warning(f"File not found: {filepath}")
                return {}
        except Exception as e:
            logger.error(f"Error loading IPO detail for {ipo_name}: {e}")
            return {}
    
    def save_consolidated_ipo_list(self, ipo_list: List[Dict[str, Any]], date: str = None) -> str:
        """Save consolidated IPO list with all details in a single file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = f"consolidated_ipo_list_{date}.json"
        filepath = os.path.join(self.current_ipos_dir, filename)
        
        data = {
            "scraped_at": datetime.now().isoformat(),
            "total_ipos": len(ipo_list),
            "ipos": ipo_list
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved consolidated IPO list to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving consolidated IPO list: {e}")
            raise
    
    def get_latest_ipo_list(self) -> Dict[str, Any]:
        """Get the most recent IPO list file"""
        try:
            files = [f for f in os.listdir(self.current_ipos_dir) if f.startswith("current_ipo_")]
            if not files:
                return {"scraped_at": None, "total_ipos": 0, "ipos": []}
            
            # Sort by date and get the latest
            latest_file = sorted(files)[-1]
            date = latest_file.replace("current_ipo_", "").replace(".json", "")
            return self.load_current_ipo_list(date)
        except Exception as e:
            logger.error(f"Error getting latest IPO list: {e}")
            return {"scraped_at": None, "total_ipos": 0, "ipos": []}
    
    def list_all_ipo_files(self) -> List[str]:
        """List all IPO detail files"""
        try:
            files = [f for f in os.listdir(self.current_ipos_dir) if f.startswith("ipo_") and f.endswith(".json")]
            return sorted(files)
        except Exception as e:
            logger.error(f"Error listing IPO files: {e}")
            return []
    
    def save_upcoming_ipo_list(self, ipo_list: List[Dict[str, Any]], date: str = None) -> str:
        """Save upcoming IPO list to JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = f"upcoming_ipo_list_{date}.json"
        filepath = os.path.join(self.upcoming_ipos_dir, filename)
        
        data = {
            "scraped_at": datetime.now().isoformat(),
            "total_ipos": len(ipo_list),
            "ipos": ipo_list
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved upcoming IPO list to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving upcoming IPO list: {e}")
            raise
    
    def load_upcoming_ipo_list(self, date: str = None) -> Dict[str, Any]:
        """Load upcoming IPO list from JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = f"upcoming_ipo_list_{date}.json"
        filepath = os.path.join(self.upcoming_ipos_dir, filename)
        
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Loaded upcoming IPO list from {filepath}")
                return data
            else:
                logger.warning(f"File not found: {filepath}")
                return {"scraped_at": None, "total_ipos": 0, "ipos": []}
        except Exception as e:
            logger.error(f"Error loading upcoming IPO list: {e}")
            return {"scraped_at": None, "total_ipos": 0, "ipos": []}
    
    def save_past_ipo_list(self, ipo_list: List[Dict[str, Any]], date: str = None) -> str:
        """Save past IPO list to JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = f"past_ipo_list_{date}.json"
        filepath = os.path.join(self.past_ipos_dir, filename)
        
        data = {
            "scraped_at": datetime.now().isoformat(),
            "total_ipos": len(ipo_list),
            "ipos": ipo_list
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved past IPO list to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving past IPO list: {e}")
            raise
    
    def load_past_ipo_list(self, date: str = None) -> Dict[str, Any]:
        """Load past IPO list from JSON file"""
        if date is None:
            date = datetime.now().strftime(FILE_CONFIG["date_format"])
            
        filename = f"past_ipo_list_{date}.json"
        filepath = os.path.join(self.past_ipos_dir, filename)
        
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                logger.info(f"Loaded past IPO list from {filepath}")
                return data
            else:
                logger.warning(f"File not found: {filepath}")
                return {"scraped_at": None, "total_ipos": 0, "ipos": []}
        except Exception as e:
            logger.error(f"Error loading past IPO list: {e}")
            return {"scraped_at": None, "total_ipos": 0, "ipos": []}
    
    def cleanup_old_files(self, days_to_keep: int = 30):
        """Clean up old files older than specified days"""
        try:
            cutoff_date = datetime.now().timestamp() - (days_to_keep * 24 * 60 * 60)
            
            for directory in [self.current_ipos_dir, self.upcoming_ipos_dir, self.past_ipos_dir]:
                for filename in os.listdir(directory):
                    filepath = os.path.join(directory, filename)
                    if os.path.isfile(filepath) and os.path.getmtime(filepath) < cutoff_date:
                        os.remove(filepath)
                        logger.info(f"Removed old file: {filepath}")
        except Exception as e:
            logger.error(f"Error cleaning up old files: {e}")
