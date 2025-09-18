'use client';

import { useState, useEffect } from 'react';
import { TrendingUp, Clock, CheckCircle, AlertCircle } from 'lucide-react';

export default function StatsOverview() {
  const [stats, setStats] = useState({
    totalIPOs: 0,
    upcoming: 0,
    current: 0,
    closed: 0,
    listed: 0,
    loading: true
  });

  useEffect(() => {
    fetchStats();
  }, []); // Only run once on mount

  const fetchStats = async () => {
    try {
      const response = await fetch('/api/stats');
      if (response.ok) {
        const data = await response.json();
        setStats({
          totalIPOs: data.totalIPOs || 0,
          upcoming: data.upcoming || 0,
          current: data.current || 0,
          closed: data.closed || 0,
          listed: data.listed || 0,
          loading: false
        });
      }
    } catch (error) {
      console.error('Error fetching stats:', error);
      setStats(prev => ({ ...prev, loading: false }));
    }
  };

  if (stats.loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="card animate-pulse">
            <div className="h-4 bg-secondary rounded w-3/4 mb-2"></div>
            <div className="h-8 bg-secondary rounded w-1/2"></div>
          </div>
        ))}
      </div>
    );
  }

  const statCards = [
    {
      title: 'Total IPOs',
      value: stats.totalIPOs,
      icon: TrendingUp,
      color: 'text-accent',
      bgColor: 'bg-accent/10'
    },
    {
      title: 'Upcoming',
      value: stats.upcoming,
      icon: Clock,
      color: 'text-accent',
      bgColor: 'bg-accent/10'
    },
    {
      title: 'Current',
      value: stats.current,
      icon: AlertCircle,
      color: 'text-success',
      bgColor: 'bg-success/10'
    },
    {
      title: 'Closed',
      value: stats.closed,
      icon: Clock,
      color: 'text-orange-600',
      bgColor: 'bg-orange-100'
    },
    {
      title: 'Listed',
      value: stats.listed,
      icon: CheckCircle,
      color: 'text-purple-600',
      bgColor: 'bg-purple-100'
    }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-6">
      {statCards.map((stat, index) => (
        <div key={index} className="card card-hover">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600 mb-1">
                {stat.title}
              </p>
              <p className="text-3xl font-bold text-gray-900">
                {stat.value}
              </p>
            </div>
            <div className={`p-3 rounded-full ${stat.bgColor}`}>
              <stat.icon className={`h-6 w-6 ${stat.color}`} />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
