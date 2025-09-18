'use client';

import { useSession, signIn, signOut } from 'next-auth/react';
import { LogIn, LogOut, User, ChevronDown } from 'lucide-react';
import { useState } from 'react';

export default function AuthButton() {
  const { data: session, status } = useSession();
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);

  if (status === 'loading') {
    return (
      <div className="animate-pulse bg-secondary h-10 w-24 rounded-lg"></div>
    );
  }

  if (session) {
    return (
      <div className="relative">
        <button
          onClick={() => setIsDropdownOpen(!isDropdownOpen)}
          className="flex items-center space-x-2 bg-card border border-border rounded-lg px-3 py-2 hover:bg-secondary transition-colors"
        >
          {session.user?.image ? (
            <img
              src={session.user.image}
              alt={session.user.name}
              className="h-6 w-6 rounded-full"
            />
          ) : (
            <div className="h-6 w-6 rounded-full bg-accent/10 flex items-center justify-center">
              <User className="h-3 w-3 text-accent" />
            </div>
          )}
          <span className="text-sm font-medium text-text hidden sm:block">
            {session.user?.name?.split(' ')[0] || 'User'}
          </span>
          <ChevronDown className="h-4 w-4 text-muted" />
        </button>

        {/* Dropdown Menu */}
        {isDropdownOpen && (
          <div className="absolute right-0 mt-2 w-48 bg-card border border-border rounded-lg shadow-lg z-50">
            <div className="p-3 border-b border-border">
              <p className="text-sm font-medium text-text">{session.user?.name}</p>
              <p className="text-xs text-muted">{session.user?.email}</p>
            </div>
            <div className="p-1">
              <button
                onClick={() => {
                  signOut({ callbackUrl: '/' });
                  setIsDropdownOpen(false);
                }}
                className="w-full text-left px-3 py-2 text-sm text-text hover:bg-secondary rounded-md flex items-center space-x-2"
              >
                <LogOut className="h-4 w-4" />
                <span>Sign Out</span>
              </button>
            </div>
          </div>
        )}

        {/* Overlay to close dropdown */}
        {isDropdownOpen && (
          <div
            className="fixed inset-0 z-40"
            onClick={() => setIsDropdownOpen(false)}
          />
        )}
      </div>
    );
  }

  return (
    <button
      onClick={() => signIn('google')}
      className="bg-card border border-border rounded-lg px-4 py-2 hover:bg-secondary transition-all duration-200 shadow-sm hover:shadow-md flex items-center space-x-3"
    >
      <div className="h-5 w-5 bg-accent rounded text-white flex items-center justify-center text-xs font-bold">G</div>
      <span className="font-medium text-text">Continue with Google</span>
    </button>
  );
}
