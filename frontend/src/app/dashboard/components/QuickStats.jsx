'use client';

import { useIPOs } from '../../../lib/hooks';
import { formatCurrency } from '../../../utils/helpers';

export default function QuickStats() {
  const { data: ipoData, loading } = useIPOs({ limit: 100 });

  if (loading) {
    return (
      <div className="grid grid-cols-2 gap-3 sm:gap-4 lg:gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="bg-card overflow-hidden shadow-sm sm:shadow rounded-lg border border-border animate-pulse">
            <div className="p-3 sm:p-4 lg:p-5">
              <div className="h-4 bg-secondary rounded w-3/4 mb-2"></div>
              <div className="h-8 bg-secondary rounded w-1/2"></div>
            </div>
          </div>
        ))}
      </div>
    );
  }

  const ipos = ipoData?.data || [];
  const totalIPOs = ipos.length;
  const upcomingIPOs = ipos.filter(ipo => ipo.status === 'upcoming').length;
  const listedIPOs = ipos.filter(ipo => ipo.status === 'listed').length;
  const totalIssueSize = ipos.reduce((sum, ipo) => {
    const issueSize = parseFloat(ipo.issueSize?.replace(/[₹,]/g, '') || 0);
    return sum + issueSize;
  }, 0);

  const stats = [
    {
      name: 'Total IPOs',
      value: totalIPOs,
      change: '+12%',
      changeType: 'positive',
    },
    {
      name: 'Upcoming',
      value: upcomingIPOs,
      change: '+3',
      changeType: 'positive',
    },
    {
      name: 'Listed',
      value: listedIPOs,
      change: '+8',
      changeType: 'positive',
    },
    {
      name: 'Total Issue Size',
      value: formatCurrency(totalIssueSize),
      change: '+15%',
      changeType: 'positive',
    },
  ];

  return (
    <div className="grid grid-cols-2 gap-3 sm:gap-4 lg:gap-5 sm:grid-cols-2 lg:grid-cols-4">
      {stats.map((stat) => (
        <div key={stat.name} className="bg-card overflow-hidden shadow-sm sm:shadow rounded-lg border border-border">
          <div className="p-3 sm:p-4 lg:p-5">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <div className="w-6 h-6 sm:w-8 sm:h-8 bg-accent rounded-md flex items-center justify-center">
                  <span className="text-white text-xs sm:text-sm font-medium">
                    {stat.name.charAt(0)}
                  </span>
                </div>
              </div>
              <div className="ml-3 sm:ml-4 lg:ml-5 w-0 flex-1 min-w-0">
                <dl>
                  <dt className="text-xs sm:text-sm font-medium text-muted truncate">
                    {stat.name}
                  </dt>
                  <dd className="flex items-baseline flex-wrap">
                    <div className="text-lg sm:text-xl lg:text-2xl font-semibold text-text truncate">
                      {stat.value}
                    </div>
                    <div className={`ml-1 sm:ml-2 flex items-baseline text-xs sm:text-sm font-semibold ${
                      stat.changeType === 'positive' ? 'text-success' : 'text-danger'
                    }`}>
                      {stat.change}
                    </div>
                  </dd>
                </dl>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
