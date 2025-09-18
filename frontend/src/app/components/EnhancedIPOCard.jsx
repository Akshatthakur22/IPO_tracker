import React from 'react';
import Link from 'next/link';
import { 
  Calendar, 
  Clock, 
  DollarSign, 
  TrendingUp, 
  Building2, 
  Target,
  Star,
  Eye,
  BarChart3,
  Users,
  Activity,
  Zap,
  TrendingDown,
  Percent,
  Award,
  Globe,
  Briefcase,
  ArrowRight
} from 'lucide-react';
import LiveDataIndicator from './LiveDataIndicator';
import DynamicMetrics from './DynamicMetrics';

const EnhancedIPOCard = ({ ipo, compact = false, session }) => {
  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'open':
        return 'bg-success/10 text-success border-success/20';
      case 'upcoming':
        return 'bg-accent/10 text-accent border-accent/20';
      case 'closed':
        return 'bg-danger/10 text-danger border-danger/20';
      case 'listed':
        return 'bg-accent/10 text-accent border-accent/20';
      default:
        return 'bg-secondary text-muted border-border';
    }
  };

  const getStatusIcon = (status) => {
    switch (status?.toLowerCase()) {
      case 'open':
        return <Activity className="w-4 h-4" />;
      case 'upcoming':
        return <Clock className="w-4 h-4" />;
      case 'closed':
        return <Calendar className="w-4 h-4" />;
      case 'listed':
        return <TrendingUp className="w-4 h-4" />;
      default:
        return <Clock className="w-4 h-4" />;
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'TBD';
    return new Date(dateString).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    });
  };

  const calculateDaysRemaining = (closeDate) => {
    if (!closeDate) return null;
    const today = new Date();
    const close = new Date(closeDate);
    const diffTime = close - today;
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  const formatCurrency = (amount) => {
    if (!amount) return 'TBA';
    return `₹${amount.toLocaleString()} Cr`;
  };

  const daysRemaining = calculateDaysRemaining(ipo.closeDate);

  if (compact) {
    return (
      <Link href={`/ipos/${ipo.id}`} className="block">
        <div className="bg-card rounded-lg border border-border p-3 hover:shadow-md transition-all duration-200 hover:border-accent/30">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-gradient-to-br from-accent to-accent-hover rounded-md flex items-center justify-center">
                <span className="text-sm font-bold text-white">
                  {ipo.symbol?.charAt(0) || '?'}
                </span>
              </div>
              <div className="min-w-0 flex-1">
                <h3 className="font-semibold text-text text-sm truncate">{ipo.name}</h3>
                <p className="text-xs text-muted">{ipo.symbol}</p>
              </div>
            </div>
            <span className={`px-2 py-1 rounded-full text-xs font-medium border ${getStatusColor(ipo.status)}`}>
              {ipo.status?.toUpperCase() || 'UNKNOWN'}
            </span>
          </div>
          
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className="flex justify-between">
              <span className="text-muted">Price:</span>
              <span className="font-medium text-text">₹{ipo.minPrice || 0}-{ipo.maxPrice || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted">Size:</span>
              <span className="font-medium text-text">{ipo.issueSize || 'TBA'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted">Open:</span>
              <span className="font-medium text-text">{formatDate(ipo.openDate)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted">Close:</span>
              <span className="font-medium text-text">{formatDate(ipo.closeDate)}</span>
            </div>
          </div>
        </div>
      </Link>
    );
  }

  return (
    <div className="bg-card rounded-lg border border-border hover:shadow-lg transition-all duration-200 hover:border-accent/30 group overflow-hidden">
      <Link href={`/ipos/${ipo.id}`} className="block">
        {/* Header */}
        <div className="p-4 border-b border-border">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-3 flex-1 min-w-0">
              <div className="w-10 h-10 bg-gradient-to-br from-accent to-accent-hover rounded-lg flex items-center justify-center text-white font-bold text-sm shadow-md flex-shrink-0">
                {ipo.symbol?.charAt(0) || '?'}
              </div>
              <div className="min-w-0 flex-1">
                <h3 className="text-base font-bold text-text group-hover:text-accent transition-colors truncate">
                  {ipo.name}
                </h3>
                <p className="text-sm text-muted">{ipo.symbol}</p>
                <div className="flex items-center space-x-2 mt-1">
                  <span className="text-xs text-muted truncate">{ipo.exchange}</span>
                  <span className="text-xs text-muted">•</span>
                  <span className="text-xs text-muted truncate">{ipo.ipoType}</span>
                </div>
              </div>
            </div>
            <div className="flex flex-col items-end space-y-1 flex-shrink-0 ml-2">
              <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-semibold border ${getStatusColor(ipo.status)}`}>
                {getStatusIcon(ipo.status)}
                <span className="ml-1">{ipo.status?.toUpperCase() || 'UNKNOWN'}</span>
              </span>
              {daysRemaining !== null && (
                <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                  daysRemaining > 0 
                    ? 'bg-success/10 text-success' 
                    : 'bg-danger/10 text-danger'
                }`}>
                  {daysRemaining > 0 ? `${daysRemaining}d left` : 'Closed'}
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="p-4">
          {/* Key Financial Metrics */}
          <div className="grid grid-cols-2 gap-3 mb-4">
            <div className="bg-gradient-to-br from-success/5 to-success/10 rounded-lg p-3 border border-success/20">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-semibold text-success uppercase tracking-wide">Price Band</span>
                <Target className="w-3 h-3 text-success" />
              </div>
              <p className="text-sm font-bold text-text">
                ₹{ipo.minPrice || 0} - ₹{ipo.maxPrice || 0}
              </p>
            </div>
            <div className="bg-gradient-to-br from-accent/5 to-accent/10 rounded-lg p-3 border border-accent/20">
              <div className="flex items-center justify-between mb-1">
                <span className="text-xs font-semibold text-accent uppercase tracking-wide">Lot Size</span>
                <Building2 className="w-3 h-3 text-accent" />
              </div>
              <p className="text-sm font-bold text-text">{ipo.lotSize || 'TBA'}</p>
            </div>
          </div>

          {/* Additional Metrics */}
          <div className="grid grid-cols-3 gap-2 mb-4">
            <div className="text-center">
              <div className="text-xs text-muted mb-1">Issue Size</div>
              <div className="text-xs font-semibold text-text">
                {ipo.issueSize ? formatCurrency(ipo.issueSize) : 'TBA'}
              </div>
            </div>
            <div className="text-center">
              <div className="text-xs text-muted mb-1">Market Cap</div>
              <div className="text-xs font-semibold text-text">
                {ipo.marketCap ? formatCurrency(ipo.marketCap) : 'TBA'}
              </div>
            </div>
            <div className="text-center">
              <div className="text-xs text-muted mb-1">PE Ratio</div>
              <div className="text-xs font-semibold text-text">
                {ipo.peRatio || 'TBA'}
              </div>
            </div>
          </div>

          {/* Timeline */}
          <div className="space-y-2 mb-4">
            <div className="flex items-center justify-between py-2 px-3 bg-secondary rounded-lg">
              <div className="flex items-center space-x-2">
                <Calendar className="w-3 h-3 text-muted" />
                <span className="text-xs font-medium text-text">Open Date</span>
              </div>
              <span className="text-xs font-semibold text-text">{formatDate(ipo.openDate)}</span>
            </div>
            <div className="flex items-center justify-between py-2 px-3 bg-secondary rounded-lg">
              <div className="flex items-center space-x-2">
                <Clock className="w-3 h-3 text-muted" />
                <span className="text-xs font-medium text-text">Close Date</span>
              </div>
              <span className="text-xs font-semibold text-text">{formatDate(ipo.closeDate)}</span>
            </div>
            <div className="flex items-center justify-between py-2 px-3 bg-secondary rounded-lg">
              <div className="flex items-center space-x-2">
                <TrendingUp className="w-3 h-3 text-muted" />
                <span className="text-xs font-medium text-text">Listing Date</span>
              </div>
              <span className="text-xs font-semibold text-text">{formatDate(ipo.listingDate)}</span>
            </div>
          </div>


          {/* Live Data Indicator */}
          <div className="mb-3">
            <LiveDataIndicator 
              gmpData={ipo.gmpData}
              subscriptionData={ipo.subscriptionData}
              isLive={ipo.isLive}
              lastUpdated={ipo.lastUpdated}
              className="justify-center"
            />
          </div>

          {/* Dynamic Metrics - Future Ready */}
          <div className="mb-4">
            <DynamicMetrics 
              ipo={ipo}
              gmpData={ipo.gmpData}
              subscriptionData={ipo.subscriptionData}
              marketData={ipo.marketData}
            />
          </div>

          {/* Action Buttons */}
          <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-3">
            <button className="flex-1 bg-accent text-white py-2 px-4 rounded-lg text-sm font-semibold hover:bg-accent-hover transition-all duration-200 shadow-md hover:shadow-lg flex items-center justify-center">
              <span className="hidden sm:inline">View Full Details</span>
              <span className="sm:hidden">View Details</span>
              <ArrowRight className="w-4 h-4 ml-2" />
            </button>
            {session && (
              <button className="px-4 py-2 border border-border text-text rounded-lg text-sm font-medium hover:bg-secondary transition-colors flex items-center justify-center">
                <Star className="w-4 h-4" />
                <span className="ml-2 sm:hidden">Watch</span>
              </button>
            )}
          </div>
        </div>
      </Link>
    </div>
  );
};

export default EnhancedIPOCard;