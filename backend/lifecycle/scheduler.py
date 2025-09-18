#!/usr/bin/env python3
"""
IPO Lifecycle Scheduler
Automated scheduling system for IPO lifecycle management
"""

import os
import time
import schedule
import threading
from datetime import datetime, timedelta
from typing import Dict, Any
from loguru import logger
from .ipo_lifecycle_manager import IPOLifecycleManager

class IPOLifecycleScheduler:
    """Scheduled execution system for IPO lifecycle management"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.manager = IPOLifecycleManager(data_dir)
        self.running = False
        self.scheduler_thread = None
        
        # Configure logging
        self._setup_logging()
        
        logger.info("IPO Lifecycle Scheduler initialized")
    
    def _setup_logging(self):
        """Setup logging for the scheduler"""
        log_dir = os.path.join(self.data_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        
        # Add file logging
        log_file = os.path.join(log_dir, f"lifecycle_scheduler_{datetime.now().strftime('%Y%m%d')}.log")
        logger.add(log_file, rotation="1 day", retention="30 days", level="INFO")
    
    def start_scheduler(self):
        """Start the automated scheduler"""
        if self.running:
            logger.warning("Scheduler is already running")
            return
        
        logger.info("🚀 Starting IPO Lifecycle Scheduler")
        
        # Schedule tasks
        self._schedule_tasks()
        
        # Start scheduler in a separate thread
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("✅ Scheduler started successfully")
    
    def stop_scheduler(self):
        """Stop the automated scheduler"""
        if not self.running:
            logger.warning("Scheduler is not running")
            return
        
        logger.info("🛑 Stopping IPO Lifecycle Scheduler")
        self.running = False
        
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        
        logger.info("✅ Scheduler stopped")
    
    def _schedule_tasks(self):
        """Schedule all lifecycle tasks"""
        # Run lifecycle update every 6 hours
        schedule.every(6).hours.do(self._run_lifecycle_update)
        
        # Run data cleanup daily at 2 AM
        schedule.every().day.at("02:00").do(self._run_data_cleanup)
        
        # Run status check every hour
        schedule.every().hour.do(self._run_status_check)
        
        # Run weekly report every Monday at 9 AM
        schedule.every().monday.at("09:00").do(self._run_weekly_report)
        
        logger.info("📅 Scheduled tasks configured:")
        logger.info("  • Lifecycle update: Every 6 hours")
        logger.info("  • Data cleanup: Daily at 2:00 AM")
        logger.info("  • Status check: Every hour")
        logger.info("  • Weekly report: Every Monday at 9:00 AM")
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        logger.info("🔄 Scheduler loop started")
        
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except Exception as e:
                logger.error(f"❌ Error in scheduler loop: {e}")
                time.sleep(60)  # Wait before retrying
    
    def _run_lifecycle_update(self):
        """Run the lifecycle update process"""
        logger.info("🔄 Running scheduled lifecycle update")
        
        try:
            report = self.manager.run_lifecycle_update()
            
            # Log summary
            logger.info(f"✅ Lifecycle update completed:")
            logger.info(f"  • Transitions: {report['summary']['total_transitions']}")
            logger.info(f"  • Duration: {report['duration_seconds']:.2f}s")
            
            # Save report
            self._save_execution_report("lifecycle_update", report)
            
        except Exception as e:
            logger.error(f"❌ Error in lifecycle update: {e}")
            self._save_error_report("lifecycle_update", str(e))
    
    def _run_data_cleanup(self):
        """Run data cleanup and archiving"""
        logger.info("🧹 Running scheduled data cleanup")
        
        try:
            # Archive old data
            self.manager._archive_old_data()
            
            # Clean up old log files
            self._cleanup_old_logs()
            
            # Clean up temporary files
            self._cleanup_temp_files()
            
            logger.info("✅ Data cleanup completed")
            
        except Exception as e:
            logger.error(f"❌ Error in data cleanup: {e}")
            self._save_error_report("data_cleanup", str(e))
    
    def _run_status_check(self):
        """Run status check and health monitoring"""
        logger.info("🔍 Running status check")
        
        try:
            status = self.manager.get_lifecycle_status()
            
            # Check for any issues
            issues = []
            if status["current_ipos"] == 0:
                issues.append("No current IPOs found")
            if status["upcoming_ipos"] == 0:
                issues.append("No upcoming IPOs found")
            
            if issues:
                logger.warning(f"⚠️ Status check found issues: {', '.join(issues)}")
            else:
                logger.info("✅ Status check passed - all systems healthy")
            
            # Save status
            self._save_status_report(status, issues)
            
        except Exception as e:
            logger.error(f"❌ Error in status check: {e}")
            self._save_error_report("status_check", str(e))
    
    def _run_weekly_report(self):
        """Generate weekly report"""
        logger.info("📊 Generating weekly report")
        
        try:
            # Get transition history for the last week
            transitions = self.manager.get_transition_history(days=7)
            
            # Get current status
            status = self.manager.get_lifecycle_status()
            
            # Generate report
            report = {
                "report_date": datetime.now().isoformat(),
                "period": "7 days",
                "current_status": status,
                "transitions": transitions,
                "summary": {
                    "total_transitions": len(transitions),
                    "upcoming_to_current": len([t for t in transitions if t["to_state"] == "current"]),
                    "current_to_past": len([t for t in transitions if t["to_state"] == "past"])
                }
            }
            
            # Save report
            self._save_execution_report("weekly_report", report)
            
            logger.info(f"✅ Weekly report generated: {len(transitions)} transitions in the last week")
            
        except Exception as e:
            logger.error(f"❌ Error generating weekly report: {e}")
            self._save_error_report("weekly_report", str(e))
    
    def _cleanup_old_logs(self):
        """Clean up old log files"""
        log_dir = os.path.join(self.data_dir, "logs")
        if not os.path.exists(log_dir):
            return
        
        cutoff_date = datetime.now() - timedelta(days=30)
        
        for filename in os.listdir(log_dir):
            if filename.endswith(".log"):
                filepath = os.path.join(log_dir, filename)
                file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
                
                if file_time < cutoff_date:
                    os.remove(filepath)
                    logger.info(f"🗑️ Removed old log file: {filename}")
    
    def _cleanup_temp_files(self):
        """Clean up temporary files"""
        temp_dir = os.path.join(self.data_dir, "temp")
        if not os.path.exists(temp_dir):
            return
        
        cutoff_date = datetime.now() - timedelta(days=1)
        
        for filename in os.listdir(temp_dir):
            filepath = os.path.join(temp_dir, filename)
            file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
            
            if file_time < cutoff_date:
                os.remove(filepath)
                logger.info(f"🗑️ Removed temp file: {filename}")
    
    def _save_execution_report(self, task_name: str, report: Dict[str, Any]):
        """Save execution report"""
        reports_dir = os.path.join(self.data_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{task_name}_{timestamp}.json"
        filepath = os.path.join(reports_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            import json
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📄 Report saved: {filename}")
    
    def _save_error_report(self, task_name: str, error: str):
        """Save error report"""
        reports_dir = os.path.join(self.data_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{task_name}_error_{timestamp}.json"
        filepath = os.path.join(reports_dir, filename)
        
        error_report = {
            "task_name": task_name,
            "error_time": datetime.now().isoformat(),
            "error": error
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            import json
            json.dump(error_report, f, indent=2, ensure_ascii=False)
        
        logger.error(f"📄 Error report saved: {filename}")
    
    def _save_status_report(self, status: Dict[str, Any], issues: list):
        """Save status report"""
        reports_dir = os.path.join(self.data_dir, "reports")
        os.makedirs(reports_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"status_check_{timestamp}.json"
        filepath = os.path.join(reports_dir, filename)
        
        status_report = {
            "check_time": datetime.now().isoformat(),
            "status": status,
            "issues": issues,
            "healthy": len(issues) == 0
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            import json
            json.dump(status_report, f, indent=2, ensure_ascii=False)
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get current scheduler status"""
        return {
            "running": self.running,
            "scheduled_jobs": len(schedule.jobs),
            "next_run": str(schedule.next_run()) if schedule.jobs else None,
            "last_update": datetime.now().isoformat()
        }
    
    def run_manual_update(self) -> Dict[str, Any]:
        """Run a manual lifecycle update"""
        logger.info("🔄 Running manual lifecycle update")
        
        try:
            report = self.manager.run_lifecycle_update()
            self._save_execution_report("manual_update", report)
            return report
        except Exception as e:
            logger.error(f"❌ Error in manual update: {e}")
            self._save_error_report("manual_update", str(e))
            raise

def main():
    """Main function for testing the scheduler"""
    logger.info("🚀 Starting IPO Lifecycle Scheduler Test")
    
    scheduler = IPOLifecycleScheduler()
    
    # Test manual update
    logger.info("🔄 Testing manual update...")
    report = scheduler.run_manual_update()
    
    print("\n" + "="*80)
    print("📊 MANUAL UPDATE REPORT")
    print("="*80)
    print(f"⏱️  Execution Time: {report['execution_time']}")
    print(f"⏱️  Duration: {report['duration_seconds']:.2f} seconds")
    print(f"🔄 Total Transitions: {report['summary']['total_transitions']}")
    
    if report['transitions']:
        print("\n🔄 TRANSITIONS:")
        for transition in report['transitions']:
            print(f"  • {transition['ipo_name']}: {transition['from_state']} → {transition['to_state']}")
    else:
        print("\n✅ No transitions needed")
    
    print("="*80)
    
    # Test scheduler status
    status = scheduler.get_scheduler_status()
    print(f"\n📊 Scheduler Status: {status}")

if __name__ == "__main__":
    main()
