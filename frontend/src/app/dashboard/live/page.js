'use client';

import { useSession } from 'next-auth/react';
import DashboardLayout from '../components/DashboardLayout';
import LiveGMPWidget from '../components/LiveGMPWidget';

export default function LivePage() {
  const { data: session, status } = useSession();

  if (status === 'loading') {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (status === 'unauthenticated') {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Please sign in to access live data</h1>
          <a
            href="/api/auth/signin"
            className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700"
          >
            Sign In
          </a>
        </div>
      </div>
    );
  }

  return (
    <DashboardLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Live GMP Tracker</h1>
        <p className="mt-2 text-gray-600">
          Real-time grey market premium data for all active IPOs.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
        <div className="lg:col-span-2">
          <LiveGMPWidget />
        </div>
      </div>

      {/* Additional Live Data Sections */}
      <div className="mt-8 grid grid-cols-1 gap-8 lg:grid-cols-2">
        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Market Overview</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Total Active IPOs</span>
              <span className="text-sm font-medium text-gray-900">12</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Average GMP</span>
              <span className="text-sm font-medium text-green-600">+8.5%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Market Sentiment</span>
              <span className="text-sm font-medium text-green-600">Bullish</span>
            </div>
          </div>
        </div>

        <div className="bg-white shadow rounded-lg p-6">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Top Performers</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">RELIANCE</span>
              <span className="text-sm font-medium text-green-600">+12.5%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">TCS</span>
              <span className="text-sm font-medium text-green-600">+9.2%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">HDFC</span>
              <span className="text-sm font-medium text-green-600">+7.8%</span>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
