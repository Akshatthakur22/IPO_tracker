import React from 'react';
import { 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  Users, 
  DollarSign, 
  BarChart3,
  Zap,
  Clock,
  Target
} from 'lucide-react';

const DynamicMetrics = ({ 
  ipo,
  gmpData = null,
  subscriptionData = null,
  marketData = null,
  className = ""
}) => {
  const getTrendIcon = (value) => {
    if (!value && value !== 0) return <Activity className="w-4 h-4 text-gray-400" />;
    if (value > 0) return <TrendingUp className="w-4 h-4 text-green-500" />;
    if (value < 0) return <TrendingDown className="w-4 h-4 text-red-500" />;
    return <Activity className="w-4 h-4 text-gray-400" />;
  };

  const getTrendColor = (value) => {
    if (!value && value !== 0) return 'text-gray-500';
    if (value > 0) return 'text-green-600';
    if (value < 0) return 'text-red-600';
    return 'text-gray-500';
  };

  const formatSubscriptionTimes = (times) => {
    if (!times) return 'TBD';
    if (times < 1) return 'Under subscribed';
    if (times < 2) return `${times.toFixed(1)}x`;
    if (times < 5) return `${times.toFixed(1)}x (Good)`;
    if (times < 10) return `${times.toFixed(1)}x (High)`;
    return `${times.toFixed(1)}x (Oversubscribed)`;
  };

  const getSubscriptionColor = (times) => {
    if (!times) return 'text-gray-500';
    if (times < 1) return 'text-red-600';
    if (times < 2) return 'text-orange-600';
    if (times < 5) return 'text-green-600';
    if (times < 10) return 'text-blue-600';
    return 'text-purple-600';
  };

  return (
    <div className={`space-y-4 ${className}`}>
      {/* GMP Section */}
      {gmpData && (
        <div className="bg-gradient-to-r from-green-50 to-emerald-50 rounded-lg p-4 border border-green-100">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              <Target className="w-4 h-4 text-green-600" />
              <span className="text-sm font-semibold text-green-800">Grey Market Premium</span>
            </div>
            {getTrendIcon(gmpData.change)}
          </div>
          <div className="flex items-center justify-between">
            <div>
              <div className={`text-2xl font-bold ${getTrendColor(gmpData.value)}`}>
                ₹{gmpData.value || 0}
              </div>
              {gmpData.percentage && (
                <div className={`text-sm ${getTrendColor(gmpData.percentage)}`}>
                  {gmpData.percentage > 0 ? '+' : ''}{gmpData.percentage}%
                </div>
              )}
            </div>
            <div className="text-right">
              <div className="text-xs text-green-600">vs Issue Price</div>
              <div className="text-sm font-medium text-green-800">
                ₹{ipo.minPrice || 0} - ₹{ipo.maxPrice || 0}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Subscription Section */}
      {subscriptionData && (
        <div className="bg-gradient-to-r from-blue-50 to-cyan-50 rounded-lg p-4 border border-blue-100">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              <Users className="w-4 h-4 text-blue-600" />
              <span className="text-sm font-semibold text-blue-800">Subscription Status</span>
            </div>
            <Zap className="w-4 h-4 text-blue-600" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className={`text-xl font-bold ${getSubscriptionColor(subscriptionData.overall)}`}>
                {formatSubscriptionTimes(subscriptionData.overall)}
              </div>
              <div className="text-xs text-blue-600">Overall</div>
            </div>
            <div className="space-y-2">
              <div className="flex justify-between text-xs">
                <span className="text-blue-700">QIB:</span>
                <span className="font-medium">{subscriptionData.qib?.toFixed(1) || 0}x</span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-blue-700">NII:</span>
                <span className="font-medium">{subscriptionData.nii?.toFixed(1) || 0}x</span>
              </div>
              <div className="flex justify-between text-xs">
                <span className="text-blue-700">Retail:</span>
                <span className="font-medium">{subscriptionData.retail?.toFixed(1) || 0}x</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Market Data Section */}
      {marketData && (
        <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg p-4 border border-purple-100">
          <div className="flex items-center justify-between mb-2">
            <div className="flex items-center space-x-2">
              <BarChart3 className="w-4 h-4 text-purple-600" />
              <span className="text-sm font-semibold text-purple-800">Market Performance</span>
            </div>
            <Clock className="w-4 h-4 text-purple-600" />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-xs text-purple-600 mb-1">Current Price</div>
              <div className="text-lg font-bold text-purple-900">
                ₹{marketData.currentPrice || 'TBD'}
              </div>
            </div>
            <div>
              <div className="text-xs text-purple-600 mb-1">Change</div>
              <div className={`text-lg font-bold ${getTrendColor(marketData.change)}`}>
                {marketData.change > 0 ? '+' : ''}{marketData.change}%
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Placeholder for Future Dynamic Data */}
      <div className="bg-gradient-to-r from-gray-50 to-gray-100 rounded-lg p-4 border border-gray-200">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center space-x-2">
            <Activity className="w-4 h-4 text-gray-500" />
            <span className="text-sm font-semibold text-gray-700">Live Data Coming Soon</span>
          </div>
          <div className="w-2 h-2 bg-gray-400 rounded-full"></div>
        </div>
        <div className="text-xs text-gray-500">
          Real-time GMP, subscription updates, and market data will be available here
        </div>
      </div>
    </div>
  );
};

export default DynamicMetrics;
