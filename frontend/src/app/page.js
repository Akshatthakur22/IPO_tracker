'use client';

import { useSession } from "next-auth/react";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, TrendingUp, BarChart3, CheckCircle, Activity, Building2, Shield, Zap, Globe, Twitter, Linkedin, Menu, X, Bell, Mail } from "lucide-react";
import EnhancedSearch from "./components/EnhancedSearch";
import AuthButton from "./components/AuthButton";
import ThemeToggle from "./components/ThemeToggle";

// Count-up animation component
function CountUp({ end, duration = 2000, className = "" }) {
  const [count, setCount] = useState(0);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
        }
      },
      { threshold: 0.1 }
    );

    const element = document.getElementById(`countup-${end}`);
    if (element) {
      observer.observe(element);
    }

    return () => observer.disconnect();
  }, [end]);

  useEffect(() => {
    if (!isVisible) return;

    let startTime;
    const startValue = 0;
    const endValue = end;

    const animate = (currentTime) => {
      if (!startTime) startTime = currentTime;
      const progress = Math.min((currentTime - startTime) / duration, 1);
      
      const easeOutQuart = 1 - Math.pow(1 - progress, 4);
      const currentCount = Math.floor(startValue + (endValue - startValue) * easeOutQuart);
      
      setCount(currentCount);

      if (progress < 1) {
        requestAnimationFrame(animate);
      }
    };

    requestAnimationFrame(animate);
  }, [isVisible, end, duration]);

  return (
    <span id={`countup-${end}`} className={className}>
      {count}
    </span>
  );
}

