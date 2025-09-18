'use client';

import { useState } from 'react';
import { Filter, X, ChevronDown } from 'lucide-react';

export default function SimpleFilters({ filters, onFiltersChange }) {
  const [isOpen, setIsOpen] = useState(false);

  const handleFilterChange = (key, value) => {
    onFiltersChange({ ...filters, [key]: value });
  };

  const clearFilters = () => {
    onFiltersChange({
      status: 'all',
      search: '',
      sortBy: 'openDate',
      sector: 'all',
      ipoType: 'all'
    });
  };

  const hasActiveFilters = () => {
    return filters.status !== 'all' ||
           filters.search !== '' ||
           filters.sector !== 'all' ||
           filters.ipoType !== 'all';
  };

  const statusOptions = [
    { value: 'all', label: 'All IPOs', count: null },
    { value: 'upcoming', label: 'Upcoming', count: null },
    { value: 'current', label: 'Current', count: null },
    { value: 'closed', label: 'Closed', count: null },
    { value: 'listed', label: 'Listed', count: null }
  ];

  const sectors = [
    'Technology', 'Healthcare', 'Finance', 'Manufacturing', 
    'Energy', 'Consumer Goods', 'Real Estate'
  ];

  const ipoTypes = [
    { value: 'all', label: 'All Types' },
    { value: 'Mainboard', label: 'Mainboard' },
    { value: 'SME', label: 'SME' }
  ];

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      {/* Filter Header */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Filter className="h-5 w-5 text-gray-600" />
            <h3 className="text-lg font-semibold text-gray-900">Quick Filters</h3>
            {hasActiveFilters() && (
              <span className="px-2 py-1 bg-primary-100 text-primary-800 text-xs rounded-full">
                {Object.values(filters).filter(v => v !== 'all' && v !== '').length} active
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
                <span>Clear</span>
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

      {/* Filter Options */}
      {isOpen && (
        <div className="p-4 space-y-6">
          {/* Status Filter - Horizontal Pills */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              IPO Status
            </label>
            <div className="flex flex-wrap gap-2">
              {statusOptions.map((option) => (
                <button
                  key={option.value}
                  onClick={() => handleFilterChange('status', option.value)}
                  className={`px-4 py-2 text-sm rounded-full border transition-colors ${
                    filters.status === option.value
                      ? 'bg-primary-100 border-primary-500 text-primary-700 font-medium'
                      : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  {option.label}
                  {option.count !== null && (
                    <span className="ml-2 text-xs opacity-75">({option.count})</span>
                  )}
                </button>
              ))}
            </div>
          </div>

          {/* Sector Filter - Dropdown */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Sector
            </label>
            <select
              value={filters.sector}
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

          {/* IPO Type Filter - Horizontal Pills */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-3">
              IPO Type
            </label>
            <div className="flex flex-wrap gap-2">
              {ipoTypes.map((type) => (
                <button
                  key={type.value}
                  onClick={() => handleFilterChange('ipoType', type.value)}
                  className={`px-4 py-2 text-sm rounded-full border transition-colors ${
                    filters.ipoType === type.value
                      ? 'bg-primary-100 border-primary-500 text-primary-700 font-medium'
                      : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'
                  }`}
                >
                  {type.label}
                </button>
              ))}
            </div>
          </div>

          {/* Sort Options */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Sort By
            </label>
            <select
              value={filters.sortBy}
              onChange={(e) => handleFilterChange('sortBy', e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="openDate">Open Date (Newest First)</option>
              <option value="closeDate">Close Date (Newest First)</option>
              <option value="name">Company Name (A-Z)</option>
              <option value="issueSize">Issue Size (Largest First)</option>
            </select>
          </div>
        </div>
      )}
    </div>
  );
}
