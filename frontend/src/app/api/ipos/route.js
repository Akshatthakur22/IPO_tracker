import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

// Path to your backend data files
const DATA_DIR = path.join(process.cwd(), '..', 'backend', 'data');

function loadStaticData() {
  const ipos = [];
  
  try {
    // Load current IPOs
    const currentDir = path.join(DATA_DIR, 'current_ipos');
    if (fs.existsSync(currentDir)) {
      const files = fs.readdirSync(currentDir).filter(f => f.startsWith('consolidated_ipo_list_'));
      if (files.length > 0) {
        const latestFile = files.sort().pop();
        const filePath = path.join(currentDir, latestFile);
        const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
        
        data.ipos.forEach(ipo => {
          ipos.push(transformIPOData(ipo, 'current'));
        });
      }
    }
    
    // Load upcoming IPOs
    const upcomingDir = path.join(DATA_DIR, 'upcoming_ipos');
    if (fs.existsSync(upcomingDir)) {
      const files = fs.readdirSync(upcomingDir).filter(f => f.startsWith('upcoming_ipo_list_'));
      if (files.length > 0) {
        const latestFile = files.sort().pop();
        const filePath = path.join(upcomingDir, latestFile);
        const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
        
        data.ipos.forEach(ipo => {
          ipos.push(transformIPOData(ipo, 'upcoming'));
        });
      }
    }
    
    // Load past IPOs
    const pastDir = path.join(DATA_DIR, 'past_ipos');
    if (fs.existsSync(pastDir)) {
      const files = fs.readdirSync(pastDir).filter(f => f.startsWith('consolidated_ipo_list_'));
      if (files.length > 0) {
        const latestFile = files.sort().pop();
        const filePath = path.join(pastDir, latestFile);
        const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
        
        data.ipos.forEach(ipo => {
          ipos.push(transformIPOData(ipo, 'closed'));
        });
      }
    }
  } catch (error) {
    console.error('Error loading static data:', error);
  }
  
  return ipos;
}

function transformIPOData(backendData, status) {
  const basic_info = backendData.basic_info || {};
  const dates = backendData.dates || {};
  const pricing = backendData.pricing_allocation || {};
  const financial = backendData.financial_metrics || {};
  const metadata = backendData.metadata || {};
  
  // Generate symbol from ipo_name if ticker is not available
  let symbol = basic_info.ticker || '';
  if (!symbol) {
    const ipo_name = basic_info.ipo_name || '';
    if (ipo_name) {
      symbol = ipo_name.split(' ')[0].replace(/[^a-zA-Z0-9]/g, '').toUpperCase();
    }
  }
  
  // Extract price band
  let priceBand = null;
  const price_band_str = pricing.price_band || '';
  if (price_band_str && price_band_str.includes('₹') && price_band_str.includes('–')) {
    try {
      const parts = price_band_str.split('–');
      const min_price = parseFloat(parts[0].replace('₹', '').trim());
      const max_price = parseFloat(parts[1].replace('₹', '').trim());
      priceBand = { min: min_price, max: max_price };
    } catch (e) {
      // Ignore parsing errors
    }
  }
  
  // Extract issue size
  let issueSize = null;
  const issue_size_str = pricing.issue_size || '';
  if (issue_size_str && issue_size_str.includes('Cr')) {
    try {
      issueSize = parseFloat(issue_size_str.replace('₹', '').replace('Cr', '').trim());
    } catch (e) {
      // Ignore parsing errors
    }
  }
  
  // Extract market cap
  let marketCap = null;
  const market_cap_str = financial.market_cap || '';
  if (market_cap_str && market_cap_str.includes('Cr')) {
    try {
      marketCap = parseFloat(market_cap_str.replace('₹', '').replace('Cr', '').trim());
    } catch (e) {
      // Ignore parsing errors
    }
  }
  
  return {
    id: `${symbol}_${dates.open_date || ''}`,
    symbol: symbol,
    name: basic_info.ipo_name || 'Unknown Company',
    status: status,
    sector: 'Technology', // Default, can be enhanced
    exchange: basic_info.exchange || 'NSE/BSE',
    ipoType: basic_info.ipo_type || 'Mainboard',
    priceBand: priceBand,
    issueSize: issueSize,
    marketCap: marketCap,
    peRatio: financial.pe_ratio ? parseFloat(financial.pe_ratio) : null,
    lotSize: pricing.lot_size ? parseInt(pricing.lot_size) : null,
    openDate: dates.open_date || null,
    closeDate: dates.close_date || null,
    listingDate: dates.listing_date || null,
    isActive: true,
    createdAt: metadata.last_updated || new Date().toISOString(),
    updatedAt: metadata.last_updated || new Date().toISOString(),
    // Additional fields for frontend
    minPrice: priceBand?.min || 0,
    maxPrice: priceBand?.max || 0,
    registrar: 'TBD',
    leadManager: 'TBD'
  };
}

