#!/usr/bin/env python3
"""
IPO Lifecycle Management System - Main Orchestrator
Complete automated system for IPO lifecycle management
"""

import os
import sys
import argparse
import signal
import time
from datetime import datetime
from typing import Dict, Any
from loguru import logger

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from lifecycle.ipo_lifecycle_manager import IPOLifecycleManager
from lifecycle.scheduler import IPOLifecycleScheduler

class IPOLifecycleSystem:
    """Main orchestrator for the IPO lifecycle management system"""
    
    def __init__(self, data_dir: str = "data", run_scheduler: bool = False):
        self.data_dir = data_dir
        self.run_scheduler = run_scheduler
        self.manager = IPOLifecycleManager(data_dir)
        self.scheduler = IPOLifecycleScheduler(data_dir) if run_scheduler else None
        self.running = False
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("IPO Lifecycle System initialized")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        logger.info(f"🛑 Received signal {signum}, shutting down gracefully...")
        self.stop()
        sys.exit(0)
    
    def start(self):
        """Start the lifecycle system"""
        logger.info("🚀 Starting IPO Lifecycle System")
        
        try:
            # Run initial lifecycle update
            logger.info("🔄 Running initial lifecycle update...")
            initial_report = self.manager.run_lifecycle_update()
            logger.info(f"✅ Initial update completed: {initial_report['summary']['total_transitions']} transitions")
            
            if self.run_scheduler:
                # Start the scheduler
                self.scheduler.start_scheduler()
                self.running = True
                
                logger.info("✅ System started with scheduler")
                logger.info("📅 Scheduler will run automatically:")
                logger.info("  • Lifecycle updates every 6 hours")
                logger.info("  • Data cleanup daily at 2:00 AM")
                logger.info("  • Status checks every hour")
                logger.info("  • Weekly reports every Monday at 9:00 AM")
                
                # Keep the system running
                self._keep_alive()
            else:
                logger.info("✅ System started in manual mode")
                
        except Exception as e:
            logger.error(f"❌ Error starting system: {e}")
            raise
    
    def stop(self):
        """Stop the lifecycle system"""
        if not self.running:
            return
        
        logger.info("🛑 Stopping IPO Lifecycle System")
        
        if self.scheduler:
            self.scheduler.stop_scheduler()
        
        self.running = False
        logger.info("✅ System stopped")
    
    def _keep_alive(self):
        """Keep the system running"""
        logger.info("🔄 System running... Press Ctrl+C to stop")
        
        try:
            while self.running:
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("🛑 Keyboard interrupt received")
            self.stop()
    
    def run_manual_update(self) -> Dict[str, Any]:
        """Run a manual lifecycle update"""
        logger.info("🔄 Running manual lifecycle update")
        return self.manager.run_lifecycle_update()
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        status = {
            "system_running": self.running,
            "data_directory": self.data_dir,
            "scheduler_enabled": self.run_scheduler,
            "last_update": datetime.now().isoformat()
        }
        
        # Add lifecycle status
        status["lifecycle"] = self.manager.get_lifecycle_status()
        
        # Add scheduler status if enabled
        if self.scheduler:
            status["scheduler"] = self.scheduler.get_scheduler_status()
        
        return status
    
    def get_transition_history(self, days: int = 30) -> list:
        """Get transition history"""
        return self.manager.get_transition_history(days)
    
    def print_status_report(self):
        """Print a comprehensive status report"""
        status = self.get_system_status()
        
        print("\n" + "="*80)
        print("📊 IPO LIFECYCLE SYSTEM STATUS REPORT")
        print("="*80)
        print(f"🕐 Report Time: {status['last_update']}")
        print(f"📁 Data Directory: {status['data_directory']}")
        print(f"🔄 System Running: {'✅' if status['system_running'] else '❌'}")
        print(f"📅 Scheduler Enabled: {'✅' if status['scheduler_enabled'] else '❌'}")
        
        print(f"\n📊 IPO COUNTS:")
        lifecycle = status['lifecycle']
        print(f"  • Current IPOs: {lifecycle['current_ipos']}")
        print(f"  • Upcoming IPOs: {lifecycle['upcoming_ipos']}")
        print(f"  • Past IPOs: {lifecycle['past_ipos']}")
        
        if status['scheduler_enabled'] and 'scheduler' in status:
            scheduler = status['scheduler']
            print(f"\n📅 SCHEDULER STATUS:")
            print(f"  • Running: {'✅' if scheduler['running'] else '❌'}")
            print(f"  • Scheduled Jobs: {scheduler['scheduled_jobs']}")
            if scheduler['next_run']:
                print(f"  • Next Run: {scheduler['next_run']}")
        
        # Show recent transitions
        transitions = self.get_transition_history(days=7)
        if transitions:
            print(f"\n🔄 RECENT TRANSITIONS (Last 7 days):")
            for transition in transitions[-5:]:  # Show last 5
                print(f"  • {transition['ipo_name']}: {transition['from_state']} → {transition['to_state']}")
                print(f"    Date: {transition['transition_date']}")
                print(f"    Reason: {transition['reason']}")
        else:
            print(f"\n✅ No recent transitions")
        
        print("="*80)

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description="IPO Lifecycle Management System")
    parser.add_argument("--mode", choices=["manual", "scheduler"], default="manual",
                       help="Run mode: manual (single update) or scheduler (continuous)")
    parser.add_argument("--data-dir", default="data",
                       help="Data directory path")
    parser.add_argument("--status", action="store_true",
                       help="Show system status and exit")
    parser.add_argument("--history", type=int, metavar="DAYS",
                       help="Show transition history for last N days")
    
    args = parser.parse_args()
    
    # Setup logging
    logger.add("logs/lifecycle_system.log", rotation="1 day", retention="30 days", level="INFO")
    
    try:
        system = IPOLifecycleSystem(
            data_dir=args.data_dir,
            run_scheduler=(args.mode == "scheduler")
        )
        
        if args.status:
            # Show status and exit
            system.print_status_report()
            return
        
        if args.history:
            # Show history and exit
            transitions = system.get_transition_history(args.history)
            print(f"\n📊 TRANSITION HISTORY (Last {args.history} days):")
            print("="*60)
            for transition in transitions:
                print(f"• {transition['ipo_name']}: {transition['from_state']} → {transition['to_state']}")
                print(f"  Date: {transition['transition_date']}")
                print(f"  Reason: {transition['reason']}")
                print()
            return
        
        if args.mode == "manual":
            # Run single update
            logger.info("🔄 Running manual lifecycle update")
            report = system.run_manual_update()
            
            print("\n" + "="*80)
            print("📊 MANUAL LIFECYCLE UPDATE REPORT")
            print("="*80)
            print(f"⏱️  Execution Time: {report['execution_time']}")
            print(f"⏱️  Duration: {report['duration_seconds']:.2f} seconds")
            print(f"🔄 Total Transitions: {report['summary']['total_transitions']}")
            print(f"📈 Upcoming → Current: {report['summary']['upcoming_to_current']}")
            print(f"📉 Current → Past: {report['summary']['current_to_past']}")
            print(f"🔄 Data Updates Triggered: {report['summary']['data_updates_triggered']}")
            
            if report['transitions']:
                print("\n🔄 TRANSITIONS:")
                for transition in report['transitions']:
                    print(f"  • {transition['ipo_name']}: {transition['from_state']} → {transition['to_state']}")
                    print(f"    Reason: {transition['reason']}")
                    print(f"    Data Updated: {'✅' if transition['data_updated'] else '❌'}")
            else:
                print("\n✅ No transitions needed")
            
            print("="*80)
            
        else:
            # Run with scheduler
            system.start()
            
    except KeyboardInterrupt:
        logger.info("🛑 Interrupted by user")
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
