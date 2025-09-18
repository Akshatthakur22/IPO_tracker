import React, { useState, useEffect } from 'react';
import { Zap, Wifi, WifiOff, TrendingUp, TrendingDown, Activity } from 'lucide-react';

const LiveDataIndicator = ({ 
  gmpData = null, 
  subscriptionData = null, 
  isLive = false,
  lastUpdated = null,
  className = ""
}) => {
  const [isOnline, setIsOnline] = useState(true);
  const [timeAgo, setTimeAgo] = useState('');

  useEffect(() => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);

    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);

  useEffect(() => {
    if (lastUpdated) {
      const updateTimeAgo = () => {
        const now = new Date();
        const updated = new Date(lastUpdated);
        const diffInSeconds = Math.floor((now - updated) / 1000);
        
        if (diffInSeconds < 60) {
          setTimeAgo(`${diffInSeconds}s ago`);
        } else if (diffInSeconds < 3600) {
          setTimeAgo(`${Math.floor(diffInSeconds / 60)}m ago`);
        } else {
          setTimeAgo(`${Math.floor(diffInSeconds / 3600)}h ago`);
        }
      };

      updateTimeAgo();
      const interval = setInterval(updateTimeAgo, 1000);
      return () => clearInterval(interval);
    }
  }, [lastUpdated]);

  const getGMPColor = (value) => {
    if (!value && value !== 0) return 'text-gray-500';
    if (value > 0) return 'text-green-600';
    if (value < 0) return 'text-red-600';
    return 'text-gray-500';
  };

  const getGMPIcon = (value) => {
    if (!value && value !== 0) return <Activity className="w-3 h-3" />;
    if (value > 0) return <TrendingUp className="w-3 h-3" />;
    if (value < 0) return <TrendingDown className="w-3 h-3" />;
    return <Activity className="w-3 h-3" />;
  };

  return (
    <div className={`flex items-center space-x-2 ${className}`}>
      {/* Live Status */}
      <div className="flex items-center space-x-1">
        {isLive ? (
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span className="text-xs font-medium text-green-600">LIVE</span>
          </div>
        ) : (
          <div className="flex items-center space-x-1">
            <div className="w-2 h-2 bg-gray-400 rounded-full"></div>
            <span className="text-xs text-gray-500">STATIC</span>
          </div>
        )}
      </div>

      {/* Connection Status */}
      <div className="flex items-center space-x-1">
        {isOnline ? (
          <Wifi className="w-3 h-3 text-green-500" />
        ) : (
          <WifiOff className="w-3 h-3 text-red-500" />
        )}
      </div>

      {/* GMP Data */}
      {gmpData && (
        <div className={`flex items-center space-x-1 ${getGMPColor(gmpData.value)}`}>
          {getGMPIcon(gmpData.value)}
          <span className="text-xs font-medium">
            GMP: ₹{gmpData.value || 0}
            {gmpData.percentage && ` (${gmpData.percentage}%)`}
          </span>
        </div>
      )}

      {/* Subscription Data */}
      {subscriptionData && (
        <div className="flex items-center space-x-1 text-blue-600">
          <Zap className="w-3 h-3" />
          <span className="text-xs font-medium">
            {subscriptionData.times}x subscribed
          </span>
        </div>
      )}

      {/* Last Updated */}
      {timeAgo && (
        <span className="text-xs text-gray-400">
          {timeAgo}
        </span>
      )}
    </div>
  );
};

export default LiveDataIndicator;
