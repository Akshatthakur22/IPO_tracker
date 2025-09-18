#!/usr/bin/env python3
"""
IPO Lifecycle Management System
Automatically manages IPO state transitions and data updates
"""

import os
import json
import shutil
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from loguru import logger
from dataclasses import dataclass
from enum import Enum

class IPOState(Enum):
    """IPO lifecycle states"""
    UPCOMING = "upcoming"
    CURRENT = "current"
    PAST = "past"

@dataclass
class IPOTransition:
    """Represents an IPO state transition"""
    ipo_name: str
    from_state: IPOState
    to_state: IPOState
    transition_date: datetime
    reason: str
    data_updated: bool = False

class IPOLifecycleManager:
    """Manages IPO lifecycle transitions and data updates"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.current_dir = os.path.join(data_dir, "current_ipos")
        self.upcoming_dir = os.path.join(data_dir, "upcoming_ipos")
        self.past_dir = os.path.join(data_dir, "past_ipos")
        self.archive_dir = os.path.join(data_dir, "archives")
        
        # Create directories if they don't exist
        for directory in [self.current_dir, self.upcoming_dir, self.past_dir, self.archive_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Initialize transition log
        self.transition_log = []
        
        logger.info("IPO Lifecycle Manager initialized")
    
    def run_lifecycle_update(self) -> Dict[str, Any]:
        """Run the complete lifecycle update process"""
        logger.info("🚀 Starting IPO Lifecycle Update Process")
        
        start_time = datetime.now()
        transitions = []
        
        try:
            # Step 1: Load current data
            current_ipos = self._load_ipo_data("current")
            upcoming_ipos = self._load_ipo_data("upcoming")
            past_ipos = self._load_ipo_data("past")
            
            logger.info(f"Loaded {len(current_ipos)} current, {len(upcoming_ipos)} upcoming, {len(past_ipos)} past IPOs")
            
            # Step 2: Move closed IPOs from old files to past
            logger.info("📦 Moving closed IPOs from old files to past")
            moved_to_past = self._move_closed_ipos_from_old_files()
            if moved_to_past:
                past_ipos.extend(moved_to_past)
                logger.info(f"📦 Moved {len(moved_to_past)} closed IPOs to past folder")
            
            # Step 3: Remove duplicates from upcoming IPOs
            logger.info("🧹 Removing duplicate IPOs from upcoming list")
            upcoming_ipos = self._remove_duplicate_ipos(upcoming_ipos, current_ipos)
            logger.info(f"📊 Upcoming IPOs after duplicate removal: {len(upcoming_ipos)}")
            
            # Step 4: Check for transitions
            transitions.extend(self._check_upcoming_to_current(upcoming_ipos))
            transitions.extend(self._check_current_to_past(current_ipos))
            
            # Step 5: Update data for newly current IPOs
            newly_current = [t for t in transitions if t.to_state == IPOState.CURRENT]
            if newly_current:
                logger.info(f"Found {len(newly_current)} newly current IPOs - triggering data update")
                self._trigger_data_update_for_new_current(newly_current)
            
            # Step 6: Archive old data
            self._archive_old_data()
            
            # Step 7: Save updated data
            self._save_updated_data(current_ipos, upcoming_ipos, past_ipos, transitions)
            
            # Step 8: Generate report
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            report = {
                "execution_time": start_time.isoformat(),
                "duration_seconds": duration,
                "transitions": [
                    {
                        "ipo_name": t.ipo_name,
                        "from_state": t.from_state.value,
                        "to_state": t.to_state.value,
                        "transition_date": t.transition_date.isoformat(),
                        "reason": t.reason,
                        "data_updated": t.data_updated
                    }
                    for t in transitions
                ],
                "summary": {
                    "total_transitions": len(transitions),
                    "upcoming_to_current": len([t for t in transitions if t.to_state == IPOState.CURRENT]),
                    "current_to_past": len([t for t in transitions if t.to_state == IPOState.PAST]),
                    "data_updates_triggered": len([t for t in transitions if t.data_updated])
                }
            }
            
            # Save transition log
            self._save_transition_log(transitions)
            
            logger.info(f"✅ Lifecycle update completed in {duration:.2f} seconds")
            logger.info(f"📊 Transitions: {len(transitions)} total")
            
            return report
            
        except Exception as e:
            logger.error(f"❌ Error in lifecycle update: {e}")
            raise
    
    def _load_ipo_data(self, state: str) -> List[Dict[str, Any]]:
        """Load IPO data for a specific state"""
        if state == "current":
            directory = self.current_dir
            file_pattern = "consolidated_ipo_list_"
        elif state == "upcoming":
            directory = self.upcoming_dir
            file_pattern = "upcoming_ipo_list_"
        elif state == "past":
            directory = self.past_dir
            file_pattern = "consolidated_ipo_list_"
        else:
            raise ValueError(f"Invalid state: {state}")
        
        # Find the latest file with appropriate pattern
        files = [f for f in os.listdir(directory) if f.startswith(file_pattern)]
        if not files:
            logger.warning(f"No {state} IPO files found in {directory}")
            return []
        
        latest_file = max(files)
        filepath = os.path.join(directory, latest_file)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("ipos", [])
        except Exception as e:
            logger.error(f"Error loading {state} IPO data: {e}")
            return []
    
    def _check_upcoming_to_current(self, upcoming_ipos: List[Dict[str, Any]]) -> List[IPOTransition]:
        """Check if any upcoming IPOs should transition to current"""
        transitions = []
        current_date = datetime.now().date()
        
        for ipo in upcoming_ipos:
            try:
                # Check if IPO has started (open_date is today or in the past)
                open_date_str = ipo.get("dates", {}).get("open_date", "")
                if open_date_str and open_date_str != "N/A":
                    open_date = datetime.strptime(open_date_str, "%Y-%m-%d").date()
                    
                    if open_date <= current_date:
                        transition = IPOTransition(
                            ipo_name=ipo.get("basic_info", {}).get("ipo_name", "Unknown"),
                            from_state=IPOState.UPCOMING,
                            to_state=IPOState.CURRENT,
                            transition_date=datetime.now(),
                            reason=f"IPO opened on {open_date_str}",
                            data_updated=True
                        )
                        transitions.append(transition)
                        logger.info(f"🔄 {ipo.get('basic_info', {}).get('ipo_name')} transitioning from upcoming to current")
                        
            except Exception as e:
                logger.error(f"Error checking upcoming IPO {ipo.get('basic_info', {}).get('ipo_name')}: {e}")
        
        return transitions
    
    def _check_current_to_past(self, current_ipos: List[Dict[str, Any]]) -> List[IPOTransition]:
        """Check if any current IPOs should transition to past (with data validation)"""
        transitions = []
        current_date = datetime.now().date()
        
        for ipo in current_ipos:
            try:
                # Check if IPO has closed (close_date is in the past)
                close_date_str = ipo.get("dates", {}).get("close_date", "")
                if close_date_str and close_date_str != "N/A":
                    close_date = datetime.strptime(close_date_str, "%Y-%m-%d").date()
                    
                    # Transition to past if closed today or earlier
                    if close_date <= current_date:
                        ipo_name = ipo.get("basic_info", {}).get("ipo_name", "Unknown")
                        
                        # Validate data completeness before transitioning to past
                        completeness = self._check_data_completeness(ipo)
                        
                        if completeness['percentage'] >= 80:
                            # Data is complete, safe to transition
                            transition = IPOTransition(
                                ipo_name=ipo_name,
                                from_state=IPOState.CURRENT,
                                to_state=IPOState.PAST,
                                transition_date=datetime.now(),
                                reason=f"IPO closed on {close_date_str} (data complete: {completeness['percentage']:.1f}%)",
                                data_updated=False
                            )
                            transitions.append(transition)
                            logger.info(f"✅ {ipo_name} transitioning from current to past (data complete: {completeness['percentage']:.1f}%)")
                        else:
                            # Data incomplete, trigger final data collection
                            logger.warning(f"⚠️ {ipo_name} has incomplete data ({completeness['percentage']:.1f}%) - triggering final data collection")
                            self._trigger_final_data_collection(ipo_name)
                            
                            # Check again after data collection
                            updated_ipo = self._get_updated_ipo_data(ipo_name)
                            if updated_ipo:
                                updated_completeness = self._check_data_completeness(updated_ipo)
                                if updated_completeness['percentage'] >= 80:
                                    transition = IPOTransition(
                                        ipo_name=ipo_name,
                                        from_state=IPOState.CURRENT,
                                        to_state=IPOState.PAST,
                                        transition_date=datetime.now(),
                                        reason=f"IPO closed on {close_date_str} (data updated: {updated_completeness['percentage']:.1f}%)",
                                        data_updated=True
                                    )
                                    transitions.append(transition)
                                    logger.info(f"✅ {ipo_name} transitioning from current to past (data updated: {updated_completeness['percentage']:.1f}%)")
                                else:
                                    logger.error(f"❌ {ipo_name} still has incomplete data after update ({updated_completeness['percentage']:.1f}%) - skipping transition")
                            else:
                                logger.error(f"❌ Could not update data for {ipo_name} - skipping transition")
                        
            except Exception as e:
                logger.error(f"Error checking current IPO {ipo.get('basic_info', {}).get('ipo_name')}: {e}")
        
        return transitions
    
    def _remove_duplicate_ipos(self, upcoming_ipos: List[Dict[str, Any]], current_ipos: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate IPOs from upcoming that are already in current"""
        # Get current IPO names
        current_names = set()
        for ipo in current_ipos:
            name = ipo.get("basic_info", {}).get("ipo_name", "").strip()
            if name:
                current_names.add(name.lower())
        
        # Filter upcoming IPOs - remove duplicates and empty entries
        cleaned_upcoming = []
        removed_count = 0
        
        for ipo in upcoming_ipos:
            name = ipo.get("basic_info", {}).get("ipo_name", "").strip()
            
            # Skip empty entries
            if not name:
                removed_count += 1
                logger.debug(f"🗑️ Removed empty IPO entry")
                continue
            
            # Skip if already in current
            if name.lower() in current_names:
                removed_count += 1
                logger.info(f"🗑️ Removed duplicate: {name} (already in current)")
                continue
            
            # Keep this IPO
            cleaned_upcoming.append(ipo)
        
        if removed_count > 0:
            logger.info(f"🧹 Removed {removed_count} duplicate/empty IPOs from upcoming list")
        
        return cleaned_upcoming
    
    def _move_closed_ipos_from_old_files(self) -> List[Dict[str, Any]]:
        """Move closed IPOs from old current files to past"""
        moved_ipos = []
        current_date = datetime.now().date()
        
        # Look for old current IPO files
        current_files = [f for f in os.listdir(self.current_dir) if f.startswith("consolidated_ipo_list_")]
        if len(current_files) <= 1:
            return moved_ipos  # Only one file, nothing to move
        
        # Sort files by date (oldest first)
        current_files.sort()
        
        # Process all files except the latest one
        for filename in current_files[:-1]:
            filepath = os.path.join(self.current_dir, filename)
            
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    old_data = json.load(f)
                
                # Find IPOs that have closed
                for ipo in old_data.get("ipos", []):
                    close_date_str = ipo.get("dates", {}).get("close_date", "")
                    if close_date_str and close_date_str != "N/A":
                        try:
                            close_date = datetime.strptime(close_date_str, "%Y-%m-%d").date()
                            if close_date <= current_date:
                                ipo_name = ipo.get("basic_info", {}).get("ipo_name", "Unknown")
                                moved_ipos.append(ipo)
                                logger.info(f"📦 Found closed IPO: {ipo_name} (closed: {close_date_str})")
                        except Exception as e:
                            logger.debug(f"Error parsing date {close_date_str}: {e}")
                            
            except Exception as e:
                logger.error(f"Error processing old file {filename}: {e}")
        
        return moved_ipos
    
    def _trigger_data_update_for_new_current(self, transitions: List[IPOTransition]):
        """Trigger comprehensive data update for newly current IPOs"""
        logger.info("🔄 Triggering comprehensive data update for newly current IPOs")
        
        try:
            # Import here to avoid circular imports
            from main_multi_source_fixed import main as run_current_ipo_scraper
            
            # Get list of newly current IPO names for validation
            newly_current_names = [t.ipo_name for t in transitions]
            logger.info(f"Newly current IPOs: {newly_current_names}")
            
            # Run the full current IPO scraper to get ALL 25+ data fields
            logger.info("Running comprehensive current IPO scraper...")
            run_current_ipo_scraper()
            
            # Validate that the newly current IPOs now have complete data
            self._validate_new_current_data(newly_current_names)
            
            logger.info("✅ Comprehensive current IPO data update completed")
            
        except Exception as e:
            logger.error(f"❌ Error updating current IPO data: {e}")
    
    def _validate_new_current_data(self, newly_current_names: List[str]):
        """Validate that newly current IPOs have complete data (25+ fields)"""
        logger.info("🔍 Validating data completeness for newly current IPOs")
        
        try:
            # Load the updated current IPO data
            current_ipos = self._load_ipo_data("current")
            
            for ipo in current_ipos:
                ipo_name = ipo.get("basic_info", {}).get("ipo_name", "")
                if ipo_name in newly_current_names:
                    # Check data completeness
                    completeness = self._check_data_completeness(ipo)
                    logger.info(f"📊 {ipo_name} data completeness: {completeness['percentage']:.1f}% ({completeness['filled_fields']}/{completeness['total_fields']} fields)")
                    
                    if completeness['percentage'] < 80:
                        logger.warning(f"⚠️ {ipo_name} has incomplete data ({completeness['percentage']:.1f}%)")
                    else:
                        logger.info(f"✅ {ipo_name} has sufficient data ({completeness['percentage']:.1f}%)")
                        
        except Exception as e:
            logger.error(f"❌ Error validating new current data: {e}")
    
    def _check_data_completeness(self, ipo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check data completeness for an IPO"""
        # Define all expected fields
        expected_fields = {
            'basic_info': ['ipo_name', 'exchange', 'ipo_type', 'ticker', 'status'],
            'dates': ['open_date', 'close_date', 'listing_date', 'allotment_date', 'refund_date'],
            'pricing_allocation': ['price_band', 'lot_size', 'issue_size'],
            'financial_metrics': ['market_cap', 'pe_ratio', 'roce', 'eps', 'book_value'],
            'allocation_splits': ['qib_split', 'nii_split', 'retail_split'],
            'company_details': ['objectives', 'registrar', 'promoter_holding_pre', 'promoter_holding_post'],
            'investor_info': ['anchor_investors', 'peer_comparison', 'past_performance']
        }
        
        total_fields = 0
        filled_fields = 0
        
        for category, fields in expected_fields.items():
            category_data = ipo_data.get(category, {})
            for field in fields:
                total_fields += 1
                if field in category_data and category_data[field] and category_data[field] != "":
                    filled_fields += 1
        
        percentage = (filled_fields / total_fields * 100) if total_fields > 0 else 0
        
        return {
            'total_fields': total_fields,
            'filled_fields': filled_fields,
            'percentage': percentage
        }
    
    def _trigger_final_data_collection(self, ipo_name: str):
        """Trigger final data collection for an IPO before transitioning to past"""
        logger.info(f"🔄 Triggering final data collection for {ipo_name}")
        
        try:
            # Import here to avoid circular imports
            from main_multi_source_fixed import main as run_current_ipo_scraper
            
            # Run the current IPO scraper to get the latest data
            logger.info(f"Running final data collection for {ipo_name}...")
            run_current_ipo_scraper()
            
            logger.info(f"✅ Final data collection completed for {ipo_name}")
            
        except Exception as e:
            logger.error(f"❌ Error in final data collection for {ipo_name}: {e}")
    
    def _get_updated_ipo_data(self, ipo_name: str) -> Optional[Dict[str, Any]]:
        """Get updated IPO data after collection"""
        try:
            current_ipos = self._load_ipo_data("current")
            
            for ipo in current_ipos:
                if ipo.get("basic_info", {}).get("ipo_name") == ipo_name:
                    return ipo
            
            logger.warning(f"Could not find updated data for {ipo_name}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting updated data for {ipo_name}: {e}")
            return None
    
    def _archive_old_data(self):
        """Archive old data files"""
        logger.info("📦 Archiving old data files")
        
        current_time = datetime.now()
        archive_date = current_time.strftime("%Y%m%d")
        
        # Archive files older than 7 days
        for directory in [self.current_dir, self.upcoming_dir, self.past_dir]:
            for filename in os.listdir(directory):
                if filename.startswith("consolidated_ipo_list_"):
                    filepath = os.path.join(directory, filename)
                    file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    if (current_time - file_time).days > 7:
                        archive_subdir = os.path.join(self.archive_dir, archive_date)
                        os.makedirs(archive_subdir, exist_ok=True)
                        
                        archive_path = os.path.join(archive_subdir, filename)
                        shutil.move(filepath, archive_path)
                        logger.info(f"📦 Archived {filename}")
    
    def _save_updated_data(self, current_ipos: List[Dict[str, Any]], 
                          upcoming_ipos: List[Dict[str, Any]], 
                          past_ipos: List[Dict[str, Any]], 
                          transitions: List[IPOTransition]):
        """Save updated IPO data after transitions"""
        logger.info("💾 Saving updated IPO data")
        
        # Collect IPOs to move to past
        ipos_to_move_to_past = []
        
        # Update IPO lists based on transitions
        for transition in transitions:
            if transition.to_state == IPOState.CURRENT:
                # Move from upcoming to current
                upcoming_ipos = [ipo for ipo in upcoming_ipos 
                               if ipo.get("basic_info", {}).get("ipo_name") != transition.ipo_name]
                # Note: Current IPOs will be updated by the scraper
            
            elif transition.to_state == IPOState.PAST:
                # Find the IPO to move to past
                ipo_to_move = None
                for ipo in current_ipos:
                    if ipo.get("basic_info", {}).get("ipo_name") == transition.ipo_name:
                        ipo_to_move = ipo
                        break
                
                if ipo_to_move:
                    ipos_to_move_to_past.append(ipo_to_move)
                    # Remove from current
                    current_ipos = [ipo for ipo in current_ipos 
                                  if ipo.get("basic_info", {}).get("ipo_name") != transition.ipo_name]
                    logger.info(f"📦 Moving {transition.ipo_name} to past folder")
        
        # Add moved IPOs to past list
        if ipos_to_move_to_past:
            past_ipos.extend(ipos_to_move_to_past)
            logger.info(f"📦 Added {len(ipos_to_move_to_past)} IPOs to past list")
        
        # Save updated data to files
        self._save_ipo_data_to_file(current_ipos, "current")
        self._save_ipo_data_to_file(upcoming_ipos, "upcoming")
        self._save_ipo_data_to_file(past_ipos, "past")
        
        logger.info("✅ Data update completed")
    
    def _save_ipo_data_to_file(self, ipos: List[Dict[str, Any]], state: str):
        """Save IPO data to appropriate file"""
        if state == "current":
            directory = self.current_dir
            filename = f"consolidated_ipo_list_{datetime.now().strftime('%Y%m%d')}.json"
        elif state == "upcoming":
            directory = self.upcoming_dir
            filename = f"upcoming_ipo_list_{datetime.now().strftime('%Y%m%d')}.json"
        elif state == "past":
            directory = self.past_dir
            filename = f"consolidated_ipo_list_{datetime.now().strftime('%Y%m%d')}.json"
        else:
            return
        
        filepath = os.path.join(directory, filename)
        
        data = {
            "scraped_at": datetime.now().isoformat(),
            "total_ipos": len(ipos),
            "ipos": ipos
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Saved {len(ipos)} {state} IPOs to {filename}")
    
    def _save_transition_log(self, transitions: List[IPOTransition]):
        """Save transition log for audit trail"""
        log_file = os.path.join(self.data_dir, "lifecycle_transitions.json")
        
        # Load existing log
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                existing_log = json.load(f)
        else:
            existing_log = []
        
        # Add new transitions
        for transition in transitions:
            log_entry = {
                "ipo_name": transition.ipo_name,
                "from_state": transition.from_state.value,
                "to_state": transition.to_state.value,
                "transition_date": transition.transition_date.isoformat(),
                "reason": transition.reason,
                "data_updated": transition.data_updated
            }
            existing_log.append(log_entry)
        
        # Save updated log
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(existing_log, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📝 Transition log updated with {len(transitions)} entries")
    
    def get_lifecycle_status(self) -> Dict[str, Any]:
        """Get current lifecycle status"""
        current_ipos = self._load_ipo_data("current")
        upcoming_ipos = self._load_ipo_data("upcoming")
        past_ipos = self._load_ipo_data("past")
        
        return {
            "current_ipos": len(current_ipos),
            "upcoming_ipos": len(upcoming_ipos),
            "past_ipos": len(past_ipos),
            "last_update": datetime.now().isoformat(),
            "status": "active"
        }
    
    def get_transition_history(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get transition history for the last N days"""
        log_file = os.path.join(self.data_dir, "lifecycle_transitions.json")
        
        if not os.path.exists(log_file):
            return []
        
        with open(log_file, 'r', encoding='utf-8') as f:
            all_transitions = json.load(f)
        
        # Filter by date
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_transitions = []
        
        for transition in all_transitions:
            transition_date = datetime.fromisoformat(transition["transition_date"])
            if transition_date >= cutoff_date:
                recent_transitions.append(transition)
        
        return recent_transitions

def main():
    """Main function for testing the lifecycle manager"""
    logger.info("🚀 Starting IPO Lifecycle Manager Test")
    
    manager = IPOLifecycleManager()
    
    # Get current status
    status = manager.get_lifecycle_status()
    logger.info(f"📊 Current Status: {status}")
    
    # Run lifecycle update
    report = manager.run_lifecycle_update()
    
    # Print report
    print("\n" + "="*80)
    print("📊 IPO LIFECYCLE UPDATE REPORT")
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

if __name__ == "__main__":
    main()
