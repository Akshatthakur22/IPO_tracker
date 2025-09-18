'use client';

import { useState, useEffect, useRef } from 'react';
import { Search, X, Clock, TrendingUp, History } from 'lucide-react';
import searchService from '../../lib/searchService';

export default function SmartSearch({ 
  value, 
  onChange, 
  onSearch, 
  placeholder = "Search IPOs by name, symbol, or sector...",
  className = ""
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [searchHistory, setSearchHistory] = useState([]);
  const [popularSearches, setPopularSearches] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(-1);
  
  const inputRef = useRef(null);
  const dropdownRef = useRef(null);

  useEffect(() => {
    setSearchHistory(searchService.getSearchHistory());
    setPopularSearches(searchService.getPopularSearches());
  }, []);

  useEffect(() => {
    if (value && value.length >= 2) {
      setIsLoading(true);
      const newSuggestions = searchService.getSuggestions(value, 8);
      setSuggestions(newSuggestions);
      setIsLoading(false);
    } else {
      setSuggestions([]);
    }
  }, [value]);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleInputChange = (e) => {
    const newValue = e.target.value;
    onChange(newValue);
    setIsOpen(true);
    setSelectedIndex(-1);
  };

  const handleKeyDown = (e) => {
    if (!isOpen) return;

    const totalItems = suggestions.length + searchHistory.length + popularSearches.length;
    
    switch (e.key) {
      case 'ArrowDown':
        e.preventDefault();
        setSelectedIndex(prev => 
          prev < totalItems - 1 ? prev + 1 : prev
        );
        break;
      case 'ArrowUp':
        e.preventDefault();
        setSelectedIndex(prev => prev > 0 ? prev - 1 : -1);
        break;
      case 'Enter':
        e.preventDefault();
        if (selectedIndex >= 0) {
          handleSuggestionClick(getSelectedItem());
        } else {
          handleSearch();
        }
        break;
      case 'Escape':
        setIsOpen(false);
        setSelectedIndex(-1);
        break;
    }
  };

  const getSelectedItem = () => {
    let index = selectedIndex;
    
    if (index < suggestions.length) {
      return { type: 'suggestion', value: suggestions[index] };
    }
    
    index -= suggestions.length;
    if (index < searchHistory.length) {
      return { type: 'history', value: searchHistory[index] };
    }
    
    index -= searchHistory.length;
    if (index < popularSearches.length) {
      return { type: 'popular', value: popularSearches[index] };
    }
    
    return null;
  };

  const handleSuggestionClick = (item) => {
    if (item) {
      onChange(item.value);
      onSearch(item.value);
      setIsOpen(false);
      setSelectedIndex(-1);
    }
  };

  const handleSearch = () => {
    onSearch(value);
    setIsOpen(false);
    setSelectedIndex(-1);
  };

  const handleClear = () => {
    onChange('');
    onSearch('');
    setIsOpen(false);
    setSelectedIndex(-1);
  };

  const handleClearHistory = () => {
    searchService.clearSearchHistory();
    setSearchHistory([]);
  };

  const renderSuggestionItem = (item, index, type) => {
    const isSelected = selectedIndex === index;
    const baseClasses = "px-4 py-2 cursor-pointer flex items-center space-x-3 hover:bg-gray-50";
    const selectedClasses = isSelected ? "bg-primary-50 text-primary-700" : "text-gray-700";

    return (
      <div
        key={`${type}-${index}`}
        className={`${baseClasses} ${selectedClasses}`}
        onClick={() => handleSuggestionClick({ type, value: item })}
      >
        {type === 'suggestion' && <Search className="h-4 w-4 text-gray-400" />}
        {type === 'history' && <Clock className="h-4 w-4 text-gray-400" />}
        {type === 'popular' && <TrendingUp className="h-4 w-4 text-gray-400" />}
        <span className="text-sm">{item}</span>
      </div>
    );
  };

  return (
    <div className={`relative ${className}`} ref={dropdownRef}>
      {/* Search Input */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
        <input
          ref={inputRef}
          type="text"
          value={value}
          onChange={handleInputChange}
          onKeyDown={handleKeyDown}
          onFocus={() => setIsOpen(true)}
          placeholder={placeholder}
          className="w-full pl-10 pr-10 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
        {value && (
          <button
            onClick={handleClear}
            className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
          >
            <X className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* Dropdown */}
      {isOpen && (
        <div className="absolute z-50 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-80 overflow-y-auto">
          {/* Suggestions */}
          {suggestions.length > 0 && (
            <div>
              <div className="px-4 py-2 text-xs font-medium text-gray-500 bg-gray-50 border-b">
                Suggestions
              </div>
              {suggestions.map((suggestion, index) => 
                renderSuggestionItem(suggestion, index, 'suggestion')
              )}
            </div>
          )}

          {/* Search History */}
          {searchHistory.length > 0 && (
            <div>
              <div className="px-4 py-2 text-xs font-medium text-gray-500 bg-gray-50 border-b flex items-center justify-between">
                <span>Recent Searches</span>
                <button
                  onClick={handleClearHistory}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <X className="h-3 w-3" />
                </button>
              </div>
              {searchHistory.map((item, index) => 
                renderSuggestionItem(item, index + suggestions.length, 'history')
              )}
            </div>
          )}

          {/* Popular Searches */}
          {suggestions.length === 0 && searchHistory.length === 0 && (
            <div>
              <div className="px-4 py-2 text-xs font-medium text-gray-500 bg-gray-50 border-b">
                Popular Searches
              </div>
              {popularSearches.map((item, index) => 
                renderSuggestionItem(item, index + suggestions.length + searchHistory.length, 'popular')
              )}
            </div>
          )}

          {/* No Results */}
          {suggestions.length === 0 && searchHistory.length === 0 && popularSearches.length === 0 && (
            <div className="px-4 py-8 text-center text-gray-500">
              <Search className="h-8 w-8 mx-auto mb-2 text-gray-300" />
              <p className="text-sm">No suggestions available</p>
            </div>
          )}

          {/* Loading State */}
          {isLoading && (
            <div className="px-4 py-4 text-center text-gray-500">
              <div className="animate-spin rounded-full h-4 w-4 border-2 border-primary-600 border-t-transparent mx-auto"></div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
