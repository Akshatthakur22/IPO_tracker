'use client';

import { useState, useEffect } from 'react';
import { useSession } from 'next-auth/react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { 
  ArrowLeft, 
  Calendar, 
  DollarSign, 
  TrendingUp, 
  TrendingDown,
  BarChart3,
  Users,
  Clock,
  Star,
  Share2,
  Download,
  RefreshCw,
  AlertCircle,
  CheckCircle,
  ExternalLink,
  Building2,
  Target,
  PieChart,
  Activity
} from 'lucide-react';
import EnhancedIPOCard from '../../components/EnhancedIPOCard';
import { useIPO, useWatchlist } from '../../../lib/hooks';
import { formatCurrency, formatDate, calculateDaysRemaining } from '../../../utils/helpers';

export default function IPODetailPage({ params }) {
  const { data: session, status } = useSession();
  const router = useRouter();
  const [activeTab, setActiveTab] = useState('overview');
  const [refreshing, setRefreshing] = useState(false);

  const ipoId = params.id;

  // Debug logging
  useEffect(() => {
    console.log('IPODetailPage: ipoId changed to:', ipoId);
  }, [ipoId]);

  // Fetch IPO data
  const { 
    data: ipo, 
    loading: ipoLoading, 
    error: ipoError, 
    refetch: refetchIPO 
  } = useIPO(ipoId);

  // Live data will be implemented later

  // Watchlist functionality
  const { isInWatchlist, addToWatchlist, removeFromWatchlist } = useWatchlist();

  // No authentication required - public access

  const handleRefresh = async () => {
    setRefreshing(true);
    await Promise.all([
      refetchIPO(),
      // Add other refetch calls here
    ]);
    setRefreshing(false);
  };

  if (ipoLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-bg">
        <div className="animate-spin rounded-full h-12 w-12 border-2 border-accent border-t-transparent"></div>
      </div>
    );
  }

  if (ipoError || !ipo) {
    return (
      <div className="min-h-screen bg-bg flex items-center justify-center">
        <div className="max-w-md w-full bg-card shadow-lg rounded-lg p-6 text-center border border-border">
          <AlertCircle className="w-12 h-12 text-danger mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-text mb-2">IPO Not Found</h2>
          <p className="text-muted mb-4">
            The IPO you're looking for doesn't exist or has been removed.
          </p>
          <Link
            href="/ipos"
            className="inline-flex items-center px-4 py-2 bg-accent text-white rounded-lg hover:bg-accent-hover transition-colors"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Back to IPOs
          </Link>
        </div>
      </div>
    );
  }

  const daysRemaining = calculateDaysRemaining(ipo.status, ipo.openDate, ipo.closeDate);

  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'details', label: 'Detailed Data', icon: PieChart },
  ];

  const getStatusColor = (status) => {
    const colors = {
      upcoming: "bg-blue-100 text-blue-800",
      open: "bg-green-100 text-green-800",
      closed: "bg-orange-100 text-orange-800",
      listed: "bg-purple-100 text-purple-800",
    };
    return colors[status?.toLowerCase()] || "bg-gray-100 text-gray-800";
  };

  const getGMPColor = (value) => {
    if (!value && value !== 0) return "text-gray-600";
    if (value > 0) return "text-green-600";
    if (value < 0) return "text-red-600";
    return "text-gray-600";
  };

  return (
    <div className="min-h-screen bg-bg">
      {/* Header */}
      <div className="bg-card border-b border-border sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Link
                href="/ipos"
                className="flex items-center text-muted hover:text-text transition-colors"
              >
                <ArrowLeft className="w-5 h-5 mr-2" />
                Back to IPOs
              </Link>
              <div className="h-6 w-px bg-border"></div>
              <div>
                <h1 className="text-2xl font-bold text-text">{ipo.symbol}</h1>
                <p className="text-muted">{ipo.name}</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-3">
              <button
                onClick={handleRefresh}
                disabled={refreshing}
                className="flex items-center px-3 py-2 text-muted hover:text-text border border-border rounded-lg hover:bg-secondary transition-colors disabled:opacity-50"
              >
                <RefreshCw className={`w-4 h-4 mr-2 ${refreshing ? 'animate-spin' : ''}`} />
                Refresh
              </button>
              
              {session ? (
                <button
                  onClick={() => isInWatchlist(ipo.id) ? removeFromWatchlist(ipo.id) : addToWatchlist(ipo.id)}
                  className={`flex items-center px-3 py-2 rounded-lg transition-colors ${
                    isInWatchlist(ipo.id)
                      ? 'bg-yellow-100 text-yellow-700 border border-yellow-300'
                      : 'text-muted hover:text-text border border-border hover:bg-secondary'
                  }`}
                >
                  <Star className={`w-4 h-4 mr-2 ${isInWatchlist(ipo.id) ? 'fill-current' : ''}`} />
                  {isInWatchlist(ipo.id) ? 'Watching' : 'Watch'}
                </button>
              ) : (
                <Link
                  href="/app"
                  className="flex items-center px-3 py-2 text-muted hover:text-text border border-border rounded-lg hover:bg-secondary transition-colors"
                >
                  <Star className="w-4 h-4 mr-2" />
                  Sign In to Watch
                </Link>
              )}
              
              <button className="flex items-center px-3 py-2 text-muted hover:text-text border border-border rounded-lg hover:bg-secondary transition-colors">
                <Share2 className="w-4 h-4 mr-2" />
                Share
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* IPO Card */}
        <div className="mb-8">
          <EnhancedIPOCard
            ipo={ipo}
            showAnalytics={true}
            compact={false}
          />
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-8">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6">
              {tabs.map((tab) => {
                const Icon = tab.icon;
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                    }`}
                  >
                    <Icon className="w-4 h-4 mr-2" />
                    {tab.label}
                  </button>
                );
              })}
            </nav>
          </div>

          <div className="p-6">
            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="space-y-8">
                {/* Key Metrics */}
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                  <div className="bg-gray-50 rounded-lg p-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-600">Issue Size</span>
                      <DollarSign className="w-4 h-4 text-gray-400" />
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      {ipo.issueSize ? `₹${ipo.issueSize} Cr` : 'TBA'}
                    </div>
                  </div>

                  <div className="bg-gray-50 rounded-lg p-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-600">Price Band</span>
                      <Target className="w-4 h-4 text-gray-400" />
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      ₹{ipo.minPrice || 0} - ₹{ipo.maxPrice || 0}
                    </div>
                  </div>

                  <div className="bg-gray-50 rounded-lg p-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-600">Market Cap</span>
                      <Building2 className="w-4 h-4 text-gray-400" />
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      {ipo.marketCap ? `₹${ipo.marketCap} Cr` : 'TBA'}
                    </div>
                  </div>

                  <div className="bg-gray-50 rounded-lg p-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-600">PE Ratio</span>
                      <TrendingUp className="w-4 h-4 text-gray-400" />
                    </div>
                    <div className="text-2xl font-bold text-gray-900">
                      {ipo.peRatio || 'TBA'}
                    </div>
                  </div>
                </div>

                {/* Financial Metrics */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Financial Metrics</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                    <div>
                      <span className="text-sm font-medium text-gray-600">Market Cap</span>
                      <div className="text-lg font-semibold text-gray-900">
                        {ipo.marketCap ? `₹${ipo.marketCap} Cr` : 'TBA'}
                      </div>
                    </div>
                    <div>
                      <span className="text-sm font-medium text-gray-600">PE Ratio</span>
                      <div className="text-lg font-semibold text-gray-900">
                        {ipo.peRatio || 'TBA'}
                      </div>
                    </div>
                    <div>
                      <span className="text-sm font-medium text-gray-600">EPS</span>
                      <div className="text-lg font-semibold text-gray-900">
                        {ipo.financialMetrics?.eps || 'TBA'}
                      </div>
                    </div>
                    <div>
                      <span className="text-sm font-medium text-gray-600">Book Value</span>
                      <div className="text-lg font-semibold text-gray-900">
                        {ipo.financialMetrics?.book_value || 'TBA'}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Allocation Splits */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Allocation Splits</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div className="text-center">
                      <div className="text-3xl font-bold text-blue-600 mb-2">
                        {ipo.allocationSplits?.qib_split || 'TBA'}
                      </div>
                      <div className="text-sm font-medium text-gray-600">QIB</div>
                      <div className="text-xs text-gray-500">Qualified Institutional Buyers</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-green-600 mb-2">
                        {ipo.allocationSplits?.nii_split || 'TBA'}
                      </div>
                      <div className="text-sm font-medium text-gray-600">NII</div>
                      <div className="text-xs text-gray-500">Non-Institutional Investors</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-purple-600 mb-2">
                        {ipo.allocationSplits?.retail_split || 'TBA'}
                      </div>
                      <div className="text-sm font-medium text-gray-600">Retail</div>
                      <div className="text-xs text-gray-500">Retail Individual Investors</div>
                    </div>
                  </div>
                </div>

                {/* Timeline */}
                <div className="bg-gray-50 rounded-lg p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">IPO Timeline</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div className="text-center">
                      <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                        <Calendar className="w-6 h-6 text-blue-600" />
                      </div>
                      <h4 className="font-medium text-gray-900">Open Date</h4>
                      <p className="text-sm text-gray-600">
                        {ipo.openDate ? formatDate(ipo.openDate) : 'TBD'}
                      </p>
                    </div>
                    <div className="text-center">
                      <div className="w-12 h-12 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-3">
                        <Clock className="w-6 h-6 text-orange-600" />
                      </div>
                      <h4 className="font-medium text-gray-900">Close Date</h4>
                      <p className="text-sm text-gray-600">
                        {ipo.closeDate ? formatDate(ipo.closeDate) : 'TBD'}
                      </p>
                    </div>
                    <div className="text-center">
                      <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                        <TrendingUp className="w-6 h-6 text-green-600" />
                      </div>
                      <h4 className="font-medium text-gray-900">Listing Date</h4>
                      <p className="text-sm text-gray-600">
                        {ipo.listingDate ? formatDate(ipo.listingDate) : 'TBD'}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Company Details */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Company Information</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Sector</h4>
                      <p className="text-gray-600">{ipo.sector || 'Not specified'}</p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Exchange</h4>
                      <p className="text-gray-600">{ipo.exchange || 'Not specified'}</p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">IPO Type</h4>
                      <p className="text-gray-600">{ipo.ipoType || 'Not specified'}</p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Registrar</h4>
                      <p className="text-gray-600">{ipo.companyDetails?.registrar || 'Not specified'}</p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Lead Manager</h4>
                      <p className="text-gray-600">{ipo.leadManager || 'Not specified'}</p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Lot Size</h4>
                      <p className="text-gray-600">{ipo.lotSize || 'Not specified'}</p>
                    </div>
                  </div>
                </div>

                {/* Promoter Holdings */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Promoter Holdings</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="text-center">
                      <div className="text-3xl font-bold text-blue-600 mb-2">
                        {ipo.companyDetails?.promoter_holding_pre || 'TBA'}
                      </div>
                      <div className="text-sm font-medium text-gray-600">Pre-IPO</div>
                    </div>
                    <div className="text-center">
                      <div className="text-3xl font-bold text-green-600 mb-2">
                        {ipo.companyDetails?.promoter_holding_post || 'TBA'}
                      </div>
                      <div className="text-sm font-medium text-gray-600">Post-IPO</div>
                    </div>
                  </div>
                </div>

                {/* Investment Details */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Investment Details</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Min Investment</h4>
                      <p className="text-lg font-semibold text-gray-900">
                        ₹{((ipo.lotSize || 100) * (ipo.minPrice || 0)).toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Max Investment</h4>
                      <p className="text-lg font-semibold text-gray-900">
                        ₹{((ipo.lotSize || 100) * (ipo.maxPrice || 0)).toLocaleString()}
                      </p>
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900 mb-2">Lot Size</h4>
                      <p className="text-lg font-semibold text-gray-900">
                        {ipo.lotSize || 'TBA'}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Company Objectives */}
                {ipo.companyDetails?.objectives && (
                  <div className="bg-white rounded-lg border border-gray-200 p-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">Company Objectives</h3>
                    <p className="text-gray-700 leading-relaxed">
                      {ipo.companyDetails.objectives}
                    </p>
                  </div>
                )}

                {/* Investor Information */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Investor Information</h3>
                  <div className="space-y-4">
                    {ipo.investorInfo?.past_performance && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-2">Past Performance</h4>
                        <p className="text-gray-700">{ipo.investorInfo.past_performance}</p>
                      </div>
                    )}
                    {ipo.investorInfo?.peer_comparison && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-2">Peer Comparison</h4>
                        <p className="text-gray-700">{ipo.investorInfo.peer_comparison}</p>
                      </div>
                    )}
                  </div>
                </div>

                {/* Data Quality */}
                {ipo.validationErrors && ipo.validationErrors.length > 0 && (
                  <div className="bg-yellow-50 rounded-lg border border-yellow-200 p-6">
                    <h3 className="text-lg font-semibold text-yellow-800 mb-4">Data Quality Notes</h3>
                    <div className="space-y-2">
                      {ipo.validationErrors.map((error, index) => (
                        <div key={index} className="text-sm text-yellow-700">
                          • {error}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Detailed Data Tab */}
            {activeTab === 'details' && (
              <div className="space-y-6">
                {/* Raw Data Display */}
                <div className="bg-white rounded-lg border border-gray-200 p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">Complete IPO Data</h3>
                  
                  {/* Basic Information */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Basic Information</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div><span className="font-medium">IPO Name:</span> {ipo.name}</div>
                      <div><span className="font-medium">Symbol:</span> {ipo.symbol}</div>
                      <div><span className="font-medium">Exchange:</span> {ipo.exchange}</div>
                      <div><span className="font-medium">IPO Type:</span> {ipo.ipoType}</div>
                      <div><span className="font-medium">Status:</span> {ipo.status}</div>
                      <div><span className="font-medium">Sector:</span> {ipo.sector}</div>
                    </div>
                  </div>

                  {/* Dates Information */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Important Dates</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div><span className="font-medium">Open Date:</span> {ipo.openDate || 'TBA'}</div>
                      <div><span className="font-medium">Close Date:</span> {ipo.closeDate || 'TBA'}</div>
                      <div><span className="font-medium">Listing Date:</span> {ipo.listingDate || 'TBA'}</div>
                      <div><span className="font-medium">Allotment Date:</span> {ipo.dates?.allotment_date || 'TBA'}</div>
                      <div><span className="font-medium">Refund Date:</span> {ipo.dates?.refund_date || 'TBA'}</div>
                    </div>
                  </div>

                  {/* Pricing Information */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Pricing & Allocation</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div><span className="font-medium">Price Band:</span> ₹{ipo.minPrice} - ₹{ipo.maxPrice}</div>
                      <div><span className="font-medium">Lot Size:</span> {ipo.lotSize}</div>
                      <div><span className="font-medium">Issue Size:</span> {ipo.issueSize ? `₹${ipo.issueSize} Cr` : 'TBA'}</div>
                      <div><span className="font-medium">Market Cap:</span> {ipo.marketCap ? `₹${ipo.marketCap} Cr` : 'TBA'}</div>
                    </div>
                  </div>

                  {/* Financial Metrics */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Financial Metrics</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div><span className="font-medium">PE Ratio:</span> {ipo.peRatio || 'TBA'}</div>
                      <div><span className="font-medium">EPS:</span> {ipo.financialMetrics?.eps || 'TBA'}</div>
                      <div><span className="font-medium">Book Value:</span> {ipo.financialMetrics?.book_value || 'TBA'}</div>
                      <div><span className="font-medium">ROCE:</span> {ipo.financialMetrics?.roce || 'TBA'}</div>
                    </div>
                  </div>

                  {/* Allocation Splits */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Allocation Splits</h4>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                      <div><span className="font-medium">QIB:</span> {ipo.allocationSplits?.qib_split || 'TBA'}</div>
                      <div><span className="font-medium">NII:</span> {ipo.allocationSplits?.nii_split || 'TBA'}</div>
                      <div><span className="font-medium">Retail:</span> {ipo.allocationSplits?.retail_split || 'TBA'}</div>
                    </div>
                  </div>

                  {/* Company Details */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Company Details</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div><span className="font-medium">Registrar:</span> {ipo.companyDetails?.registrar || 'TBA'}</div>
                      <div><span className="font-medium">Lead Manager:</span> {ipo.leadManager || 'TBA'}</div>
                      <div><span className="font-medium">Pre-IPO Holding:</span> {ipo.companyDetails?.promoter_holding_pre || 'TBA'}</div>
                      <div><span className="font-medium">Post-IPO Holding:</span> {ipo.companyDetails?.promoter_holding_post || 'TBA'}</div>
                    </div>
                    {ipo.companyDetails?.objectives && (
                      <div className="mt-4">
                        <span className="font-medium">Objectives:</span>
                        <p className="text-gray-700 mt-1">{ipo.companyDetails.objectives}</p>
                      </div>
                    )}
                  </div>

                  {/* Investor Information */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Investor Information</h4>
                    <div className="space-y-2 text-sm">
                      {ipo.investorInfo?.past_performance && (
                        <div>
                          <span className="font-medium">Past Performance:</span>
                          <p className="text-gray-700 mt-1">{ipo.investorInfo.past_performance}</p>
                        </div>
                      )}
                      {ipo.investorInfo?.peer_comparison && (
                        <div>
                          <span className="font-medium">Peer Comparison:</span>
                          <p className="text-gray-700 mt-1">{ipo.investorInfo.peer_comparison}</p>
                        </div>
                      )}
                      {ipo.investorInfo?.anchor_investors && (
                        <div>
                          <span className="font-medium">Anchor Investors:</span>
                          <p className="text-gray-700 mt-1">{ipo.investorInfo.anchor_investors}</p>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Metadata */}
                  <div className="mb-6">
                    <h4 className="font-medium text-gray-900 mb-3">Data Source & Quality</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div><span className="font-medium">Data Source:</span> {ipo.metadata?.data_source || 'TBA'}</div>
                      <div><span className="font-medium">Last Updated:</span> {ipo.updatedAt ? new Date(ipo.updatedAt).toLocaleString() : 'TBA'}</div>
                    </div>
                    {ipo.validationErrors && ipo.validationErrors.length > 0 && (
                      <div className="mt-4">
                        <span className="font-medium text-yellow-800">Validation Errors:</span>
                        <ul className="list-disc list-inside text-yellow-700 mt-1">
                          {ipo.validationErrors.map((error, index) => (
                            <li key={index}>{error}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>

                {/* Future Features */}
                <div className="bg-blue-50 rounded-lg border border-blue-200 p-6">
                  <h3 className="text-lg font-semibold text-blue-900 mb-4">Coming Soon Features</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div className="bg-white p-3 rounded-lg">
                      <div className="font-medium text-blue-900">Live GMP Data</div>
                      <div className="text-blue-700">Real-time premium tracking</div>
                    </div>
                    <div className="bg-white p-3 rounded-lg">
                      <div className="font-medium text-blue-900">Subscription Status</div>
                      <div className="text-blue-700">Category-wise subscription</div>
                    </div>
                    <div className="bg-white p-3 rounded-lg">
                      <div className="font-medium text-blue-900">Market Analytics</div>
                      <div className="text-blue-700">Advanced insights & trends</div>
                    </div>
                    <div className="bg-white p-3 rounded-lg">
                      <div className="font-medium text-blue-900">Risk Analysis</div>
                      <div className="text-blue-700">Investment risk assessment</div>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}