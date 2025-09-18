'use client';

import { useState } from 'react';
import { useSession, signOut } from 'next-auth/react';
import Link from 'next/link';
import { 
  Home, 
  BarChart3, 
  Bell, 
  Settings,
  Menu,
  X,
  User
} from 'lucide-react';
import ThemeToggle from '../../components/ThemeToggle';

const navigation = [
  { name: 'Overview', href: '/dashboard', icon: Home, current: true },
  { name: 'Watchlist', href: '/dashboard/watchlist', icon: BarChart3, current: false },
  { name: 'Portfolio', href: '/dashboard/portfolio', icon: BarChart3, current: false },
  { name: 'Live GMP', href: '/dashboard/live', icon: BarChart3, current: false },
  { name: 'Analytics', href: '/dashboard/analytics', icon: BarChart3, current: false },
  { name: 'Alerts', href: '/dashboard/alerts', icon: Bell, current: false },
  { name: 'Settings', href: '/dashboard/settings', icon: Settings, current: false },
];

export default function DashboardLayout({ children }) {
  const { data: session } = useSession();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-bg">
      {/* Mobile sidebar */}
      <div className={`fixed inset-0 z-50 lg:hidden ${sidebarOpen ? 'block' : 'hidden'}`}>
        <div className="fixed inset-0 bg-black bg-opacity-50" onClick={() => setSidebarOpen(false)} />
        <div className="fixed inset-y-0 left-0 flex w-64 flex-col bg-card border-r border-border">
          <div className="flex h-16 items-center justify-between px-4">
            <h1 className="text-xl font-bold text-text">IPO Dashboard</h1>
            <button
              onClick={() => setSidebarOpen(false)}
              className="text-muted hover:text-text"
            >
              <X className="h-6 w-6" />
            </button>
          </div>
          <nav className="flex-1 space-y-1 px-2 py-4">
            {navigation.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className={`group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors ${
                  item.current
                    ? 'bg-accent text-white'
                    : 'text-muted hover:bg-secondary hover:text-text'
                }`}
              >
                <item.icon className="mr-3 h-5 w-5 flex-shrink-0" />
                {item.name}
              </Link>
            ))}
          </nav>
        </div>
      </div>

      {/* Desktop sidebar */}
      <div className="hidden lg:fixed lg:inset-y-0 lg:flex lg:w-64 lg:flex-col">
        <div className="flex flex-col flex-grow bg-card border-r border-border">
          <div className="flex h-16 items-center px-4">
            <h1 className="text-xl font-bold text-text">IPO Dashboard</h1>
          </div>
          <nav className="flex-1 space-y-1 px-2 py-4">
            {navigation.map((item) => (
              <Link
                key={item.name}
                href={item.href}
                className={`group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors ${
                  item.current
                    ? 'bg-accent text-white'
                    : 'text-muted hover:bg-secondary hover:text-text'
                }`}
              >
                <item.icon className="mr-3 h-5 w-5 flex-shrink-0" />
                {item.name}
              </Link>
            ))}
          </nav>
        </div>
      </div>

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top bar */}
        <div className="sticky top-0 z-40 flex h-16 shrink-0 items-center gap-x-4 border-b border-border bg-card px-4 shadow-sm sm:gap-x-6 sm:px-6 lg:px-8">
          <button
            type="button"
            className="-m-2.5 p-2.5 text-text lg:hidden"
            onClick={() => setSidebarOpen(true)}
          >
            <Menu className="h-6 w-6" />
          </button>

          <div className="flex flex-1 gap-x-4 self-stretch lg:gap-x-6">
            <div className="flex flex-1"></div>
            <div className="flex items-center gap-x-4 lg:gap-x-6">
              {/* Theme Toggle */}
              <ThemeToggle />

              {/* Notifications */}
              <button
                type="button"
                className="-m-2.5 p-2.5 text-muted hover:text-text"
              >
                <Bell className="h-6 w-6" />
              </button>

              {/* Profile dropdown */}
              <div className="relative">
                <div className="flex items-center gap-x-2">
                  <User className="h-8 w-8 text-muted" />
                  <div className="hidden lg:block">
                    <p className="text-sm font-medium text-text">
                      {session?.user?.name || 'User'}
                    </p>
                    <p className="text-xs text-muted">
                      {session?.user?.email}
                    </p>
                  </div>
                </div>
              </div>

              {/* Sign out */}
              <button
                onClick={() => signOut()}
                className="text-sm text-muted hover:text-text"
              >
                Sign out
              </button>
            </div>
          </div>
        </div>

        {/* Page content */}
        <main className="py-6">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
}
