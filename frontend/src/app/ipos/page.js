'use client';

import { useState, useEffect, useCallback, useMemo, useRef } from 'react';
import { useSession } from 'next-auth/react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft, Search, Filter, TrendingUp, Calendar, Building2, Activity, RefreshCw } from 'lucide-react';
import EnhancedSearch from '../components/EnhancedSearch';
import IPOGrid from '../components/IPOGrid';
import Pagination from '../components/Pagination';
import SimpleFilters from '../components/SimpleFilters';
import AdvancedFilters from '../components/AdvancedFilters';
import StatsOverview from '../components/StatsOverview';
import AuthButton from '../components/AuthButton';
import ThemeToggle from '../components/ThemeToggle';

export default function IPOsPage() {
  const { data: session, status } = useSession();
  const router = useRouter();
  const [ipos, setIpos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [itemsPerPage] = useState(6);
  const [searchQuery, setSearchQuery] = useState('');
  const [filters, setFilters] = useState({
    status: 'all',
    sector: 'all',
    sortBy: 'date',
    sortOrder: 'desc'
  });
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);
  const [stats, setStats] = useState({
    total: 0,
    active: 0,
    upcoming: 0,
    closed: 0
  });

  // Refs to prevent excessive updates
  const fetchingRef = useRef(false);
  const lastFetchRef = useRef(0);

  // Simple debounce for search only
  const [debouncedSearchQuery, setDebouncedSearchQuery] = useState(searchQuery);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearchQuery(searchQuery);
    }, 300);

    return () => clearTimeout(timer);
  }, [searchQuery]);

  // Fetch IPOs data
  useEffect(() => {
    const fetchIPOs = async () => {
      // Prevent multiple simultaneous requests
      if (fetchingRef.current) return;
      
      // Throttle requests - only allow one every 2 seconds
      const now = Date.now();
      if (now - lastFetchRef.current < 2000) return;
      
      try {
        fetchingRef.current = true;
        lastFetchRef.current = now;
        setLoading(true);
        
        const response = await fetch('/api/ipos');
        if (!response.ok) {
          throw new Error('Failed to fetch IPOs');
        }
        const result = await response.json();
        const data = result.success ? result.data : [];
        setIpos(data);
        
        // Calculate stats
        const stats = {
          total: data.length,
          active: data.filter(ipo => ipo.status === 'current').length,
          upcoming: data.filter(ipo => ipo.status === 'upcoming').length,
          closed: data.filter(ipo => ipo.status === 'closed').length
        };
        setStats(stats);
      } catch (err) {
        console.error('Error fetching IPOs:', err);
        setError(err.message);
        // Fallback to sample data
        const sampleData = [
          {
            id: '1',
            symbol: 'RELIANCE',
            name: 'Reliance Industries Limited',
            issuePrice: 1000,
            gmp: 125,
            gmpPercentage: 12.5,
            subscription: 2.3,
            status: 'active',
            issueSize: '₹10,000 Cr',
            issueDate: '2024-01-15',
            listingDate: '2024-01-25',
            sector: 'Oil & Gas',
            leadManager: 'SBI Capital Markets'
          },
          {
            id: '2',
            symbol: 'TCS',
            name: 'Tata Consultancy Services',
            issuePrice: 800,
            gmp: 73.6,
            gmpPercentage: 9.2,
            subscription: 1.8,
            status: 'active',
            issueSize: '₹8,000 Cr',
            issueDate: '2024-01-20',
            listingDate: '2024-01-30',
            sector: 'IT Services',
            leadManager: 'ICICI Securities'
          },
          {
            id: '3',
            symbol: 'HDFC',
            name: 'HDFC Bank Limited',
            issuePrice: 1200,
            gmp: 93.6,
            gmpPercentage: 7.8,
            subscription: 3.1,
            status: 'upcoming',
            issueSize: '₹12,000 Cr',
            issueDate: '2024-02-01',
            listingDate: '2024-02-11',
            sector: 'Banking',
            leadManager: 'Kotak Mahindra Capital'
          },
          {
            id: '4',
            symbol: 'INFY',
            name: 'Infosys Limited',
            issuePrice: 900,
            gmp: 48.6,
            gmpPercentage: 5.4,
            subscription: 2.7,
            status: 'active',
            issueSize: '₹9,000 Cr',
            issueDate: '2024-01-25',
            listingDate: '2024-02-04',
            sector: 'IT Services',
            leadManager: 'HDFC Bank'
          }
        ];
        setIpos(sampleData);
        setStats({
          total: sampleData.length,
          active: sampleData.filter(ipo => ipo.status === 'active').length,
          upcoming: sampleData.filter(ipo => ipo.status === 'upcoming').length,
          closed: sampleData.filter(ipo => ipo.status === 'closed').length
        });
      } finally {
        setLoading(false);
        fetchingRef.current = false;
      }
    };

    fetchIPOs();
  }, []);

  // Simple filtered IPOs without complex memoization
  const filteredIPOs = useMemo(() => {
    let filtered = [...ipos];

    // Apply search filter
    if (debouncedSearchQuery) {
      const searchLower = debouncedSearchQuery.toLowerCase();
      filtered = filtered.filter(ipo =>
        ipo.name.toLowerCase().includes(searchLower) ||
        ipo.symbol.toLowerCase().includes(searchLower) ||
        (ipo.sector && ipo.sector.toLowerCase().includes(searchLower))
      );
    }

    // Apply status filter
    if (filters.status !== 'all') {
      filtered = filtered.filter(ipo => {
        if (filters.status === 'active') {
          return ipo.status === 'current';
        }
        return ipo.status === filters.status;
      });
    }

    // Apply sector filter
    if (filters.sector !== 'all') {
      filtered = filtered.filter(ipo => ipo.sector === filters.sector);
    }

    // Apply sorting
    filtered.sort((a, b) => {
      let aValue, bValue;
      
      switch (filters.sortBy) {
        case 'date':
          aValue = new Date(a.openDate || a.issueDate || '');
          bValue = new Date(b.openDate || b.issueDate || '');
          break;
        case 'gmp':
          aValue = a.gmpPercentage || 0;
          bValue = b.gmpPercentage || 0;
          break;
        case 'subscription':
          aValue = a.subscription || 0;
          bValue = b.subscription || 0;
          break;
        case 'name':
          aValue = a.name.toLowerCase();
          bValue = b.name.toLowerCase();
          break;
        default:
          aValue = a.openDate || a.issueDate || '';
          bValue = b.openDate || b.issueDate || '';
      }

      if (filters.sortOrder === 'asc') {
        return aValue > bValue ? 1 : -1;
      } else {
        return aValue < bValue ? 1 : -1;
      }
    });

    return filtered;
  }, [ipos, debouncedSearchQuery, filters]);

  // Pagination
  const totalPages = Math.ceil(filteredIPOs.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const endIndex = startIndex + itemsPerPage;
  const currentIPOs = filteredIPOs.slice(startIndex, endIndex);

  // Debug logging
  console.log('Pagination Debug:', {
    totalIPOs: ipos.length,
    filteredIPOs: filteredIPOs.length,
    itemsPerPage,
    totalPages,
    currentPage,
    startIndex,
    endIndex,
    currentIPOs: currentIPOs.length
  });

  const handlePageChange = useCallback((page) => {
    setCurrentPage(page);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  const handleSearch = useCallback((query) => {
    setSearchQuery(query);
  }, []);

  const handleFilterChange = useCallback((newFilters) => {
    setFilters(prev => ({ ...prev, ...newFilters }));
  }, []);

  const handleRefresh = useCallback(() => {
    window.location.reload();
  }, []);

  if (status === 'loading') {
    return (
      <div className="min-h-screen flex items-center justify-center bg-bg">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-2 border-accent border-t-transparent mx-auto mb-4"></div>
          <p className="text-muted">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-bg">
      {/* Navigation */}
      <nav className="bg-card border-b border-border sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <Link
                href="/"
                className="flex items-center text-muted hover:text-accent transition-colors mr-4"
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Home
              </Link>
              <div className="flex-shrink-0">
                <h1 className="text-2xl font-bold text-accent">All IPOs</h1>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              <ThemeToggle />
              <AuthButton />
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Overview */}
        <StatsOverview stats={stats} />

        {/* Search and Filters */}
        <div className="bg-card border border-border rounded-xl p-6 mb-8">
          <div className="flex flex-col lg:flex-row gap-4 mb-6">
            <div className="flex-1">
              <EnhancedSearch
                placeholder="Search IPOs by name, symbol, or sector..."
                onSearch={handleSearch}
                className="w-full"
                size="large"
              />
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
                className="flex items-center px-4 py-2 border border-border rounded-lg text-muted hover:text-accent hover:border-accent transition-colors"
              >
                <Filter className="w-4 h-4 mr-2" />
                Advanced Filters
              </button>
              <button
                onClick={handleRefresh}
                className="flex items-center px-4 py-2 border border-border rounded-lg text-muted hover:text-accent hover:border-accent transition-colors"
              >
                <RefreshCw className="w-4 h-4 mr-2" />
                Refresh
              </button>
            </div>
          </div>

          {/* Simple Filters */}
          <SimpleFilters
            filters={filters}
            onFilterChange={handleFilterChange}
            ipos={ipos}
          />

          {/* Advanced Filters */}
          {showAdvancedFilters && (
            <div className="mt-4 pt-4 border-t border-border">
              <AdvancedFilters
                filters={filters}
                onFilterChange={handleFilterChange}
                ipos={ipos}
              />
            </div>
          )}
        </div>

        {/* Results Header */}
        <div className="flex justify-between items-center mb-6">
          <div>
            <h2 className="text-xl font-semibold text-text">
              {loading ? 'Loading IPOs...' : `${filteredIPOs.length} IPOs found`}
            </h2>
            {searchQuery && (
              <p className="text-sm text-muted mt-1">
                Results for "{searchQuery}"
              </p>
            )}
          </div>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-2 border-accent border-t-transparent mx-auto mb-4"></div>
              <p className="text-muted">Loading IPOs...</p>
            </div>
          </div>
        )}


        {/* Error State */}
        {error && (
          <div className="bg-danger/10 border border-danger/20 rounded-lg p-6 mb-8">
            <div className="flex items-center">
              <div className="text-danger mr-3">
                <Activity className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-danger font-medium">Error loading IPOs</h3>
                <p className="text-danger/80 text-sm mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* IPOs Grid */}
        {!loading && !error && (
          <>
            <IPOGrid ipos={currentIPOs} loading={loading} error={error} />
            
            {/* Pagination */}
            <div className="mt-8">
              <div className="flex items-center justify-between mb-4">
                <div className="text-sm text-muted">
                  Showing {startIndex + 1} to {Math.min(endIndex, filteredIPOs.length)} of {filteredIPOs.length} results
                </div>
                <div className="text-sm text-muted">
                  Page {currentPage} of {totalPages}
                </div>
              </div>
              {totalPages > 1 && (
                <Pagination
                  currentPage={currentPage}
                  totalPages={totalPages}
                  onPageChange={handlePageChange}
                />
              )}
            </div>
          </>
        )}

        {/* Empty State */}
        {!loading && !error && filteredIPOs.length === 0 && (
          <div className="text-center py-12">
            <div className="w-16 h-16 bg-secondary rounded-full flex items-center justify-center mx-auto mb-4">
              <Search className="w-8 h-8 text-muted" />
            </div>
            <h3 className="text-lg font-medium text-text mb-2">No IPOs found</h3>
            <p className="text-muted mb-4">
              {searchQuery 
                ? `No IPOs match your search for "${searchQuery}"`
                : 'No IPOs match your current filters'
              }
            </p>
            <button
              onClick={() => {
                setSearchQuery('');
                setFilters({
                  status: 'all',
                  sector: 'all',
                  sortBy: 'date',
                  sortOrder: 'desc'
                });
              }}
              className="text-accent hover:text-accent-hover font-medium transition-colors"
            >
              Clear filters
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
