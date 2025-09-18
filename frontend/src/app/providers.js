'use client';

import { SessionProvider } from 'next-auth/react';
import { NotificationProvider } from './contexts/NotificationContext';
import { ThemeProvider } from './contexts/ThemeContext';
import ErrorBoundary from './components/ErrorBoundary';

export function Providers({ children }) {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <NotificationProvider>
          <SessionProvider>
            {children}
          </SessionProvider>
        </NotificationProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}
