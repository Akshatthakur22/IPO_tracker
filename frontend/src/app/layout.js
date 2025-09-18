import { Inter } from 'next/font/google';
import './globals.css';
import { Providers } from './providers';

const inter = Inter({ subsets: ['latin'] });

export const metadata = {
  title: 'IPO Tracker - Live IPO Data & Analytics',
  description: 'Comprehensive IPO tracking platform with real-time data, analytics, and insights for investors.',
  keywords: 'IPO, Initial Public Offering, Stock Market, Investment, Analytics, Tracking',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <Providers>
          {children}
        </Providers>
      </body>
    </html>
  );
}
