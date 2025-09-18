'use client';

import { useSession } from 'next-auth/react';
import DashboardLayout from './components/DashboardLayout';
import QuickStats from './components/QuickStats';
import WatchlistWidget from './components/WatchlistWidget';
import LiveGMPWidget from './components/LiveGMPWidget';
import RecentIPOs from './components/RecentIPOs';

export default function DashboardPage() {
  const { data: session, status } = useSession();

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
          <h1 className="text-2xl font-bold text-text mb-4">Please sign in to access the dashboard</h1>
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

  return (
    <DashboardLayout>
      {/* Header Section - Responsive */}
      <div className="mb-6 sm:mb-8">
        <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-text leading-tight">
          Welcome back, {session?.user?.name || 'User'}!
        </h1>
        <p className="mt-2 text-sm sm:text-base text-muted max-w-2xl">
          Here's your personalized IPO dashboard with all the insights you need.
        </p>
      </div>

      {/* Quick Stats - Responsive Grid */}
      <div className="mb-6 sm:mb-8">
        <QuickStats />
      </div>

      {/* Main Content Grid - Responsive */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4 sm:gap-6 lg:gap-8">
        {/* Watchlist Widget */}
        <div className="xl:col-span-1">
          <WatchlistWidget />
        </div>

        {/* Live GMP Widget */}
        <div className="xl:col-span-1">
          <LiveGMPWidget />
        </div>
      </div>

      {/* Recent IPOs - Full Width */}
      <div className="mt-6 sm:mt-8">
        <RecentIPOs />
      </div>
    </DashboardLayout>
  );
}
