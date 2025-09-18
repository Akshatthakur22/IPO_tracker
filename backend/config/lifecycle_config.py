#!/usr/bin/env python3
"""
IPO Lifecycle Management System Configuration
"""

from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class LifecycleConfig:
    """Configuration for the IPO lifecycle management system"""
    
    # Data directories
    data_dir: str = "data"
    current_dir: str = "data/current_ipos"
    upcoming_dir: str = "data/upcoming_ipos"
    past_dir: str = "data/past_ipos"
    archive_dir: str = "data/archives"
    logs_dir: str = "data/logs"
    reports_dir: str = "data/reports"
    
    # Scheduler settings
    lifecycle_update_interval_hours: int = 6
    data_cleanup_time: str = "02:00"  # Daily at 2 AM
    status_check_interval_hours: int = 1
    weekly_report_time: str = "09:00"  # Monday at 9 AM
    weekly_report_day: str = "monday"
    
    # Data retention settings
    archive_after_days: int = 7
    log_retention_days: int = 30
    temp_file_retention_days: int = 1
    
    # Transition settings
    past_transition_delay_days: int = 1  # Days after close date to move to past
    
    # Scraper settings
    enable_auto_scraping: bool = True
    scraper_timeout_seconds: int = 300
    max_retry_attempts: int = 3
    
    # Notification settings
    enable_notifications: bool = False
    notification_webhook_url: str = ""
    notification_email: str = ""
    
    # Performance settings
    max_concurrent_scrapers: int = 3
    request_delay_seconds: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "data_directories": {
                "data_dir": self.data_dir,
                "current_dir": self.current_dir,
                "upcoming_dir": self.upcoming_dir,
                "past_dir": self.past_dir,
                "archive_dir": self.archive_dir,
                "logs_dir": self.logs_dir,
                "reports_dir": self.reports_dir
            },
            "scheduler": {
                "lifecycle_update_interval_hours": self.lifecycle_update_interval_hours,
                "data_cleanup_time": self.data_cleanup_time,
                "status_check_interval_hours": self.status_check_interval_hours,
                "weekly_report_time": self.weekly_report_time,
                "weekly_report_day": self.weekly_report_day
            },
            "data_retention": {
                "archive_after_days": self.archive_after_days,
                "log_retention_days": self.log_retention_days,
                "temp_file_retention_days": self.temp_file_retention_days
            },
            "transitions": {
                "past_transition_delay_days": self.past_transition_delay_days
            },
            "scraper": {
                "enable_auto_scraping": self.enable_auto_scraping,
                "scraper_timeout_seconds": self.scraper_timeout_seconds,
                "max_retry_attempts": self.max_retry_attempts
            },
            "notifications": {
                "enable_notifications": self.enable_notifications,
                "notification_webhook_url": self.notification_webhook_url,
                "notification_email": self.notification_email
            },
            "performance": {
                "max_concurrent_scrapers": self.max_concurrent_scrapers,
                "request_delay_seconds": self.request_delay_seconds
            }
        }
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'LifecycleConfig':
        """Create config from dictionary"""
        return cls(
            data_dir=config_dict.get("data_directories", {}).get("data_dir", "data"),
            current_dir=config_dict.get("data_directories", {}).get("current_dir", "data/current_ipos"),
            upcoming_dir=config_dict.get("data_directories", {}).get("upcoming_dir", "data/upcoming_ipos"),
            past_dir=config_dict.get("data_directories", {}).get("past_dir", "data/past_ipos"),
            archive_dir=config_dict.get("data_directories", {}).get("archive_dir", "data/archives"),
            logs_dir=config_dict.get("data_directories", {}).get("logs_dir", "data/logs"),
            reports_dir=config_dict.get("data_directories", {}).get("reports_dir", "data/reports"),
            
            lifecycle_update_interval_hours=config_dict.get("scheduler", {}).get("lifecycle_update_interval_hours", 6),
            data_cleanup_time=config_dict.get("scheduler", {}).get("data_cleanup_time", "02:00"),
            status_check_interval_hours=config_dict.get("scheduler", {}).get("status_check_interval_hours", 1),
            weekly_report_time=config_dict.get("scheduler", {}).get("weekly_report_time", "09:00"),
            weekly_report_day=config_dict.get("scheduler", {}).get("weekly_report_day", "monday"),
            
            archive_after_days=config_dict.get("data_retention", {}).get("archive_after_days", 7),
            log_retention_days=config_dict.get("data_retention", {}).get("log_retention_days", 30),
            temp_file_retention_days=config_dict.get("data_retention", {}).get("temp_file_retention_days", 1),
            
            past_transition_delay_days=config_dict.get("transitions", {}).get("past_transition_delay_days", 1),
            
            enable_auto_scraping=config_dict.get("scraper", {}).get("enable_auto_scraping", True),
            scraper_timeout_seconds=config_dict.get("scraper", {}).get("scraper_timeout_seconds", 300),
            max_retry_attempts=config_dict.get("scraper", {}).get("max_retry_attempts", 3),
            
            enable_notifications=config_dict.get("notifications", {}).get("enable_notifications", False),
            notification_webhook_url=config_dict.get("notifications", {}).get("notification_webhook_url", ""),
            notification_email=config_dict.get("notifications", {}).get("notification_email", ""),
            
            max_concurrent_scrapers=config_dict.get("performance", {}).get("max_concurrent_scrapers", 3),
            request_delay_seconds=config_dict.get("performance", {}).get("request_delay_seconds", 1.0)
        )

# Default configuration
DEFAULT_CONFIG = LifecycleConfig()

# Production configuration
PRODUCTION_CONFIG = LifecycleConfig(
    lifecycle_update_interval_hours=4,  # More frequent updates
    status_check_interval_hours=1,
    archive_after_days=14,  # Keep data longer
    log_retention_days=90,  # Keep logs longer
    enable_notifications=True,
    max_concurrent_scrapers=5,
    request_delay_seconds=0.5  # Faster requests
)

# Development configuration
DEVELOPMENT_CONFIG = LifecycleConfig(
    lifecycle_update_interval_hours=12,  # Less frequent updates
    status_check_interval_hours=2,
    archive_after_days=3,  # Clean up faster
    log_retention_days=7,  # Keep logs shorter
    enable_notifications=False,
    max_concurrent_scrapers=2,
    request_delay_seconds=2.0  # Slower requests
)
