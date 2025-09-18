'use client';

import { Calendar, DollarSign, Building, TrendingUp, Clock, ExternalLink } from 'lucide-react';
import { format, parseISO, isAfter, isBefore } from 'date-fns';

export default function IPOGrid({ ipos = [], loading = false, error = null }) {

  const getStatusBadge = (ipo) => {
    const now = new Date();
    const openDate = ipo.openDate ? parseISO(ipo.openDate) : null;
    const closeDate = ipo.closeDate ? parseISO(ipo.closeDate) : null;
    const listingDate = ipo.listingDate ? parseISO(ipo.listingDate) : null;

    if (openDate && closeDate) {
      if (isAfter(now, closeDate)) {
        if (listingDate && isAfter(now, listingDate)) {
          return { status: 'Listed', className: 'status-listed' };
        }
        return { status: 'Closed', className: 'status-closed' };
      }
      if (isAfter(now, openDate) && isBefore(now, closeDate)) {
        return { status: 'Current', className: 'status-current' };
      }
    }
    return { status: 'Upcoming', className: 'status-upcoming' };
  };

  const formatCurrency = (value) => {
    if (!value || isNaN(value)) return 'N/A';
    if (typeof value === 'number') {
      return `₹${value.toLocaleString()} Cr`;
    }
    return value;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    try {
      return format(parseISO(dateString), 'MMM dd, yyyy');
    } catch {
      return dateString;
    }
  };

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {[...Array(6)].map((_, i) => (
          <div key={i} className="card animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
            <div className="h-6 bg-gray-200 rounded w-1/2 mb-4"></div>
            <div className="space-y-2">
              <div className="h-3 bg-gray-200 rounded w-full"></div>
              <div className="h-3 bg-gray-200 rounded w-2/3"></div>
              <div className="h-3 bg-gray-200 rounded w-1/2"></div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 mb-4">
          <TrendingUp className="h-12 w-12 mx-auto mb-2" />
          <p className="text-lg font-medium">Failed to load IPOs</p>
          <p className="text-sm">{error}</p>
        </div>
      </div>
    );
  }

  if (ipos.length === 0) {
    return (
      <div className="text-center py-12">
        <TrendingUp className="h-12 w-12 mx-auto text-gray-400 mb-4" />
        <p className="text-lg font-medium text-gray-900 mb-2">No IPOs found</p>
        <p className="text-gray-600">No IPOs available at the moment</p>
      </div>
    );
  }

  // Safety check for ipos array
  if (!Array.isArray(ipos)) {
    console.error('IPOs is not an array:', ipos);
    return (
      <div className="text-center py-12">
        <TrendingUp className="h-12 w-12 mx-auto text-red-500 mb-4" />
        <h3 className="text-lg font-semibold text-gray-900 mb-2">Invalid data format</h3>
        <p className="text-gray-600 mb-4">IPO data is not in the expected format</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {ipos.map((ipo) => {
        try {
          // Add safety checks for IPO data
          if (!ipo || typeof ipo !== 'object') {
            console.warn('Invalid IPO data:', ipo);
            return null;
          }

          const statusInfo = getStatusBadge(ipo);
          
          return (
          <div key={ipo.id || Math.random()} className="card card-hover group cursor-pointer" onClick={() => window.location.href = `/ipos/${ipo.id}`}>
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h3 className="text-lg font-semibold text-gray-900 mb-1 group-hover:text-primary-600 transition-colors">
                    {ipo.name || 'Unknown Company'}
                  </h3>
                  <p className="text-sm text-gray-600 font-mono">
                    {ipo.symbol || 'N/A'}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">{ipo.sector || 'Technology'}</p>
                </div>
                <span className={`status-badge ${statusInfo.className}`}>
                  {statusInfo.status}
                </span>
              </div>

              <div className="space-y-3">
                <div className="flex items-center text-sm text-gray-600">
                  <Building className="h-4 w-4 mr-2 text-gray-400" />
                  <span>{ipo.exchange || 'NSE/BSE'}</span>
                  <span className="mx-2">•</span>
                  <span>{ipo.ipoType || 'Mainboard'}</span>
                </div>

                {ipo.priceBand && ipo.priceBand.min && ipo.priceBand.max && (
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center text-gray-600">
                      <DollarSign className="h-4 w-4 mr-2 text-gray-400" />
                      <span>Price Band</span>
                    </div>
                    <div className="text-right">
                      <span className="font-medium">
                        ₹{ipo.priceBand.min} - ₹{ipo.priceBand.max}
                      </span>
                      <div className="text-xs text-gray-500">per share</div>
                    </div>
                  </div>
                )}

                {ipo.issueSize && (
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center text-gray-600">
                      <TrendingUp className="h-4 w-4 mr-2 text-gray-400" />
                      <span>Issue Size</span>
                    </div>
                    <div className="text-right">
                      <span className="font-medium">{formatCurrency(ipo.issueSize)}</span>
                      <div className="text-xs text-gray-500">total issue</div>
                    </div>
                  </div>
                )}

                {ipo.marketCap && (
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center text-gray-600">
                      <TrendingUp className="h-4 w-4 mr-2 text-gray-400" />
                      <span>Market Cap</span>
                    </div>
                    <span className="font-medium">{formatCurrency(ipo.marketCap)}</span>
                  </div>
                )}

                <div className="grid grid-cols-2 gap-3 text-sm">
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Open Date</div>
                    <div className="font-medium">{formatDate(ipo.openDate)}</div>
                  </div>
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Close Date</div>
                    <div className="font-medium">{formatDate(ipo.closeDate)}</div>
                  </div>
                </div>

                {ipo.listingDate && (
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center text-gray-600">
                      <Calendar className="h-4 w-4 mr-2 text-gray-400" />
                      <span>Listing Date</span>
                    </div>
                    <span className="font-medium">{formatDate(ipo.listingDate)}</span>
                  </div>
                )}

                {ipo.lotSize && (
                  <div className="flex items-center justify-between text-sm">
                    <div className="flex items-center text-gray-600">
                      <Clock className="h-4 w-4 mr-2 text-gray-400" />
                      <span>Lot Size</span>
                    </div>
                    <span className="font-medium">{ipo.lotSize}</span>
                  </div>
                )}

                {/* Days remaining for upcoming IPOs */}
                {ipo.status === 'upcoming' && ipo.openDate && (
                  <div className="bg-blue-50 rounded-lg p-3">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-blue-700">Days to Open</span>
                      <span className="text-lg font-bold text-blue-900">
                        {Math.ceil((new Date(ipo.openDate) - new Date()) / (1000 * 60 * 60 * 24))} days
                      </span>
                    </div>
                  </div>
                )}

                {/* Days remaining for current IPOs */}
                {ipo.status === 'current' && ipo.closeDate && (
                  <div className="bg-green-50 rounded-lg p-3">
                    <div className="flex items-center justify-between">
                      <span className="text-sm text-green-700">Days to Close</span>
                      <span className="text-lg font-bold text-green-900">
                        {Math.ceil((new Date(ipo.closeDate) - new Date()) / (1000 * 60 * 60 * 24))} days
                      </span>
                    </div>
                  </div>
                )}
              </div>

              <div className="mt-4 pt-4 border-t border-gray-200">
                <button className="w-full btn btn-secondary text-sm flex items-center justify-center space-x-2 group-hover:bg-primary-50 group-hover:text-primary-600 transition-colors">
                  <span>View Details</span>
                  <ExternalLink className="h-4 w-4" />
                </button>
              </div>
            </div>
            );
          } catch (error) {
            console.error('Error rendering IPO:', ipo, error);
            return (
              <div key={ipo?.id || Math.random()} className="card">
                <div className="p-4 text-center text-red-500">
                  <p>Error loading IPO data</p>
                  <p className="text-sm">{error.message}</p>
                </div>
              </div>
            );
          }
        })}
    </div>
  );
}