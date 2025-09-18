#!/usr/bin/env python3
"""
Simple API Server for IPO Data - Robust Version
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
except ImportError:
    print("Installing FastAPI...")
    os.system(f"{sys.executable} -m pip install fastapi uvicorn")
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn

app = FastAPI(title="IPO Tracker API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_all_ipos():
    """Load all IPO data from backend files"""
    data_dir = Path(__file__).parent / "data"
    all_ipos = []
    
    # Load current IPOs
    current_dir = data_dir / "current_ipos"
    if current_dir.exists():
        for file_path in current_dir.glob("consolidated_ipo_list_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for ipo_data in data.get("ipos", []):
                        transformed = transform_ipo(ipo_data)
                        if transformed:
                            all_ipos.append(transformed)
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
    
    # Load upcoming IPOs
    upcoming_dir = data_dir / "upcoming_ipos"
    if upcoming_dir.exists():
        for file_path in upcoming_dir.glob("upcoming_ipo_list_*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for ipo_data in data.get("ipos", []):
                        transformed = transform_ipo(ipo_data)
                        if transformed:
                            all_ipos.append(transformed)
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
    
    return all_ipos

def transform_ipo(ipo_data):
    """Transform IPO data to frontend format"""
    try:
        basic_info = ipo_data.get("basic_info", {})
        dates = ipo_data.get("dates", {})
        pricing = ipo_data.get("pricing_allocation", {})
        
        # Generate symbol
        symbol = basic_info.get("ticker", "")
        if not symbol:
            ipo_name = basic_info.get("ipo_name", "")
            if ipo_name:
                symbol = ''.join(c for c in ipo_name.split()[0] if c.isalnum()).upper()
        
        if not symbol:
            return None
        
        # Extract price band
        price_band = None
        price_band_str = pricing.get("price_band", "")
        if "₹" in price_band_str and "–" in price_band_str:
            try:
                parts = price_band_str.split("–")
                min_price = float(parts[0].replace("₹", "").strip())
                max_price = float(parts[1].replace("₹", "").strip())
                price_band = {"min": min_price, "max": max_price}
            except:
                pass
        
        # Determine status
        status = "upcoming"
        now = datetime.now().date()
        
        if dates.get("open_date"):
            try:
                open_date = datetime.strptime(dates["open_date"], "%Y-%m-%d").date()
                if dates.get("close_date"):
                    close_date = datetime.strptime(dates["close_date"], "%Y-%m-%d").date()
                    if now >= open_date and now <= close_date:
                        status = "current"
                    elif now > close_date:
                        if dates.get("listing_date"):
                            listing_date = datetime.strptime(dates["listing_date"], "%Y-%m-%d").date()
                            if now >= listing_date:
                                status = "listed"
                            else:
                                status = "closed"
                        else:
                            status = "closed"
            except:
                pass
        
        return {
            "id": f"{symbol}_{dates.get('open_date', '')}",
            "symbol": symbol,
            "name": basic_info.get("ipo_name", "Unknown Company"),
            "status": status,
            "sector": "Technology",
            "priceBand": price_band if price_band else None,
            "issueSize": None,
            "openDate": dates.get("open_date"),
            "closeDate": dates.get("close_date"),
            "listingDate": dates.get("listing_date"),
            "exchange": basic_info.get("exchange", "NSE/BSE"),
            "ipoType": basic_info.get("ipo_type", "Mainboard"),
            "isActive": True,
            "createdAt": datetime.now().isoformat(),
            "updatedAt": datetime.now().isoformat()
        }
    except Exception as e:
        print(f"Error transforming IPO: {e}")
        return None

@app.get("/")
def root():
    return {"message": "IPO Tracker API", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/ipos")
def get_ipos(
    status: str = Query("all", description="Filter by status"),
    q: str = Query("", description="Search query"),
    limit: int = Query(6, ge=1, le=100, description="Items per page"),
    page: int = Query(1, ge=1, description="Page number"),
    sort: str = Query("openDate", description="Sort field"),
    order: str = Query("desc", description="Sort order"),
    sector: str = Query("all", description="Filter by sector"),
    ipoType: str = Query("all", description="Filter by IPO type"),
    minPrice: float = Query(None, description="Minimum price filter"),
    maxPrice: float = Query(None, description="Maximum price filter"),
    startDate: str = Query(None, description="Start date filter"),
    endDate: str = Query(None, description="End date filter")
):
    try:
        print(f"🔄 Loading IPOs - Status: {status}, Search: {q}, Limit: {limit}")
        
        # Load all IPOs
        all_ipos = load_all_ipos()
        print(f"✅ Loaded {len(all_ipos)} total IPOs")
        
        # Apply filters
        filtered_ipos = all_ipos
        
        if status and status != "all":
            filtered_ipos = [ipo for ipo in filtered_ipos if ipo["status"] == status]
            print(f"📊 Filtered by status '{status}': {len(filtered_ipos)} IPOs")
        
        if q:
            q_lower = q.lower()
            filtered_ipos = [ipo for ipo in filtered_ipos if 
                           q_lower in ipo["name"].lower() or 
                           q_lower in ipo["symbol"].lower()]
            print(f"🔍 Filtered by search '{q}': {len(filtered_ipos)} IPOs")
        
        if sector and sector != "all":
            filtered_ipos = [ipo for ipo in filtered_ipos if ipo.get("sector", "").lower() == sector.lower()]
            print(f"🏢 Filtered by sector '{sector}': {len(filtered_ipos)} IPOs")
        
        if ipoType and ipoType != "all":
            filtered_ipos = [ipo for ipo in filtered_ipos if ipo.get("ipoType", "").lower() == ipoType.lower()]
            print(f"📈 Filtered by IPO type '{ipoType}': {len(filtered_ipos)} IPOs")
        
        if minPrice is not None:
            filtered_ipos = [ipo for ipo in filtered_ipos if 
                           ipo.get("priceBand", {}).get("min", 0) >= minPrice]
            print(f"💰 Filtered by min price '{minPrice}': {len(filtered_ipos)} IPOs")
        
        if maxPrice is not None:
            filtered_ipos = [ipo for ipo in filtered_ipos if 
                           ipo.get("priceBand", {}).get("max", float('inf')) <= maxPrice]
            print(f"💰 Filtered by max price '{maxPrice}': {len(filtered_ipos)} IPOs")
        
        if startDate:
            try:
                start_date = datetime.strptime(startDate, "%Y-%m-%d").date()
                filtered_ipos = [ipo for ipo in filtered_ipos if 
                               ipo.get("openDate") and 
                               datetime.strptime(ipo["openDate"], "%Y-%m-%d").date() >= start_date]
                print(f"📅 Filtered by start date '{startDate}': {len(filtered_ipos)} IPOs")
            except:
                pass
        
        if endDate:
            try:
                end_date = datetime.strptime(endDate, "%Y-%m-%d").date()
                filtered_ipos = [ipo for ipo in filtered_ipos if 
                               ipo.get("openDate") and 
                               datetime.strptime(ipo["openDate"], "%Y-%m-%d").date() <= end_date]
                print(f"📅 Filtered by end date '{endDate}': {len(filtered_ipos)} IPOs")
            except:
                pass
        
        # Apply sorting
        if sort == "openDate":
            filtered_ipos.sort(key=lambda x: x.get("openDate", ""), reverse=(order == "desc"))
        elif sort == "name":
            filtered_ipos.sort(key=lambda x: x["name"], reverse=(order == "desc"))
        
        # Calculate pagination
        total_items = len(filtered_ipos)
        total_pages = (total_items + limit - 1) // limit  # Ceiling division
        start_index = (page - 1) * limit
        end_index = start_index + limit
        
        # Apply pagination
        result_ipos = filtered_ipos[start_index:end_index]
        
        print(f"📤 Returning {len(result_ipos)} IPOs (page {page}/{total_pages})")
        
        return {
            "success": True,
            "data": result_ipos,
            "pagination": {
                "currentPage": page,
                "totalPages": total_pages,
                "totalItems": total_items,
                "itemsPerPage": limit,
                "hasNextPage": page < total_pages,
                "hasPrevPage": page > 1
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"❌ Error in get_ipos: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
def get_stats():
    try:
        all_ipos = load_all_ipos()
        
        stats = {
            "totalIPOs": len(all_ipos),
            "upcoming": len([ipo for ipo in all_ipos if ipo["status"] == "upcoming"]),
            "current": len([ipo for ipo in all_ipos if ipo["status"] == "current"]),
            "closed": len([ipo for ipo in all_ipos if ipo["status"] == "closed"]),
            "listed": len([ipo for ipo in all_ipos if ipo["status"] == "listed"])
        }
        
        print(f"📊 Stats: {stats}")
        
        return {
            "success": True,
            **stats,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        print(f"❌ Error in get_stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("🚀 Starting Simple IPO API Server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)

