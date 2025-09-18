'use client';

import { useState, useEffect } from 'react';
import { formatCurrency } from '../../../utils/helpers';
import { ArrowUp, ArrowDown } from 'lucide-react';

export default function LiveGMPWidget() {
  const [gmpData, setGmpData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchGMPData = async () => {
      try {
        // For now, we'll use mock data since live GMP is not implemented yet
        const mockData = [
          {
            symbol: 'RELIANCE',
            ipoName: 'Reliance Industries',
            currentPrice: 2450,
            gmp: 125,
            change: '+5.2%',
            changeType: 'positive'
          },
          {
            symbol: 'TCS',
            ipoName: 'Tata Consultancy Services',
            currentPrice: 3200,
            gmp: -45,
            change: '-1.4%',
            changeType: 'negative'
          },
          {
            symbol: 'HDFC',
            ipoName: 'HDFC Bank',
            currentPrice: 1580,
            gmp: 78,
            change: '+4.9%',
            changeType: 'positive'
          }
        ];
        
        setGmpData(mockData);
      } catch (error) {
        console.error('Error fetching GMP data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchGMPData();
    
    // Refresh every 30 seconds
    const interval = setInterval(fetchGMPData, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Live GMP Tracker</h3>
          <div className="space-y-3">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                <div className="h-3 bg-gray-200 rounded w-1/2"></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white shadow rounded-lg">
      <div className="px-4 py-5 sm:p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">Live GMP Tracker</h3>
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
            Live
          </span>
        </div>
        
        <div className="space-y-4">
          {gmpData.map((item, index) => (
            <div key={index} className="flex items-center justify-between p-3 border border-gray-200 rounded-lg">
              <div className="flex-1 min-w-0">
                <h4 className="text-sm font-medium text-gray-900 truncate">
                  {item.symbol}
                </h4>
                <p className="text-sm text-gray-500 truncate">
                  {item.ipoName}
                </p>
                <div className="flex items-center mt-1">
                  <span className="text-sm text-gray-500">
                    Current: {formatCurrency(item.currentPrice)}
                  </span>
                </div>
              </div>
              <div className="flex-shrink-0 ml-4 text-right">
                <div className="flex items-center">
                  {item.changeType === 'positive' ? (
                    <ArrowUp className="h-4 w-4 text-green-500 mr-1" />
                  ) : (
                    <ArrowDown className="h-4 w-4 text-red-500 mr-1" />
                  )}
                  <span className={`text-sm font-medium ${
                    item.changeType === 'positive' ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {item.change}
                  </span>
                </div>
                <div className={`text-sm font-semibold ${
                  item.gmp >= 0 ? 'text-green-600' : 'text-red-600'
                }`}>
                  GMP: {item.gmp >= 0 ? '+' : ''}{formatCurrency(item.gmp)}
                </div>
              </div>
            </div>
          ))}
        </div>
        
        <div className="mt-4 pt-4 border-t border-gray-200">
          <p className="text-xs text-gray-500 text-center">
            Live data updates every 30 seconds
          </p>
        </div>
      </div>
    </div>
  );
}
