'use client';

import { useState, useEffect } from 'react';
import { useWatchlist } from '../../../lib/hooks';
import { formatCurrency, formatDate } from '../../../utils/helpers';
import { Star, Eye } from 'lucide-react';
import Link from 'next/link';

export default function WatchlistWidget() {
  const { watchlist, addToWatchlist, removeFromWatchlist } = useWatchlist();
  const [watchlistIPOs, setWatchlistIPOs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchWatchlistIPOs = async () => {
      if (watchlist.length === 0) {
        setLoading(false);
        return;
      }

      try {
        const promises = watchlist.map(symbol => 
          fetch(`/api/ipos?search=${symbol}&limit=1`)
            .then(res => res.json())
            .then(data => data.data?.[0])
        );
        
        const results = await Promise.all(promises);
        setWatchlistIPOs(results.filter(Boolean));
      } catch (error) {
        console.error('Error fetching watchlist IPOs:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchWatchlistIPOs();
  }, [watchlist]);

  if (loading) {
    return (
      <div className="bg-card shadow rounded-lg border border-border">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-text mb-4">My Watchlist</h3>
          <div className="space-y-3">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="h-4 bg-secondary rounded w-3/4 mb-2"></div>
                <div className="h-3 bg-secondary rounded w-1/2"></div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (watchlistIPOs.length === 0) {
    return (
      <div className="bg-card shadow rounded-lg border border-border">
        <div className="px-4 py-5 sm:p-6">
          <h3 className="text-lg font-medium text-text mb-4">My Watchlist</h3>
          <div className="text-center py-8">
            <Star className="mx-auto h-12 w-12 text-muted" />
            <h3 className="mt-2 text-sm font-medium text-text">No IPOs in watchlist</h3>
            <p className="mt-1 text-sm text-muted">
              Start adding IPOs to your watchlist to track them here.
            </p>
            <div className="mt-6">
              <Link
                href="/ipos"
                className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-accent hover:bg-accent-hover"
              >
                <Eye className="h-4 w-4 mr-2" />
                Browse IPOs
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white shadow rounded-lg">
      <div className="px-4 py-5 sm:p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-gray-900">My Watchlist</h3>
          <Link
            href="/dashboard/watchlist"
            className="text-sm text-blue-600 hover:text-blue-500"
          >
            View all
          </Link>
        </div>
        
        <div className="space-y-4">
          {watchlistIPOs.slice(0, 5).map((ipo) => (
            <div key={ipo.id} className="flex items-center justify-between p-3 border border-gray-200 rounded-lg hover:bg-gray-50">
              <div className="flex-1 min-w-0">
                <div className="flex items-center">
                  <h4 className="text-sm font-medium text-gray-900 truncate">
                    {ipo.symbol || ipo.ipoName}
                  </h4>
                  <button
                    onClick={() => removeFromWatchlist(ipo.symbol || ipo.ipoName)}
                    className="ml-2 text-yellow-500 hover:text-yellow-600"
                  >
                    <Star className="h-4 w-4 fill-current" />
                  </button>
                </div>
                <p className="text-sm text-gray-500 truncate">
                  {ipo.ipoName}
                </p>
                <div className="flex items-center mt-1">
                  <span className="text-sm text-gray-500">
                    {ipo.priceBand?.min && ipo.priceBand?.max 
                      ? `${formatCurrency(ipo.priceBand.min)} - ${formatCurrency(ipo.priceBand.max)}`
                      : 'Price TBA'
                    }
                  </span>
                  {ipo.listingDate && (
                    <span className="ml-2 text-xs text-gray-400">
                      • {formatDate(ipo.listingDate)}
                    </span>
                  )}
                </div>
              </div>
              <div className="flex-shrink-0 ml-4">
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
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
          ))}
        </div>
      </div>
    </div>
  );
}