export async function GET(request) {
  try {
    const { searchParams } = new URL(request.url);
    const status = searchParams.get('status') || 'all';
    const search = searchParams.get('q') || searchParams.get('search') || '';
    const sortBy = searchParams.get('sortBy') || searchParams.get('sort') || 'openDate';
    const sortOrder = searchParams.get('order') || 'asc';
    const limit = parseInt(searchParams.get('limit')) || 10;
    const page = parseInt(searchParams.get('page')) || 1;
    const sector = searchParams.get('sector') || 'all';
    const ipoType = searchParams.get('ipoType') || 'all';

    // Load static data directly
    let ipos = loadStaticData();
    
    // Apply status filter
    if (status && status !== 'all') {
      ipos = ipos.filter(ipo => ipo.status === status);
    }
    
    // Apply search filter
    if (search) {
      const searchLower = search.toLowerCase();
      ipos = ipos.filter(ipo => 
        ipo.name.toLowerCase().includes(searchLower) ||
        ipo.symbol.toLowerCase().includes(searchLower) ||
        (ipo.sector && ipo.sector.toLowerCase().includes(searchLower)) ||
        (ipo.exchange && ipo.exchange.toLowerCase().includes(searchLower)) ||
        (ipo.ipoType && ipo.ipoType.toLowerCase().includes(searchLower))
      );
    }
    
    // Handle suggestions request
    const suggestions = searchParams.get('suggestions');
    if (suggestions === 'true' && search) {
      const searchLower = search.toLowerCase();
      const suggestionResults = [];
      
      // Get unique suggestions from all IPOs
      const seen = new Set();
      ipos.forEach(ipo => {
        // Symbol suggestions
        if (ipo.symbol.toLowerCase().includes(searchLower) && !seen.has(ipo.symbol)) {
          suggestionResults.push({
            value: ipo.symbol,
            display: ipo.symbol,
            type: 'symbol',
            category: 'Symbol'
          });
          seen.add(ipo.symbol);
        }
        
        // Name suggestions
        if (ipo.name.toLowerCase().includes(searchLower) && !seen.has(ipo.name)) {
          suggestionResults.push({
            value: ipo.name,
            display: ipo.name,
            type: 'name',
            category: 'Company'
          });
          seen.add(ipo.name);
        }
        
        // Sector suggestions
        if (ipo.sector && ipo.sector.toLowerCase().includes(searchLower) && !seen.has(ipo.sector)) {
          suggestionResults.push({
            value: ipo.sector,
            display: ipo.sector,
            type: 'sector',
            category: 'Sector'
          });
          seen.add(ipo.sector);
        }
      });
      
      return NextResponse.json({
        success: true,
        suggestions: suggestionResults.slice(0, 8),
        timestamp: new Date().toISOString()
      });
    }
    
    // Apply sorting
    ipos.sort((a, b) => {
      let aVal, bVal;
      
      switch (sortBy) {
        case 'openDate':
          aVal = a.openDate || '';
          bVal = b.openDate || '';
          break;
        case 'closeDate':
          aVal = a.closeDate || '';
          bVal = b.closeDate || '';
          break;
        case 'issueSize':
          aVal = a.issueSize || 0;
          bVal = b.issueSize || 0;
          break;
        case 'name':
          aVal = a.name || '';
          bVal = b.name || '';
          break;
        case 'minPrice':
          aVal = a.minPrice || 0;
          bVal = b.minPrice || 0;
          break;
        default:
          aVal = a.openDate || '';
          bVal = b.openDate || '';
      }
      
      if (sortOrder === 'desc') {
        return bVal > aVal ? 1 : -1;
      } else {
        return aVal > bVal ? 1 : -1;
      }
    });

    // Apply pagination
    const startIndex = (page - 1) * limit;
    const endIndex = startIndex + limit;
    const paginatedIPOs = ipos.slice(startIndex, endIndex);

    return NextResponse.json({
      success: true,
      data: paginatedIPOs,
      pagination: {
        page: page,
        limit: limit,
        totalResults: ipos.length,
        totalPages: Math.ceil(ipos.length / limit),
        hasNextPage: endIndex < ipos.length,
        hasPrevPage: page > 1
      },
      timestamp: new Date().toISOString(),
      dataSource: 'static'
    });

  } catch (error) {
    console.error('Error in IPOs API:', error);
    return NextResponse.json(
      {
        success: false,
        error: 'Failed to fetch IPO data',
        message: error.message
      },
      { status: 500 }
    );
  }
}


export const dynamic = 'force-dynamic';
