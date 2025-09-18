'use client';

import { useSession } from 'next-auth/react';
import DashboardLayout from '../components/DashboardLayout';
import WatchlistWidget from '../components/WatchlistWidget';
import { useIPOs, useWatchlist } from '../../../lib/hooks';
import { formatCurrency, formatDate } from '../../../utils/helpers';
import { Star } from 'lucide-react';
import Link from 'next/link';

export default function WatchlistPage() {
  const { data: session, status } = useSession();
  const { watchlist, addToWatchlist, removeFromWatchlist } = useWatchlist();
  const { data: ipoData, loading } = useIPOs({ limit: 100 });

  if (status === 'loading') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-bg">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-accent"></div>
      </div>
    );
  }

  if (status === 'unauthenticated') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-bg">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-text mb-4">Please sign in to access your watchlist</h1>
          <a
            href="/api/auth/signin"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-accent hover:bg-accent-hover"
          >
            Sign In
          </a>
        </div>
      </div>
    );
  }

  const allIPOs = ipoData?.data || [];
  const watchlistIPOs = allIPOs.filter(ipo => 
    watchlist.includes(ipo.symbol || ipo.ipoName)
  );

  return (
    <DashboardLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-text">My Watchlist</h1>
        <p className="mt-2 text-muted">
          Track your favorite IPOs and stay updated with their progress.
        </p>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="bg-card shadow rounded-lg p-6 animate-pulse">
              <div className="h-4 bg-secondary rounded w-3/4 mb-2"></div>
              <div className="h-3 bg-secondary rounded w-1/2 mb-4"></div>
              <div className="h-3 bg-secondary rounded w-2/3"></div>
            </div>
          ))}
        </div>
      ) : watchlistIPOs.length === 0 ? (
        <div className="text-center py-12">
          <Star className="mx-auto h-12 w-12 text-muted" />
          <h3 className="mt-2 text-sm font-medium text-text">No IPOs in your watchlist</h3>
          <p className="mt-1 text-sm text-muted">
            Start adding IPOs to your watchlist to track them here.
          </p>
          <div className="mt-6">
            <Link
              href="/ipos"
              className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-accent hover:bg-accent-hover"
            >
              Browse IPOs
            </Link>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {watchlistIPOs.map((ipo) => (
            <div key={ipo.id} className="bg-card shadow rounded-lg p-6 border border-border">
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h3 className="text-lg font-medium text-text truncate">
                    {ipo.symbol || ipo.ipoName}
                  </h3>
                  <p className="text-sm text-muted truncate mt-1">
                    {ipo.ipoName}
                  </p>
                </div>
                <button
                  onClick={() => removeFromWatchlist(ipo.symbol || ipo.ipoName)}
                  className="ml-2 text-yellow-500 hover:text-yellow-600"
                >
                  <Star className="h-5 w-5 fill-current" />
                </button>
              </div>

              <div className="mt-4 space-y-2">
                {ipo.priceBand?.min && ipo.priceBand?.max && (
                  <div className="text-sm text-muted">
                    <span className="font-medium">Price Band:</span>{' '}
                    {formatCurrency(ipo.priceBand.min)} - {formatCurrency(ipo.priceBand.max)}
                  </div>
                )}

                {ipo.listingDate && (
                  <div className="text-sm text-muted">
                    <span className="font-medium">Listing Date:</span>{' '}
                    {formatDate(ipo.listingDate)}
                  </div>
                )}

                {ipo.subscriptionDate && (
                  <div className="text-sm text-muted">
                    <span className="font-medium">Subscription:</span>{' '}
                    {formatDate(ipo.subscriptionDate)}
                  </div>
                )}

                <div className="flex items-center justify-between mt-4">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    ipo.status === 'upcoming' 
                      ? 'bg-accent/10 text-accent'
                      : ipo.status === 'listed'
                      ? 'bg-success/10 text-success'
                      : 'bg-secondary text-muted'
                  }`}>
                    {ipo.status}
                  </span>

                  <Link
                    href={`/ipos/${ipo.id}`}
                    className="text-sm text-accent hover:text-accent-hover"
                  >
                    View Details
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}
