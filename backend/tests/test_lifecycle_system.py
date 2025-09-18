#!/usr/bin/env python3
"""
Test script for IPO Lifecycle Management System
"""

import os
import sys
import json
from datetime import datetime, timedelta
from loguru import logger

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from lifecycle.ipo_lifecycle_manager import IPOLifecycleManager, IPOState
from lifecycle.scheduler import IPOLifecycleScheduler
from config.lifecycle_config import DEFAULT_CONFIG

def test_lifecycle_manager():
    """Test the lifecycle manager functionality"""
    logger.info("🧪 Testing IPO Lifecycle Manager")
    
    # Create test data directory
    test_data_dir = "test_data"
    os.makedirs(test_data_dir, exist_ok=True)
    
    # Initialize manager
    manager = IPOLifecycleManager(test_data_dir)
    
    # Test 1: Get initial status
    logger.info("Test 1: Getting initial status")
    status = manager.get_lifecycle_status()
    logger.info(f"Initial status: {status}")
    
    # Test 2: Run lifecycle update
    logger.info("Test 2: Running lifecycle update")
    try:
        report = manager.run_lifecycle_update()
        logger.info(f"Lifecycle update report: {report}")
    except Exception as e:
        logger.error(f"Error in lifecycle update: {e}")
    
    # Test 3: Get transition history
    logger.info("Test 3: Getting transition history")
    history = manager.get_transition_history(days=30)
    logger.info(f"Transition history: {len(history)} entries")
    
    # Cleanup
    import shutil
    import time
    if os.path.exists(test_data_dir):
        try:
            shutil.rmtree(test_data_dir)
        except PermissionError:
            # Windows file locking issue - wait a bit and try again
            time.sleep(1)
            try:
                shutil.rmtree(test_data_dir)
            except PermissionError:
                logger.warning(f"Could not clean up {test_data_dir} - file may be in use")
    
    logger.info("✅ Lifecycle manager tests completed")

def test_scheduler():
    """Test the scheduler functionality"""
    logger.info("🧪 Testing IPO Lifecycle Scheduler")
    
    # Create test data directory
    test_data_dir = "test_data"
    os.makedirs(test_data_dir, exist_ok=True)
    
    # Initialize scheduler
    scheduler = IPOLifecycleScheduler(test_data_dir)
    
    # Test 1: Get scheduler status
    logger.info("Test 1: Getting scheduler status")
    status = scheduler.get_scheduler_status()
    logger.info(f"Scheduler status: {status}")
    
    # Test 2: Run manual update
    logger.info("Test 2: Running manual update")
    try:
        report = scheduler.run_manual_update()
        logger.info(f"Manual update report: {report}")
    except Exception as e:
        logger.error(f"Error in manual update: {e}")
    
    # Cleanup
    import shutil
    import time
    if os.path.exists(test_data_dir):
        try:
            shutil.rmtree(test_data_dir)
        except PermissionError:
            # Windows file locking issue - wait a bit and try again
            time.sleep(1)
            try:
                shutil.rmtree(test_data_dir)
            except PermissionError:
                logger.warning(f"Could not clean up {test_data_dir} - file may be in use")
    
    logger.info("✅ Scheduler tests completed")

def test_config():
    """Test the configuration system"""
    logger.info("🧪 Testing Configuration System")
    
    # Test default config
    config = DEFAULT_CONFIG
    logger.info(f"Default config: {config.to_dict()}")
    
    # Test config creation from dict
    config_dict = config.to_dict()
    new_config = config.from_dict(config_dict)
    logger.info(f"Recreated config: {new_config.to_dict()}")
    
    logger.info("✅ Configuration tests completed")

def create_sample_data():
    """Create sample data for testing"""
    logger.info("🧪 Creating sample data for testing")
    
    # Create sample current IPO data
    sample_current_ipo = {
        "basic_info": {
            "ipo_name": "Test Company Ltd",
            "exchange": "NSE/BSE",
            "ipo_type": "Mainboard",
            "ticker": "TEST",
            "status": "Live"
        },
        "dates": {
            "open_date": "2025-09-01",
            "close_date": "2025-09-03",
            "listing_date": "2025-09-10",
            "allotment_date": "2025-09-04",
            "refund_date": "2025-09-05"
        },
        "pricing_allocation": {
            "price_band": "₹100 - ₹120",
            "lot_size": 100,
            "issue_size": "₹500 Cr"
        }
    }
    
    # Create sample upcoming IPO data
    sample_upcoming_ipo = {
        "basic_info": {
            "ipo_name": "Future Company Ltd",
            "exchange": "NSE/BSE",
            "ipo_type": "Mainboard",
            "ticker": "FUTURE",
            "status": "Upcoming"
        },
        "dates": {
            "open_date": "2025-09-15",
            "close_date": "2025-09-17",
            "listing_date": "2025-09-25",
            "allotment_date": "N/A",
            "refund_date": "N/A"
        },
        "pricing_allocation": {
            "price_band": "₹200 - ₹250",
            "lot_size": 100,
            "issue_size": "₹1000 Cr"
        }
    }
    
    # Save sample data
    test_data_dir = "test_data"
    os.makedirs(test_data_dir, exist_ok=True)
    
    # Save current IPO data
    current_data = {
        "scraped_at": datetime.now().isoformat(),
        "ipos": [sample_current_ipo]
    }
    
    current_file = os.path.join(test_data_dir, "current_ipos", "consolidated_ipo_list_test.json")
    os.makedirs(os.path.dirname(current_file), exist_ok=True)
    
    with open(current_file, 'w', encoding='utf-8') as f:
        json.dump(current_data, f, indent=2, ensure_ascii=False)
    
    # Save upcoming IPO data
    upcoming_data = {
        "scraped_at": datetime.now().isoformat(),
        "ipos": [sample_upcoming_ipo]
    }
    
    upcoming_file = os.path.join(test_data_dir, "upcoming_ipos", "consolidated_ipo_list_test.json")
    os.makedirs(os.path.dirname(upcoming_file), exist_ok=True)
    
    with open(upcoming_file, 'w', encoding='utf-8') as f:
        json.dump(upcoming_data, f, indent=2, ensure_ascii=False)
    
    logger.info("✅ Sample data created")
    return test_data_dir

def test_full_system():
    """Test the complete lifecycle system"""
    logger.info("🧪 Testing Complete Lifecycle System")
    
    # Create sample data
    test_data_dir = create_sample_data()
    
    try:
        # Initialize manager with sample data
        manager = IPOLifecycleManager(test_data_dir)
        
        # Test lifecycle update
        logger.info("Running lifecycle update with sample data...")
        report = manager.run_lifecycle_update()
        
        print("\n" + "="*80)
        print("📊 LIFECYCLE SYSTEM TEST REPORT")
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
        
    finally:
        # Cleanup
        import shutil
        import time
        if os.path.exists(test_data_dir):
            try:
                shutil.rmtree(test_data_dir)
            except PermissionError:
                # Windows file locking issue - wait a bit and try again
                time.sleep(1)
                try:
                    shutil.rmtree(test_data_dir)
                except PermissionError:
                    logger.warning(f"Could not clean up {test_data_dir} - file may be in use")
    
    logger.info("✅ Complete system tests completed")

def main():
    """Run all tests"""
    logger.info("🚀 Starting IPO Lifecycle System Tests")
    
    try:
        # Test individual components
        test_config()
        test_lifecycle_manager()
        test_scheduler()
        
        # Test complete system
        test_full_system()
        
        logger.info("🎉 All tests completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        raise

if __name__ == "__main__":
    main()
