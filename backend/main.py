#!/usr/bin/env python3
"""
IPO Data Management System - Main Entry Point
Complete backend system for IPO data scraping, lifecycle management, and automation
"""

import os
import sys
import argparse
from datetime import datetime
from loguru import logger

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def setup_logging():
    """Setup logging configuration"""
    log_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(log_dir, exist_ok=True)
    
    # Remove default logger
    logger.remove()
    
    # Add console logging
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    # Add file logging
    logger.add(
        os.path.join(log_dir, "ipo_system.log"),
        rotation="1 day",
        retention="30 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )

def run_current_ipo_scraper():
    """Run the current IPO scraper"""
    logger.info("🚀 Starting Current IPO Scraper")
    
    try:
        import asyncio
        from main_multi_source_fixed import main as run_scraper
        asyncio.run(run_scraper())
        logger.info("✅ Current IPO scraper completed successfully")
    except Exception as e:
        logger.error(f"❌ Error in current IPO scraper: {e}")
        raise

def run_lifecycle_system(mode="manual"):
    """Run the lifecycle management system"""
    logger.info(f"🚀 Starting Lifecycle System (mode: {mode})")
    
    try:
        from main_lifecycle_system import main as run_lifecycle
        # Set sys.argv to pass mode to the lifecycle system
        original_argv = sys.argv.copy()
        sys.argv = ["main_lifecycle_system.py", "--mode", mode]
        
        run_lifecycle()
        
        # Restore original argv
        sys.argv = original_argv
        logger.info("✅ Lifecycle system completed successfully")
    except Exception as e:
        logger.error(f"❌ Error in lifecycle system: {e}")
        raise

def run_field_coverage_analysis():
    """Run field coverage analysis"""
    logger.info("📊 Running Field Coverage Analysis")
    
    try:
        from tests.field_coverage_analysis import main as run_analysis
        run_analysis()
        logger.info("✅ Field coverage analysis completed successfully")
    except Exception as e:
        logger.error(f"❌ Error in field coverage analysis: {e}")
        raise

def run_tests():
    """Run all tests"""
    logger.info("🧪 Running Test Suite")
    
    try:
        from tests.test_lifecycle_system import main as run_test_suite
        run_test_suite()
        logger.info("✅ Test suite completed successfully")
    except Exception as e:
        logger.error(f"❌ Error in test suite: {e}")
        raise

def show_system_status():
    """Show system status"""
    logger.info("📊 Showing System Status")
    
    try:
        from main_lifecycle_system import main as show_status
        # Set sys.argv to show status
        original_argv = sys.argv.copy()
        sys.argv = ["main_lifecycle_system.py", "--status"]
        
        show_status()
        
        # Restore original argv
        sys.argv = original_argv
    except Exception as e:
        logger.error(f"❌ Error showing system status: {e}")
        raise

def main():
    """Main entry point for the IPO Data Management System"""
    
    # Setup logging
    setup_logging()
    
    parser = argparse.ArgumentParser(
        description="IPO Data Management System - Complete Backend Solution",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --scrape-current          # Scrape current IPOs
  python main.py --lifecycle manual        # Run lifecycle system (manual mode)
  python main.py --lifecycle scheduler     # Run lifecycle system (scheduler mode)
  python main.py --analyze                 # Run field coverage analysis
  python main.py --test                    # Run test suite
  python main.py --status                  # Show system status
  python main.py --all                     # Run all systems
        """
    )
    
    parser.add_argument("--scrape-current", action="store_true",
                       help="Run current IPO scraper")
    parser.add_argument("--lifecycle", choices=["manual", "scheduler"],
                       help="Run lifecycle management system")
    parser.add_argument("--analyze", action="store_true",
                       help="Run field coverage analysis")
    parser.add_argument("--test", action="store_true",
                       help="Run test suite")
    parser.add_argument("--status", action="store_true",
                       help="Show system status")
    parser.add_argument("--all", action="store_true",
                       help="Run all systems (scraper + lifecycle + analysis)")
    
    args = parser.parse_args()
    
    # Print banner
    print("\n" + "="*80)
    print("🚀 IPO DATA MANAGEMENT SYSTEM - BACKEND")
    print("="*80)
    print(f"📅 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📁 Working directory: {os.getcwd()}")
    print("="*80)
    
    try:
        if args.scrape_current:
            run_current_ipo_scraper()
        
        if args.lifecycle:
            run_lifecycle_system(args.lifecycle)
        
        if args.analyze:
            run_field_coverage_analysis()
        
        if args.test:
            run_tests()
        
        if args.status:
            show_system_status()
        
        if args.all:
            logger.info("🔄 Running all systems...")
            run_current_ipo_scraper()
            run_lifecycle_system("manual")
            run_field_coverage_analysis()
            logger.info("✅ All systems completed successfully")
        
        if not any([args.scrape_current, args.lifecycle, args.analyze, args.test, args.status, args.all]):
            parser.print_help()
            return
        
        print("\n" + "="*80)
        print("✅ IPO Data Management System completed successfully!")
        print("="*80)
        
    except KeyboardInterrupt:
        logger.info("🛑 System interrupted by user")
    except Exception as e:
        logger.error(f"❌ System error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
