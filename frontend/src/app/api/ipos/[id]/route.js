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
    leadManager: 'TBD',
    // Add more detailed fields for the detail page
    allocationSplits: backendData.allocation_splits || {},
    companyDetails: backendData.company_details || {},
    investorInfo: backendData.investor_info || {},
    financialMetrics: backendData.financial_metrics || {},
    validationErrors: backendData.validation_errors || []
  };
}

export async function GET(request, { params }) {
  try {
    const { id } = params;
    console.log('Fetching IPO details for ID:', id);
    
    // Load all static data
    const allIPOs = loadStaticData();
    console.log(`Loaded ${allIPOs.length} total IPOs from static data`);
    
    // Find the specific IPO by ID
    const ipo = allIPOs.find(ipo => ipo.id === id);
    
    if (!ipo) {
      console.log('IPO not found:', id);
      return NextResponse.json(
        { success: false, error: 'IPO not found' },
        { status: 404 }
      );
    }

    console.log('IPO found:', ipo.symbol);
    return NextResponse.json({
      success: true,
      data: ipo,
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    console.error('Error in IPO detail API:', error);
    
    return NextResponse.json({
      success: false,
      error: error.message || 'Failed to fetch IPO details',
      timestamp: new Date().toISOString()
    }, { status: 500 });
  }
}

export const dynamic = 'force-dynamic';
