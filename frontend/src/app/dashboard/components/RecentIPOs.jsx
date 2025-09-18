'use client';

import { useIPOs } from '../../../lib/hooks';
import { formatCurrency, formatDate, calculateDaysRemaining } from '../../../utils/helpers';
import Link from 'next/link';
import { ArrowRight } from 'lucide-react';

export default function RecentIPOs() {
  const { data: ipoData, loading } = useIPOs({ limit: 6, sortBy: 'listingDate', sortOrder: 'desc' });

  if (loading) {
    return (
      <div className="bg-white shadow rounded-lg">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Recent IPOs</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[...Array(6)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                <div className="h-3 bg-gray-200 rounded w-1/2 mb-2"></div>
                <div className="h-3 bg-gray-200 rounded w-2/3"></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  const ipos = ipoData?.data || [];

  return (
    <div className="bg-white shadow rounded-lg">
      <div className="px-4 py-5 sm:p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">Recent IPOs</h3>
          <Link
            href="/ipos"
            className="text-sm text-blue-600 hover:text-blue-500 flex items-center"
          >
            View all
            <ArrowRight className="ml-1 h-4 w-4" />
          </Link>
        </div>
        
        <div className="grid grid-cols-1 gap-3 sm:gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {ipos.map((ipo) => (
            <div key={ipo.id} className="border border-gray-200 rounded-lg p-3 sm:p-4 hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h4 className="text-sm sm:text-base font-medium text-gray-900 truncate">
                    {ipo.symbol || ipo.ipoName}
                  </h4>
                  <p className="text-xs sm:text-sm text-gray-500 truncate mt-1">
                    {ipo.ipoName}
                  </p>
                  
                  <div className="mt-2 space-y-1">
                    {ipo.priceBand?.min && ipo.priceBand?.max && (
                      <p className="text-xs sm:text-sm text-gray-600">
                        {formatCurrency(ipo.priceBand.min)} - {formatCurrency(ipo.priceBand.max)}
                      </p>
                    )}
                    
                    {ipo.listingDate && (
                      <p className="text-xs sm:text-sm text-gray-600">
                        Listing: {formatDate(ipo.listingDate)}
                      </p>
                    )}
                    
                    {ipo.subscriptionDate && (
                      <p className="text-xs sm:text-sm text-gray-600">
                        Subscription: {formatDate(ipo.subscriptionDate)}
                      </p>
                    )}
                  </div>
                </div>
                
                <div className="flex-shrink-0 ml-2 sm:ml-4">
                  <span className={`inline-flex items-center px-2 py-0.5 sm:px-2.5 rounded-full text-xs font-medium ${
                    ipo.status === 'upcoming' 
                      ? 'bg-blue-100 text-blue-800'
                      : ipo.status === 'listed'
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}>
                    {ipo.status}
                  </span>
                </div>
              </div>
              
              <div className="mt-3 flex items-center justify-between flex-wrap gap-2">
                <Link
                  href={`/ipos/${ipo.id}`}
                  className="text-xs sm:text-sm text-blue-600 hover:text-blue-500"
                >
                  View Details
                </Link>
                
                {ipo.listingDate && ipo.status === 'upcoming' && (
                  <span className="text-xs text-gray-500">
                    {calculateDaysRemaining(ipo.listingDate)} days left
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
