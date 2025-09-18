'use client';

import { useSearchParams } from 'next/navigation';
import { useState, useEffect } from 'react';
import { useSession } from 'next-auth/react';
import { useRouter } from 'next/navigation';
import { TrendingUp, ArrowLeft, Search as SearchIcon } from 'lucide-react';
import IPOGrid from '../components/IPOGrid';
import StatsOverview from '../components/StatsOverview';
import EnhancedSearch from '../components/EnhancedSearch';
import AuthButton from '../components/AuthButton';

export default function SearchPage() {
  const searchParams = useSearchParams();
  const { data: session, status } = useSession();
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    const query = searchParams.get('q') || '';
    setSearchQuery(query);
  }, [searchParams]);

  useEffect(() => {
    if (status === 'unauthenticated') {
      router.push('/');
    }
  }, [status, router]);

  if (status === 'loading') {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-2 border-primary-600 border-t-transparent"></div>
      </div>
    );
  }

  if (status === 'unauthenticated') {
    return null;
  }

  const handleSearch = (searchData) => {
    const query = searchData.query || '';
    setSearchQuery(query);
    // Update URL without page reload
    const newUrl = query ? `/search?q=${encodeURIComponent(query)}` : '/search';
    window.history.pushState({}, '', newUrl);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => router.push('/app')}
                className="flex items-center space-x-2 text-gray-600 hover:text-gray-900 transition-colors"
              >
                <ArrowLeft className="h-5 w-5" />
                <span>Back to Dashboard</span>
              </button>
              <div className="h-6 w-px bg-gray-300"></div>
              <div className="flex items-center space-x-2">
                <TrendingUp className="h-8 w-8 text-primary-600" />
                <h1 className="text-2xl font-bold text-gradient">IPO Tracker</h1>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">
                Welcome, {session?.user?.name}
              </span>
              <AuthButton />
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Search Section */}
        <div className="mb-8">
          <div className="bg-white rounded-xl shadow-lg border border-gray-100 p-6">
            <div className="text-center mb-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Search Results</h2>
              <p className="text-gray-600">
                {searchQuery ? `Results for "${searchQuery}"` : 'Search for IPOs by name, symbol, sector, or any keyword'}
              </p>
            </div>
            <EnhancedSearch
              value={searchQuery}
              onChange={(query) => setSearchQuery(query)}
              onSearch={handleSearch}
              placeholder="Search IPOs by name, symbol, sector, or any keyword..."
              className="w-full"
              size="large"
              showAnalytics={true}
            />
          </div>
        </div>

        {/* Results Section */}
        {searchQuery && (
          <div className="mb-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">
                Search Results
              </h2>
              <div className="flex items-center space-x-2 text-sm text-gray-600">
                <SearchIcon className="h-4 w-4" />
                <span>Searching for "{searchQuery}"</span>
              </div>
            </div>
            <IPOGrid filters={{ search: searchQuery, sortBy: 'openDate' }} />
          </div>
        )}

        {/* Show stats and recent IPOs when no search query */}
        {!searchQuery && (
          <>
            <div className="mb-8">
              <StatsOverview />
            </div>
            <div className="mb-8">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-2xl font-bold text-gray-900">Recent IPOs</h2>
                <div className="flex items-center space-x-2 text-sm text-gray-600">
                  <span>Showing latest IPOs</span>
                </div>
              </div>
              <IPOGrid filters={{ search: '', sortBy: 'openDate' }} />
            </div>
          </>
        )}
      </main>
    </div>
  );
}