export default function HomePage() {
  const { data: session, status } = useSession();
  const router = useRouter();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [liveStats, setLiveStats] = useState({
    active: 3,
    upcoming: 12,
    closed: 9
  });
  const [email, setEmail] = useState('');

  // Sample IPO data for mini dashboard
  const sampleIPOs = [
    { symbol: 'RELIANCE', name: 'Reliance Industries', gmp: '+12.5%', subscription: '2.3x', status: 'Active' },
    { symbol: 'TCS', name: 'Tata Consultancy', gmp: '+9.2%', subscription: '1.8x', status: 'Active' },
    { symbol: 'HDFC', name: 'HDFC Bank', gmp: '+7.8%', subscription: '3.1x', status: 'Upcoming' },
    { symbol: 'INFY', name: 'Infosys', gmp: '+5.4%', subscription: '2.7x', status: 'Active' }
  ];

  useEffect(() => {
    if (session && status === 'authenticated') {
      router.push('/app');
    }
  }, [session, status, router]);

  const handleEmailSubmit = (e) => {
    e.preventDefault();
    if (email) {
      console.log('Email captured:', email);
      setEmail('');
    }
  };

  if (status === 'authenticated') {
    return null;
  }

  return (
    <div className="min-h-screen bg-bg">
      {/* Navigation */}
      <nav className="bg-card border-b border-border sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <h1 className="text-2xl font-bold text-accent">IPO Tracker</h1>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              {/* Navigation Links - Desktop */}
              <div className="hidden md:flex items-center space-x-8">
                <Link href="/ipos" className="text-muted hover:text-accent px-3 py-2 text-sm font-medium transition-colors">
                  All IPOs
                </Link>
                <Link href="/app" className="text-muted hover:text-accent px-3 py-2 text-sm font-medium transition-colors">
                  Dashboard
                </Link>
              </div>
              
              {/* Theme Toggle and Auth Button */}
              <div className="flex items-center space-x-3">
                <ThemeToggle />
                <AuthButton />
              </div>

              {/* Mobile menu button */}
              <div className="md:hidden">
                <button
                  onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                  className="text-muted hover:text-accent p-2 rounded-md transition-colors"
                >
                  {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Mobile menu */}
        {mobileMenuOpen && (
          <div className="md:hidden">
            <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3 bg-card border-t border-border">
              <Link
                href="/ipos"
                className="text-muted hover:text-accent block px-3 py-2 text-base font-medium transition-colors"
                onClick={() => setMobileMenuOpen(false)}
              >
                All IPOs
              </Link>
              <Link
                href="/app"
                className="text-muted hover:text-accent block px-3 py-2 text-base font-medium transition-colors"
                onClick={() => setMobileMenuOpen(false)}
              >
                Dashboard
              </Link>
            </div>
          </div>
        )}
      </nav>

      {/* Hero Section */}
      <section className="bg-gradient-to-b from-bg to-card py-12 sm:py-16 md:py-20 lg:py-32">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h1 className="text-3xl sm:text-4xl md:text-5xl lg:text-6xl font-extrabold mb-4 sm:mb-6 leading-tight text-text tracking-tight">
              All IPOs.<br />
              <span className="text-accent">One Dashboard.</span>
            </h1>
            
            <p className="text-lg sm:text-xl lg:text-2xl text-muted mb-8 sm:mb-12 max-w-3xl mx-auto tracking-tight px-4">
              Real-time data, trusted by thousands of investors.
            </p>

            <Link
              href="/ipos"
              className="group inline-flex items-center px-6 sm:px-8 py-3 sm:py-4 bg-accent text-white rounded-lg font-semibold text-base sm:text-lg hover:bg-accent-hover transition-all duration-300 transform hover:scale-105 hover:shadow-xl"
            >
              Explore IPOs
              <ArrowRight className="ml-2 w-4 h-4 sm:w-5 sm:h-5 group-hover:translate-x-1 transition-transform duration-300" />
            </Link>
          </div>
        </div>
      </section>

      {/* Mini Dashboard Preview */}
      <section className="py-8 sm:py-12 md:py-16 bg-card">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8">
            <h2 className="text-xl sm:text-2xl md:text-3xl font-bold text-text mb-3 sm:mb-4 tracking-tight">Live IPO Dashboard Preview</h2>
            <p className="text-base sm:text-lg text-muted tracking-tight px-4">See what you'll get with real-time data</p>
          </div>

          <div className="bg-bg border border-border rounded-xl overflow-hidden shadow-sm">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-secondary">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-muted uppercase tracking-wider">Company</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-muted uppercase tracking-wider">GMP</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-muted uppercase tracking-wider">Subscription</th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-muted uppercase tracking-wider">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {sampleIPOs.map((ipo, index) => (
                    <tr key={ipo.symbol} className="hover:bg-secondary/50 transition-colors duration-200">
                      <td className="px-4 py-4 whitespace-nowrap">
                        <div>
                          <div className="text-sm font-medium text-text">{ipo.symbol}</div>
                          <div className="text-xs text-muted">{ipo.name}</div>
                        </div>
                      </td>
                      <td className="px-4 py-4 whitespace-nowrap">
                        <span className="text-sm font-semibold text-success">{ipo.gmp}</span>
                      </td>
                      <td className="px-4 py-4 whitespace-nowrap">
                        <span className="text-sm font-semibold text-accent">{ipo.subscription}</span>
                      </td>
                      <td className="px-4 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                          ipo.status === 'Active' 
                            ? 'bg-success/10 text-success' 
                            : 'bg-accent/10 text-accent'
                        }`}>
                          {ipo.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      {/* Live Snapshot Section */}
      <section className="py-8 sm:py-12 md:py-16 bg-bg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            {/* Mobile Layout */}
            <div className="block sm:hidden space-y-4">
              <div className="flex items-center justify-center space-x-2">
                <div className="w-3 h-3 bg-accent rounded-full animate-pulse"></div>
                <span className="text-lg font-bold text-text">Today: <span className="text-accent"><CountUp end={liveStats.active} duration={1500} /></span> Active IPOs</span>
              </div>
              <div className="flex items-center justify-center space-x-2">
                <div className="w-3 h-3 bg-success rounded-full"></div>
                <span className="text-lg font-bold text-text"><span className="text-success"><CountUp end={liveStats.upcoming} duration={1800} /></span> Upcoming</span>
              </div>
              <div className="flex items-center justify-center space-x-2">
                <div className="w-3 h-3 bg-muted rounded-full"></div>
                <span className="text-lg font-bold text-text"><span className="text-muted"><CountUp end={liveStats.closed} duration={2000} /></span> Closed This Month</span>
              </div>
            </div>

            {/* Desktop Layout */}
            <div className="hidden sm:block">
              <div className="inline-flex items-center space-x-4 lg:space-x-8 text-xl lg:text-2xl xl:text-3xl font-bold text-text">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-accent rounded-full animate-pulse"></div>
                  <span>Today: <span className="text-accent"><CountUp end={liveStats.active} duration={1500} /></span> Active IPOs</span>
                </div>
                <span className="text-muted">|</span>
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-success rounded-full"></div>
                  <span><span className="text-success"><CountUp end={liveStats.upcoming} duration={1800} /></span> Upcoming</span>
                </div>
                <span className="text-muted">|</span>
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-muted rounded-full"></div>
                  <span><span className="text-muted"><CountUp end={liveStats.closed} duration={2000} /></span> Closed This Month</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Search & Market Overview */}
      <section className="py-8 sm:py-12 md:py-16 bg-card">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8 sm:mb-12">
            <h2 className="text-xl sm:text-2xl md:text-3xl font-bold text-text mb-3 sm:mb-4 tracking-tight">Search & Market Overview</h2>
            <p className="text-base sm:text-lg text-muted tracking-tight px-4">Find IPOs and track market movements in real-time</p>
          </div>

          {/* Search Bar */}
          <div className="max-w-2xl mx-auto mb-8 sm:mb-12 px-4">
            <EnhancedSearch
              placeholder="Search IPO by name / ticker"
              className="w-full"
              size="large"
              showAnalytics={false}
            />
          </div>

          {/* Interactive Market Snapshot */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
            {/* Live GMP Card */}
            <div className="group bg-bg border border-border rounded-xl p-4 sm:p-6 text-center hover:shadow-lg hover:scale-105 transition-all duration-300 cursor-pointer">
              <div className="w-10 h-10 sm:w-12 sm:h-12 border border-accent rounded-lg flex items-center justify-center mx-auto mb-3 sm:mb-4 group-hover:bg-accent/10 transition-colors duration-300">
                <TrendingUp className="w-5 h-5 sm:w-6 sm:h-6 text-accent" />
              </div>
              <h3 className="text-base sm:text-lg font-semibold text-text mb-2">Live GMP</h3>
              <div className="flex items-center justify-center space-x-2 mb-2">
                <TrendingUp className="w-3 h-3 sm:w-4 sm:h-4 text-success" />
                <p className="text-xl sm:text-2xl font-bold text-success">+8.5%</p>
              </div>
              <p className="text-xs sm:text-sm text-muted">Average premium today</p>
            </div>

            {/* Subscription Data Card */}
            <div className="group bg-bg border border-border rounded-xl p-4 sm:p-6 text-center hover:shadow-lg hover:scale-105 transition-all duration-300 cursor-pointer">
              <div className="w-10 h-10 sm:w-12 sm:h-12 border border-accent rounded-lg flex items-center justify-center mx-auto mb-3 sm:mb-4 group-hover:bg-accent/10 transition-colors duration-300">
                <Activity className="w-5 h-5 sm:w-6 sm:h-6 text-accent" />
              </div>
              <h3 className="text-base sm:text-lg font-semibold text-text mb-2">Subscription Data</h3>
              <div className="flex items-center justify-center space-x-2 mb-2">
                <TrendingUp className="w-3 h-3 sm:w-4 sm:h-4 text-accent" />
                <p className="text-xl sm:text-2xl font-bold text-accent">2.3x</p>
              </div>
              <p className="text-xs sm:text-sm text-muted">Average subscription rate</p>
            </div>

            {/* Market Pulse Card */}
            <div className="group bg-bg border border-border rounded-xl p-4 sm:p-6 text-center hover:shadow-lg hover:scale-105 transition-all duration-300 cursor-pointer sm:col-span-2 lg:col-span-1">
              <div className="w-10 h-10 sm:w-12 sm:h-12 border border-accent rounded-lg flex items-center justify-center mx-auto mb-3 sm:mb-4 group-hover:bg-accent/10 transition-colors duration-300">
                <BarChart3 className="w-5 h-5 sm:w-6 sm:h-6 text-accent" />
              </div>
              <h3 className="text-base sm:text-lg font-semibold text-text mb-2">Today's Market Pulse</h3>
              <div className="flex items-center justify-center space-x-2 mb-2">
                <TrendingUp className="w-3 h-3 sm:w-4 sm:h-4 text-success" />
                <p className="text-xl sm:text-2xl font-bold text-success">Bullish</p>
              </div>
              <p className="text-xs sm:text-sm text-muted">Market sentiment</p>
            </div>
          </div>
        </div>
      </section>

      {/* Differentiator Section */}
      <section className="py-12 sm:py-16 md:py-20 bg-secondary">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8 sm:mb-12 md:mb-16">
            <h2 className="text-xl sm:text-2xl md:text-3xl font-bold text-text mb-3 sm:mb-4 tracking-tight">Why Choose Us</h2>
            <p className="text-base sm:text-lg text-muted tracking-tight px-4">Built for serious investors who need reliable data</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 sm:gap-8">
            <div className="group text-center opacity-0 animate-fade-in-up" style={{ animationDelay: '0.1s', animationFillMode: 'forwards' }}>
              <div className="w-12 h-12 sm:w-14 sm:h-14 md:w-16 md:h-16 border-2 border-accent rounded-full flex items-center justify-center mx-auto mb-4 sm:mb-6 group-hover:bg-accent/10 transition-all duration-300">
                <CheckCircle className="w-6 h-6 sm:w-7 sm:h-7 md:w-8 md:h-8 text-accent" />
              </div>
              <h3 className="text-lg sm:text-xl font-semibold text-text mb-3 sm:mb-4 tracking-tight">Real-time verified data</h3>
              <p className="text-sm sm:text-base text-muted tracking-tight px-2">Live updates from trusted exchanges and verified sources</p>
            </div>

            <div className="group text-center opacity-0 animate-fade-in-up" style={{ animationDelay: '0.3s', animationFillMode: 'forwards' }}>
              <div className="w-12 h-12 sm:w-14 sm:h-14 md:w-16 md:h-16 border-2 border-accent rounded-full flex items-center justify-center mx-auto mb-4 sm:mb-6 group-hover:bg-accent/10 transition-all duration-300">
                <TrendingUp className="w-6 h-6 sm:w-7 sm:h-7 md:w-8 md:h-8 text-accent" />
              </div>
              <h3 className="text-lg sm:text-xl font-semibold text-text mb-3 sm:mb-4 tracking-tight">GMP tracking across sources</h3>
              <p className="text-sm sm:text-base text-muted tracking-tight px-2">Comprehensive grey market premium data from multiple reliable sources</p>
            </div>

            <div className="group text-center opacity-0 animate-fade-in-up" style={{ animationDelay: '0.5s', animationFillMode: 'forwards' }}>
              <div className="w-12 h-12 sm:w-14 sm:h-14 md:w-16 md:h-16 border-2 border-accent rounded-full flex items-center justify-center mx-auto mb-4 sm:mb-6 group-hover:bg-accent/10 transition-all duration-300">
                <Zap className="w-6 h-6 sm:w-7 sm:h-7 md:w-8 md:h-8 text-accent" />
              </div>
              <h3 className="text-lg sm:text-xl font-semibold text-text mb-3 sm:mb-4 tracking-tight">Zero clutter, built for investors</h3>
              <p className="text-sm sm:text-base text-muted tracking-tight px-2">Clean interface focused on what matters most to IPO investors</p>
            </div>
          </div>
        </div>
      </section>

      {/* Live GMP Snapshot */}
      <section className="py-8 sm:py-12 md:py-16 bg-bg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="bg-card border border-border rounded-xl p-4 sm:p-6 md:p-8">
            <div className="flex flex-col lg:flex-row items-center justify-between">
              <div className="text-center lg:text-left mb-6 lg:mb-0 w-full lg:w-auto">
                <h3 className="text-xl sm:text-2xl font-bold text-text mb-2">Live GMP Tracking</h3>
                <p className="text-sm sm:text-base text-muted mb-4">Real-time grey market premium data</p>
                
                {/* Mobile Layout */}
                <div className="block lg:hidden space-y-4">
                  <div className="group text-center relative">
                    <div className="flex items-center justify-center space-x-2 mb-1">
                      <div className="w-5 h-5 bg-gradient-to-br from-blue-500 to-blue-600 rounded text-white flex items-center justify-center text-xs font-bold">R</div>
                      <div className="text-2xl font-bold text-success">+12.5%</div>
                    </div>
                    <div className="text-sm text-muted">RELIANCE</div>
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-text text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none whitespace-nowrap">
                      Oil & Gas
                    </div>
                  </div>
                  <div className="group text-center relative">
                    <div className="flex items-center justify-center space-x-2 mb-1">
                      <div className="w-5 h-5 bg-gradient-to-br from-green-500 to-green-600 rounded text-white flex items-center justify-center text-xs font-bold">T</div>
                      <div className="text-2xl font-bold text-success">+9.2%</div>
                    </div>
                    <div className="text-sm text-muted">TCS</div>
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-text text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none whitespace-nowrap">
                      IT Services
                    </div>
                  </div>
                  <div className="group text-center relative">
                    <div className="flex items-center justify-center space-x-2 mb-1">
                      <div className="w-5 h-5 bg-gradient-to-br from-purple-500 to-purple-600 rounded text-white flex items-center justify-center text-xs font-bold">H</div>
                      <div className="text-2xl font-bold text-success">+7.8%</div>
                    </div>
                    <div className="text-sm text-muted">HDFC</div>
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-text text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none whitespace-nowrap">
                      Banking
                    </div>
                  </div>
                </div>

                {/* Desktop Layout */}
                <div className="hidden lg:flex items-center space-x-4">
                  <div className="group text-center relative">
                    <div className="flex items-center justify-center space-x-2 mb-1">
                      <div className="w-6 h-6 bg-gradient-to-br from-blue-500 to-blue-600 rounded text-white flex items-center justify-center text-xs font-bold">R</div>
                      <div className="text-3xl font-bold text-success">+12.5%</div>
                    </div>
                    <div className="text-sm text-muted">RELIANCE</div>
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-text text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none whitespace-nowrap">
                      Oil & Gas
                    </div>
                  </div>
                  <div className="group text-center relative">
                    <div className="flex items-center justify-center space-x-2 mb-1">
                      <div className="w-6 h-6 bg-gradient-to-br from-green-500 to-green-600 rounded text-white flex items-center justify-center text-xs font-bold">T</div>
                      <div className="text-3xl font-bold text-success">+9.2%</div>
                    </div>
                    <div className="text-sm text-muted">TCS</div>
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-text text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none whitespace-nowrap">
                      IT Services
                    </div>
                  </div>
                  <div className="group text-center relative">
                    <div className="flex items-center justify-center space-x-2 mb-1">
                      <div className="w-6 h-6 bg-gradient-to-br from-purple-500 to-purple-600 rounded text-white flex items-center justify-center text-xs font-bold">H</div>
                      <div className="text-3xl font-bold text-success">+7.8%</div>
                    </div>
                    <div className="text-sm text-muted">HDFC</div>
                    <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 px-3 py-2 bg-text text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none whitespace-nowrap">
                      Banking
                    </div>
                  </div>
                </div>
              </div>
              <Link
                href="/app"
                className="group inline-flex items-center px-4 sm:px-6 py-2 sm:py-3 bg-accent text-white rounded-lg font-semibold text-sm sm:text-base hover:bg-accent-hover transition-all duration-300 w-full sm:w-auto justify-center"
              >
                View Full Dashboard
                <ArrowRight className="ml-2 w-4 h-4 group-hover:translate-x-1 transition-transform duration-300" />
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Social Proof Section */}
      <section className="py-8 sm:py-12 md:py-16 bg-card">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <h3 className="text-xl sm:text-2xl font-bold text-text mb-6 sm:mb-8">Trusted Data Sources</h3>
            <div className="flex flex-wrap justify-center items-center gap-4 sm:gap-6 md:gap-8">
              <div className="group flex items-center space-x-2">
                <Building2 className="w-5 h-5 sm:w-6 sm:h-6 text-muted group-hover:text-accent transition-colors duration-300" />
                <span className="text-base sm:text-lg font-semibold text-text">NSE</span>
              </div>
              <div className="group flex items-center space-x-2">
                <Building2 className="w-5 h-5 sm:w-6 sm:h-6 text-muted group-hover:text-accent transition-colors duration-300" />
                <span className="text-base sm:text-lg font-semibold text-text">BSE</span>
              </div>
              <div className="group flex items-center space-x-2">
                <Shield className="w-5 h-5 sm:w-6 sm:h-6 text-muted group-hover:text-accent transition-colors duration-300" />
                <span className="text-base sm:text-lg font-semibold text-text">SEBI</span>
              </div>
            </div>
            <p className="text-sm sm:text-base text-muted mt-4 sm:mt-6 px-4">Data aggregated from trusted exchanges and sources</p>
            <div className="flex flex-wrap justify-center items-center gap-3 sm:gap-6 mt-4">
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs sm:text-sm bg-success/10 text-success animate-pulse">
                <CheckCircle className="w-3 h-3 sm:w-4 sm:h-4 mr-1" />
                99.9% uptime
              </span>
              <span className="inline-flex items-center px-3 py-1 rounded-full text-xs sm:text-sm bg-accent/10 text-accent">
                <Activity className="w-3 h-3 sm:w-4 sm:h-4 mr-1" />
                Real-time updates
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* Secondary CTA - Email Capture */}
      <section className="py-8 sm:py-12 md:py-16 bg-secondary">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <div className="bg-card border border-border rounded-xl p-6 sm:p-8">
            <h3 className="text-xl sm:text-2xl font-bold text-text mb-3 sm:mb-4">Get Live Alerts</h3>
            <p className="text-sm sm:text-base text-muted mb-6 sm:mb-8">Stay updated with real-time IPO notifications and market insights</p>
            
            <form onSubmit={handleEmailSubmit} className="max-w-md mx-auto">
              <div className="flex flex-col sm:flex-row gap-3">
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Enter your email"
                  className="flex-1 px-4 py-3 border border-border rounded-lg bg-bg text-text placeholder-muted focus:outline-none focus:ring-2 focus:ring-accent focus:border-transparent"
                  required
                />
                <button
                  type="submit"
                  className="group inline-flex items-center justify-center px-6 py-3 bg-accent text-white rounded-lg font-semibold text-sm sm:text-base hover:bg-accent-hover transition-all duration-300 transform hover:scale-105 hover:shadow-lg"
                >
                  <Bell className="w-4 h-4 mr-2 group-hover:animate-pulse" />
                  Get Alerts
                </button>
              </div>
            </form>
            
            <p className="text-xs text-muted mt-4">No spam. Unsubscribe anytime.</p>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-12 sm:py-16 md:py-20 bg-accent">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-2xl sm:text-3xl md:text-4xl font-bold text-white mb-4 sm:mb-6">
            Track IPOs Now
          </h2>
          <p className="text-lg sm:text-xl text-white/90 mb-6 sm:mb-8 tracking-tight px-4">
            Join thousands of investors making informed decisions
          </p>
          <Link
            href="/ipos"
            className="group inline-flex items-center px-6 sm:px-8 py-3 sm:py-4 bg-white text-accent rounded-lg font-semibold text-base sm:text-lg hover:bg-gray-100 transition-all duration-300 transform hover:scale-105 hover:shadow-xl"
          >
            Explore IPOs
            <ArrowRight className="ml-2 w-4 h-4 sm:w-5 sm:h-5 group-hover:translate-x-1 transition-transform duration-300" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-card border-t border-border py-8 sm:py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 sm:gap-8">
            {/* Platform */}
            <div className="text-center sm:text-left">
              <h3 className="text-base sm:text-lg font-semibold text-text mb-3 sm:mb-4">Platform</h3>
              <ul className="space-y-2">
                <li><Link href="/" className="text-sm sm:text-base text-muted hover:text-text transition-colors">Home</Link></li>
                <li><Link href="/ipos" className="text-sm sm:text-base text-muted hover:text-text transition-colors">IPOs</Link></li>
                <li><Link href="/app" className="text-sm sm:text-base text-muted hover:text-text transition-colors">Dashboard</Link></li>
              </ul>
            </div>

            {/* Company */}
            <div className="text-center sm:text-left">
              <h3 className="text-base sm:text-lg font-semibold text-text mb-3 sm:mb-4">Company</h3>
              <ul className="space-y-2">
                <li><Link href="/about" className="text-sm sm:text-base text-muted hover:text-text transition-colors">About</Link></li>
                <li><Link href="/contact" className="text-sm sm:text-base text-muted hover:text-text transition-colors">Contact</Link></li>
              </ul>
            </div>

            {/* Legal */}
            <div className="text-center sm:text-left">
              <h3 className="text-base sm:text-lg font-semibold text-text mb-3 sm:mb-4">Compliance</h3>
              <ul className="space-y-2">
                <li><Link href="/disclaimer" className="text-sm sm:text-base text-muted hover:text-text transition-colors">Disclaimer</Link></li>
                <li><Link href="/privacy" className="text-sm sm:text-base text-muted hover:text-text transition-colors">Privacy Policy</Link></li>
                <li><Link href="/terms" className="text-sm sm:text-base text-muted hover:text-text transition-colors">Terms of Service</Link></li>
              </ul>
            </div>

            {/* Social */}
            <div className="text-center sm:text-left">
              <h3 className="text-base sm:text-lg font-semibold text-text mb-3 sm:mb-4">Connect</h3>
              <div className="flex justify-center sm:justify-start space-x-3 sm:space-x-4 mb-3 sm:mb-4">
                <a href="#" className="w-7 h-7 sm:w-8 sm:h-8 bg-secondary rounded-lg flex items-center justify-center text-muted hover:text-accent hover:bg-accent/10 transition-all duration-300">
                  <Globe className="w-3 h-3 sm:w-4 sm:h-4" />
                </a>
                <a href="#" className="w-7 h-7 sm:w-8 sm:h-8 bg-secondary rounded-lg flex items-center justify-center text-muted hover:text-accent hover:bg-accent/10 transition-all duration-300">
                  <Twitter className="w-3 h-3 sm:w-4 sm:h-4" />
                </a>
                <a href="#" className="w-7 h-7 sm:w-8 sm:h-8 bg-secondary rounded-lg flex items-center justify-center text-muted hover:text-accent hover:bg-accent/10 transition-all duration-300">
                  <Linkedin className="w-3 h-3 sm:w-4 sm:h-4" />
                </a>
              </div>
              <p className="text-xs sm:text-sm text-muted">Follow us for updates</p>
            </div>
          </div>

          <div className="border-t border-border mt-6 sm:mt-8 pt-6 sm:pt-8 text-center">
            <p className="text-muted text-xs sm:text-sm px-4">
              Data provided for informational purposes only. Not financial advice.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
