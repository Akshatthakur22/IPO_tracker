'use client';

import { useState } from 'react';
import { 
  Filter, 
  X, 
  Calendar, 
  DollarSign, 
  Building, 
  Search,
  ChevronDown
} from 'lucide-react';

export default function AdvancedFilters({ filters, onFiltersChange, onSearch }) {
  const [isOpen, setIsOpen] = useState(false);
  const [localFilters, setLocalFilters] = useState(filters);

  const handleFilterChange = (key, value) => {
    const newFilters = { ...localFilters, [key]: value };
    setLocalFilters(newFilters);
    onFiltersChange(newFilters);
  };

  const handleSearchChange = (value) => {
    const newFilters = { ...localFilters, search: value };
    setLocalFilters(newFilters);
    onSearch(value);
  };

  const clearFilters = () => {
    const clearedFilters = {
      status: 'all',
      search: '',
      sortBy: 'openDate',
      sector: 'all',
      ipoType: 'all',
      priceRange: { min: '', max: '' },
      dateRange: { start: '', end: '' }
    };
    setLocalFilters(clearedFilters);
    onFiltersChange(clearedFilters);
  };

  const hasActiveFilters = () => {
    return localFilters.status !== 'all' ||
           localFilters.search !== '' ||
           localFilters.sector !== 'all' ||
           localFilters.ipoType !== 'all' ||
           localFilters.priceRange.min !== '' ||
           localFilters.priceRange.max !== '' ||
           localFilters.dateRange.start !== '' ||
           localFilters.dateRange.end !== '';
  };

  const sectors = [
    'Technology', 'Healthcare', 'Finance', 'Manufacturing', 
    'Energy', 'Consumer Goods', 'Real Estate', 'Telecommunications'
  ];

  const ipoTypes = ['Mainboard', 'SME', 'SME IPO'];

  const statusOptions = [
    { value: 'all', label: 'All IPOs' },
    { value: 'upcoming', label: 'Upcoming' },
    { value: 'current', label: 'Current' },
    { value: 'closed', label: 'Closed' },
    { value: 'listed', label: 'Listed' }
  ];

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      {/* Filter Header */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Filter className="h-5 w-5 text-gray-600" />
            <h3 className="text-lg font-semibold text-gray-900">Filters & Search</h3>
            {hasActiveFilters() && (
              <span className="px-2 py-1 bg-primary-100 text-primary-800 text-xs rounded-full">
                Active
              </span>
            )}
          </div>
          <div className="flex items-center space-x-2">
            {hasActiveFilters() && (
              <button
                onClick={clearFilters}
                className="text-sm text-gray-600 hover:text-gray-900 flex items-center space-x-1"
              >
                <X className="h-4 w-4" />
                <span>Clear All</span>
              </button>
            )}
            <button
              onClick={() => setIsOpen(!isOpen)}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ChevronDown className={`h-4 w-4 text-gray-600 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
            </button>
          </div>
        </div>
      </div>

      {/* Search Bar */}
      <div className="p-4 border-b border-gray-200">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search IPOs by name or symbol..."
            value={localFilters.search}
            onChange={(e) => handleSearchChange(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
          />
        </div>
      </div>

      {/* Filter Options */}
      {isOpen && (
        <div className="p-4 space-y-6">
          {/* Status Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              IPO Status
            </label>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-2">
              {statusOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => handleFilterChange('status', option.value)}
                  className={`px-3 py-2 text-sm rounded-lg border transition-colors ${
                    localFilters.status === option.value
                      ? 'bg-primary-100 border-primary-500 text-primary-700'
                      : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>

          {/* Sector Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Sector
            </label>
            <select
              value={localFilters.sector}
              onChange={(e) => handleFilterChange('sector', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="all">All Sectors</option>
              {sectors.map((sector) => (
                <option key={sector} value={sector}>
                  {sector}
                </option>
              ))}
            </select>
          </div>

          {/* IPO Type Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              IPO Type
            </label>
            <div className="grid grid-cols-3 gap-2">
              {ipoTypes.map((type) => (
                <button
                  key={type}
                  onClick={() => handleFilterChange('ipoType', type)}
                  className={`px-3 py-2 text-sm rounded-lg border transition-colors ${
                    localFilters.ipoType === type
                      ? 'bg-primary-100 border-primary-500 text-primary-700'
                      : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  {type}
                </button>
              ))}
            </div>
          </div>

          {/* Price Range Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Price Range (₹)
            </label>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <input
                  type="number"
                  placeholder="Min Price"
                  value={localFilters.priceRange.min}
                  onChange={(e) => handleFilterChange('priceRange', { 
                    ...localFilters.priceRange, 
                    min: e.target.value 
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div>
                <input
                  type="number"
                  placeholder="Max Price"
                  value={localFilters.priceRange.max}
                  onChange={(e) => handleFilterChange('priceRange', { 
                    ...localFilters.priceRange, 
                    max: e.target.value 
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
            </div>
          </div>

          {/* Date Range Filter */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Date Range
            </label>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <input
                  type="date"
                  value={localFilters.dateRange.start}
                  onChange={(e) => handleFilterChange('dateRange', { 
                    ...localFilters.dateRange, 
                    start: e.target.value 
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
              <div>
                <input
                  type="date"
                  value={localFilters.dateRange.end}
                  onChange={(e) => handleFilterChange('dateRange', { 
                    ...localFilters.dateRange, 
                    end: e.target.value 
                  })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
            </div>
          </div>

          {/* Sort Options */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Sort By
            </label>
            <select
              value={localFilters.sortBy}
              onChange={(e) => handleFilterChange('sortBy', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="openDate">Open Date</option>
              <option value="closeDate">Close Date</option>
              <option value="name">Company Name</option>
              <option value="issueSize">Issue Size</option>
              <option value="priceBand">Price Band</option>
            </select>
          </div>
        </div>
      )}
    </div>
  );
}
