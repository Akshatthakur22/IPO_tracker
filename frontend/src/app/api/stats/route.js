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
          ipos.push({ status: 'current' });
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
          ipos.push({ status: 'upcoming' });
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
          ipos.push({ status: 'closed' });
        });
      }
    }
  } catch (error) {
    console.error('Error loading static data for stats:', error);
  }
  
  return ipos;
}

export async function GET(request) {
  try {
    // Load static data directly
    let ipos = loadStaticData();
    
    // Calculate stats
    const stats = {
      totalIPOs: ipos.length,
      upcoming: ipos.filter(ipo => ipo.status === 'upcoming').length,
      current: ipos.filter(ipo => ipo.status === 'open' || ipo.status === 'current').length,
      closed: ipos.filter(ipo => ipo.status === 'closed').length,
      listed: ipos.filter(ipo => ipo.status === 'listed').length,
    };

    return NextResponse.json({
      success: true,
      ...stats,
      timestamp: new Date().toISOString(),
      dataSource: 'static'
    });

  } catch (error) {
    console.error('Error in stats API:', error);
    
    // Return fallback stats if everything fails
    return NextResponse.json({
      success: true,
      totalIPOs: 0,
      upcoming: 0,
      current: 0,
      closed: 0,
      listed: 0,
      timestamp: new Date().toISOString()
    });
  }
}

export const dynamic = 'force-dynamic';
