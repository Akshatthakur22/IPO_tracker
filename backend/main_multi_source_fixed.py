#!/usr/bin/env python3
"""
Multi-Source IPO Data Scraper - CORRECTED VERSION
Gets IPO list ONLY from Zerodha (core source), then fills missing data from other sources
"""

import sys
import asyncio
import time
from datetime import datetime
from typing import List, Dict, Any
from loguru import logger
from scrapers import (
    ZerodhaScraper, GrowwScraper, ScreenerScraper, 
    ChittorgarhScraper, MoneyControlScraper, AngelOneScraper
)
from utils.data_merger import DataMerger
from utils.data_validator import DataValidator
from utils.data_cleaner import DataCleaner
from utils.file_manager import FileManager
from utils.data_inference import DataInference
from config import CURRENT_IPO_FIELDS

class MultiSourceIPOScraper:
    """Multi-source IPO scraping application - CORRECTED APPROACH"""
    
    def __init__(self):
        # Initialize components
        self.data_merger = DataMerger()
        self.data_validator = DataValidator()
        self.data_cleaner = DataCleaner()
        self.file_manager = FileManager()
        self.data_inference = DataInference()  # NEW - Phase 2
        
        # Initialize scrapers
        self.scrapers = {
            'zerodha': ZerodhaScraper(),
            'groww': GrowwScraper(),
            'screener': ScreenerScraper(),
            'chittorgarh': ChittorgarhScraper(),
            'moneycontrol': MoneyControlScraper(),
            'angel_one': AngelOneScraper()
        }
        
        # Setup logging
        logger.add(
            "logs/multi_source_ipo_scraper.log",
            rotation="1 day",
            retention="30 days",
            level="INFO",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
        )
    
    async def run(self):
        """Main execution method - CORRECTED APPROACH"""
        logger.info("Starting CORRECTED multi-source IPO scraping process")
        logger.info("🎯 APPROACH: Get IPO list from Zerodha ONLY, fill missing data from other sources")
        
        try:
            # Step 1: Get IPO list ONLY from Zerodha (core source)
            ipo_list = await self._get_core_ipo_list()
            
            if not ipo_list:
                logger.warning("No current IPOs found from Zerodha")
                return
            
            logger.info(f"✅ Found {len(ipo_list)} CURRENT IPOs from Zerodha (core source)")
            
            # Step 2: Process each IPO and fill missing data from other sources
            successful_scrapes = 0
            failed_scrapes = 0
            consolidated_ipo_list = []
            
            for ipo in ipo_list:
                # Handle both old flat structure and new nested structure
                if 'basic_info' in ipo and 'ipo_name' in ipo['basic_info']:
                    ipo_name = ipo['basic_info']['ipo_name']
                else:
                    ipo_name = ipo.get('ipo_name', 'Unknown')
                logger.info(f"Processing IPO: {ipo_name}")
                
                try:
                    # Get detailed data from all sources for this IPO
                    sources_data = await self._get_detailed_ipo_data(ipo)
                    
                    if sources_data:
                        # Create structured JSON format
                        # Merge data from all sources
                        structured_data = self.data_merger.merge_ipo_data(ipo_name, sources_data)
                        
                        # PHASE 3.5: Clean and validate data quality
                        logger.info(f"🧹 Cleaning and validating data quality...")
                        cleaned_data = self.data_cleaner.clean_ipo_data(structured_data)
                        
                        # PHASE 2: Apply data inference for missing fields
                        logger.info(f"🔮 Applying data inference for missing fields...")
                        inferred_data = self.data_inference.infer_missing_data(cleaned_data)
                        if inferred_data:
                            # Merge inferred data into cleaned data
                            for category, fields in inferred_data.items():
                                if isinstance(fields, dict):
                                    for field, value in fields.items():
                                        if category not in cleaned_data:
                                            cleaned_data[category] = {}
                                        if not cleaned_data[category].get(field):
                                            cleaned_data[category][field] = value
                                            logger.info(f"  ✅ Inferred {category}.{field}: {value}")
                        
                        # Validate data
                        is_valid, errors = self.data_validator.validate_ipo_data(cleaned_data)
                        
                        if is_valid:
                            consolidated_ipo_list.append(cleaned_data)
                            successful_scrapes += 1
                            logger.success(f"Successfully processed {ipo_name}")
                        else:
                            logger.warning(f"Validation failed for {ipo_name}: {errors}")
                            # Add anyway with validation errors noted
                            cleaned_data['validation_errors'] = errors
                            consolidated_ipo_list.append(cleaned_data)
                            failed_scrapes += 1
                    else:
                        logger.error(f"Failed to get detailed data for {ipo_name}")
                        failed_scrapes += 1
                        
                except Exception as e:
                    logger.error(f"Error processing {ipo_name}: {e}")
                    failed_scrapes += 1
                
                # Add delay between IPOs
                await asyncio.sleep(2)
            
            # Step 3: Save consolidated IPO list
            if consolidated_ipo_list:
                self.file_manager.save_consolidated_ipo_list(consolidated_ipo_list)
            
            # Step 4: Log final statistics
            total_ipos = len(ipo_list)
            logger.info(f"Multi-source scraping completed!")
            logger.info(f"Total IPOs processed: {total_ipos}")
            logger.info(f"Successful scrapes: {successful_scrapes}")
            logger.info(f"Failed scrapes: {failed_scrapes}")
            logger.info(f"Success rate: {(successful_scrapes/total_ipos*100):.1f}%" if total_ipos > 0 else "N/A")
            
        except Exception as e:
            logger.error(f"Error in main scraping process: {e}")
            raise
    
    async def _get_core_ipo_list(self) -> List[Dict[str, Any]]:
        """Get IPO list ONLY from Zerodha (core source) - LIFELONG OPERATION"""
        logger.info("🎯 Getting IPO list from Zerodha ONLY (core source) - LIFELONG OPERATION")
        
        try:
            zerodha_ipos = self.scrapers['zerodha'].get_current_ipo_list()
            if zerodha_ipos:
                for ipo in zerodha_ipos:
                    ipo['data_source'] = 'Zerodha'
                
                # Log IPO names for monitoring
                ipo_names = []
                for ipo in zerodha_ipos:
                    if 'basic_info' in ipo and 'ipo_name' in ipo['basic_info']:
                        ipo_names.append(ipo['basic_info']['ipo_name'])
                    elif 'ipo_name' in ipo:
                        ipo_names.append(ipo['ipo_name'])
                
                logger.info(f"✅ Found {len(zerodha_ipos)} CURRENT IPOs from Zerodha")
                logger.info(f"📊 Current live IPOs: {ipo_names}")
                return zerodha_ipos
            else:
                logger.warning("❌ No current IPOs found from Zerodha - this is normal if no IPOs are currently live")
                return []
        except Exception as e:
            logger.error(f"❌ Error scraping from Zerodha: {e}")
            logger.error("This could be due to website changes or network issues")
            return []
    
    async def _get_detailed_ipo_data(self, ipo: Dict[str, Any]) -> Dict[str, Dict]:
        """Get detailed data for a specific IPO from all sources"""
        # Handle both old flat structure and new nested structure
        if 'basic_info' in ipo and 'ipo_name' in ipo['basic_info']:
            ipo_name = ipo['basic_info']['ipo_name']
        else:
            ipo_name = ipo.get('ipo_name', '')
        
        # Start with Zerodha data (core source)
        enhanced_zerodha_data = self._enhance_zerodha_data(ipo.copy())
        
        # Now try to fill missing data from other sources
        logger.info(f"🔍 Filling missing data for {ipo_name} from other sources...")
        
        # Get detailed data from other sources
        detailed_data = {}
        
        # 1. Get subscription data from Groww
        logger.info(f"  📈 Getting subscription data from Groww...")
        groww_data = self.scrapers['groww'].get_ipo_details(ipo)
        if groww_data:
            detailed_data['groww'] = groww_data
            logger.info(f"  ✅ Got subscription data from Groww")
        else:
            logger.warning(f"  ⚠️ No subscription data from Groww")
        
        # 2. Get financial data from Angel One (NEW - Phase 2)
        logger.info(f"  💰 Getting financial data from Angel One...")
        angel_one_data = self.scrapers['angel_one'].get_ipo_details(ipo)
        if angel_one_data:
            detailed_data['angel_one'] = angel_one_data
            logger.info(f"  ✅ Got financial data from Angel One")
        else:
            logger.warning(f"  ⚠️ No financial data from Angel One")
        
        # 3. Get financial data from Screener.in (fallback)
        logger.info(f"  📊 Getting financial data from Screener.in...")
        screener_data = self.scrapers['screener'].get_ipo_details(ipo)
        if screener_data:
            detailed_data['screener'] = screener_data
            logger.info(f"  ✅ Got financial data from Screener.in")
        else:
            logger.warning(f"  ⚠️ No financial data from Screener.in")
        
        # 4. Get company details from Chittorgarh
        logger.info(f"  🏢 Getting company details from Chittorgarh...")
        chittorgarh_data = self.scrapers['chittorgarh'].get_ipo_details(ipo)
        if chittorgarh_data:
            detailed_data['chittorgarh'] = chittorgarh_data
            logger.info(f"  ✅ Got company details from Chittorgarh")
        else:
            logger.warning(f"  ⚠️ No company details from Chittorgarh")
        
        # 5. Get investor info from MoneyControl
        logger.info(f"  💰 Getting investor info from MoneyControl...")
        moneycontrol_data = self.scrapers['moneycontrol'].get_ipo_details(ipo)
        if moneycontrol_data:
            detailed_data['moneycontrol'] = moneycontrol_data
            logger.info(f"  ✅ Got investor info from MoneyControl")
        else:
            logger.warning(f"  ⚠️ No investor info from MoneyControl")
        
        # Merge all data sources
        sources_data = {
            'zerodha': enhanced_zerodha_data,
            'groww': detailed_data.get('groww', {}),
            'angel_one': detailed_data.get('angel_one', {}),
            'screener': detailed_data.get('screener', {}),
            'chittorgarh': detailed_data.get('chittorgarh', {}),
            'moneycontrol': detailed_data.get('moneycontrol', {})
        }
        
        return sources_data
    
    def _enhance_zerodha_data(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance Zerodha data with additional fields we can infer"""
        enhanced_data = ipo_data.copy()
        
        # Add exchange based on IPO type
        if enhanced_data.get('ipo_type'):
            if 'SME' in enhanced_data['ipo_type'].upper():
                enhanced_data['exchange'] = 'BSE SME'
            else:
                enhanced_data['exchange'] = 'NSE/BSE'
        
        # Add missing dates if we have some
        if enhanced_data.get('close_date') and not enhanced_data.get('open_date'):
            # If we have close date but no open date, estimate open date
            try:
                from datetime import datetime, timedelta
                close_date = datetime.strptime(enhanced_data['close_date'], '%Y-%m-%d')
                # Assume IPO is open for 3-5 days
                open_date = close_date - timedelta(days=4)
                enhanced_data['open_date'] = open_date.strftime('%Y-%m-%d')
            except:
                pass
        
        # Add basic pricing info if missing
        if enhanced_data.get('price_band') and not enhanced_data.get('lot_size'):
            # For SME IPOs, lot size is usually 1000 shares
            if enhanced_data.get('ipo_type') and 'SME' in enhanced_data['ipo_type'].upper():
                enhanced_data['lot_size'] = 1000
            else:
                enhanced_data['lot_size'] = 100  # Default for mainboard
        
        # Add issue size estimate if missing
        if enhanced_data.get('price_band') and not enhanced_data.get('issue_size'):
            # This is a rough estimate - in real implementation, we'd need to scrape detail pages
            enhanced_data['issue_size'] = "To be announced"
        
        return enhanced_data

async def main():
    """Main entry point"""
    try:
        scraper = MultiSourceIPOScraper()
        await scraper.run()
        logger.info("✅ CORRECTED multi-source IPO scraping process completed successfully")
    except KeyboardInterrupt:
        logger.info("Scraping process interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
