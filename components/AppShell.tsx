'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import Image from 'next/image';
import { getStoredSession, setStoredSession, DEFAULT_USERS } from '@/lib/auth';
import { UserRole, UserSession } from '@/lib/types';

interface AppShellProps {
  children: React.ReactNode;
}

interface NavItem {
  label: string;
  href: string;
  icon: string;
  show?: boolean;
}

interface NavSection {
  title: string;
  show: boolean;
  items: NavItem[];
}

export const AppShell: React.FC<AppShellProps> = ({ children }) => {
  const pathname = usePathname();
  const [session, setSession] = useState<UserSession>(DEFAULT_USERS.ADMIN);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [utcTime, setUtcTime] = useState('14:26:08Z');
  const [localTime, setLocalTime] = useState('19:56:08');
  const [latencyMs, setLatencyMs] = useState(18);

  useEffect(() => {
    setSession(getStoredSession());

    // Update real-time clocks every second
    const interval = setInterval(() => {
      const now = new Date();
      setUtcTime(now.toISOString().slice(11, 19) + 'Z');
      setLocalTime(now.toTimeString().slice(0, 8));
      // Subtle realistic jitter in network latency
      setLatencyMs(16 + Math.floor(Math.sin(now.getSeconds()) * 4));
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  const handleRoleChange = (role: UserRole) => {
    const newSession = DEFAULT_USERS[role];
    setSession(newSession);
    setStoredSession(newSession);
  };

  // Role-specific navigation filtering
  const isDonor = session.role === 'DONOR';
  const isNGO = session.role === 'NGO';
  const isDriver = session.role === 'DRIVER';
  const isAdmin = session.role === 'ADMIN';

  const navSections: NavSection[] = [
    {
      title: 'MAIN OPERATIONS',
      show: isAdmin,
      items: [
        { label: 'Operations Command', href: '/', icon: 'dashboard', show: true },
        { label: 'Pickup & Delivery', href: '/pickup-delivery', icon: 'local_shipping', show: true },
        { label: 'Route Optimisation', href: '/route-optimisation', icon: 'alt_route', show: true },
        { label: 'PAPS 2.0 Allocation', href: '/paps-allocation', icon: 'account_tree', show: true },
        { label: 'Intelligence & Analytics', href: '/intelligence-analytics', icon: 'monitoring', show: true },
        { label: 'Obsidian Telemetry', href: '/telemetry', icon: 'tune', show: true },
      ],
    },
    {
      title: 'NETWORK & CUSTODY',
      show: isAdmin || isDonor || isNGO,
      items: [
        { label: 'Donation Intake', href: '/donations', icon: 'inventory_2', show: isAdmin || isDonor },
        { label: 'NGO Directory', href: '/ngos', icon: 'corporate_fare', show: isAdmin || isNGO },
        { label: 'QR Traceability', href: '/traceability', icon: 'qr_code_2', show: true },
        { label: 'Alerts & Incidents', href: '/alerts', icon: 'warning', show: isAdmin },
      ],
    },
    {
      title: 'PORTALS & ACCESS',
      show: true,
      items: [
        { label: 'Donor Portal', href: '/portal/donor', icon: 'badge', show: isAdmin || isDonor },
        { label: 'NGO Partner Portal', href: '/portal/ngo', icon: 'handshake', show: isAdmin || isNGO },
        { label: 'Volunteer Dispatch', href: '/portal/dispatch', icon: 'directions_run', show: isAdmin || isDriver },
      ],
    },
  ];

  return (
    <div className="min-h-screen bg-surface flex flex-col antialiased select-none">
      {/* 1. Top Fixed Operational Header */}
      <header className="fixed top-0 left-0 right-0 h-14 bg-surface-container-lowest/95 backdrop-blur-md border-b border-surface-variant z-50 flex items-center justify-between px-4">
        {/* Left: Mobile hamburger & Brand */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="md:hidden p-1.5 text-on-surface-variant hover:text-on-surface"
            aria-label="Toggle menu"
          >
            <span className="material-symbols-outlined text-xl">menu</span>
          </button>

          {/* Official NourishNet Brand Mark */}
          <Link href="/" className="flex items-center gap-2.5">
            <div className="relative w-7 h-7 rounded overflow-hidden border border-surface-variant flex-shrink-0">
              <Image
                src="/branding/nourishnet-mark.png"
                alt="NourishNet Mark"
                fill
                className="object-cover"
                priority
              />
            </div>
            <div className="hidden sm:flex flex-col leading-tight">
              <span className="font-display text-sm tracking-wider uppercase font-bold text-on-surface">
                NOURISH<span className="text-primary-container">NET</span>
              </span>
              <span className="font-mono text-[9px] tracking-widest text-outline uppercase">
                LOGISTICS & CUSTODY // CORE v2.0
              </span>
            </div>
          </Link>
        </div>

        {/* Center: Live Engine Telemetry Link Status */}
        <div className="hidden lg:flex items-center gap-3 px-3 py-1 rounded bg-surface-container border border-surface-variant">
          <span className="w-1.5 h-1.5 rounded-full bg-primary-container animate-pulse" />
          <span className="font-mono text-[11px] text-on-surface tracking-wide">
            LINK ACTIVE: <span className="text-[#58B887] font-bold">{latencyMs}MS</span> | PAPS 2.0 + PA-VRP SOLVER NOMINAL
          </span>
        </div>

        {/* Right: Clock & Role Switcher */}
        <div className="flex items-center gap-3">
          {/* UTC & Local Clocks */}
          <div className="hidden md:flex items-center gap-3 px-3 py-1 border-x border-surface-variant font-mono text-[11px]">
            <div className="flex flex-col items-end">
              <span className="text-outline text-[9px] uppercase">UTC TIME</span>
              <span className="text-on-surface font-semibold">{utcTime}</span>
            </div>
            <div className="flex flex-col items-end pl-2">
              <span className="text-outline text-[9px] uppercase">LOCAL HQ</span>
              <span className="text-on-surface font-semibold">{localTime}</span>
            </div>
          </div>

          {/* Role Switcher Selector */}
          <div className="flex items-center bg-surface-container px-2 py-1 rounded border border-surface-variant">
            <span className="material-symbols-outlined text-outline text-[16px] mr-1">
              badge
            </span>
            <select
              value={session.role}
              onChange={(e) => handleRoleChange(e.target.value as UserRole)}
              className="bg-transparent text-on-surface font-display text-xs uppercase font-bold focus:outline-none cursor-pointer"
            >
              <option className="bg-[#181B20] text-white" value="ADMIN">
                Admin: Alex Mercer
              </option>
              <option className="bg-[#181B20] text-white" value="DONOR">
                Donor: SRM Tech Park
              </option>
              <option className="bg-[#181B20] text-white" value="NGO">
                NGO: Udavum Karangal
              </option>
              <option className="bg-[#181B20] text-white" value="DRIVER">
                Driver: Tata Ace 01
              </option>
            </select>
          </div>

          {/* Alerts Bell */}
          <Link
            href="/alerts"
            className="relative p-1.5 text-on-surface-variant hover:text-on-surface hover:bg-surface-container rounded transition-colors"
          >
            <span className="material-symbols-outlined text-xl">notifications</span>
            <span className="absolute top-0 right-0 w-3.5 h-3.5 bg-primary-container text-white font-mono text-[9px] font-bold rounded-full flex items-center justify-center">
              3
            </span>
          </Link>
        </div>
      </header>

      {/* 2. Main Workspace Layout (Sidebar + Content Viewport) */}
      <div className="flex pt-14 flex-1">
        {/* Desktop Sidebar */}
        <aside
          className={`fixed left-0 top-14 bottom-0 z-40 bg-surface-container-lowest border-r border-surface-variant flex flex-col transition-all duration-200 ${
            sidebarOpen ? 'w-64' : 'w-16'
          } hidden md:flex`}
        >
          {/* Top Brand Banner with official NourishNet full logo in expanded state */}
          {sidebarOpen && (
            <div className="p-3 border-b border-surface-variant bg-surface-container-low/50">
              <div className="relative w-full h-12 rounded overflow-hidden border border-surface-variant/60">
                <Image
                  src="/branding/nourishnet-logo.jpg"
                  alt="NourishNet Official Logo"
                  fill
                  className="object-cover"
                />
              </div>
            </div>
          )}

          {/* Nav Links */}
          <nav className="flex-1 px-3 py-3 space-y-4 overflow-y-auto">
            {navSections.map(
              (section, sIdx) =>
                section.show && (
                  <div key={sIdx} className="space-y-1">
                    {sidebarOpen && (
                      <p className="px-2 py-1 font-display text-[10px] uppercase tracking-wider text-outline font-bold">
                        {section.title}
                      </p>
                    )}
                    {section.items.map((item) => {
                      if (item.show === false) return null;
                      const isActive = pathname === item.href;
                      return (
                        <Link
                          key={item.href}
                          href={item.href}
                          className={`flex items-center gap-2.5 px-2.5 py-1.5 rounded transition-all text-xs font-display uppercase tracking-wide ${
                            isActive
                              ? 'bg-primary-container text-white font-bold shadow-[0_0_12px_rgba(227,38,54,0.4)]'
                              : 'text-on-surface-variant hover:bg-surface-container hover:text-on-surface'
                          }`}
                          title={!sidebarOpen ? item.label : undefined}
                        >
                          <span className="material-symbols-outlined text-[18px]">
                            {item.icon}
                          </span>
                          {sidebarOpen && <span>{item.label}</span>}
                        </Link>
                      );
                    })}
                  </div>
                )
            )}
          </nav>

          {/* Sidebar Collapse Toggle & Node Status Footer */}
          <div className="p-3 border-t border-surface-variant bg-surface-container-low/50 flex items-center justify-between">
            {sidebarOpen ? (
              <div className="flex flex-col">
                <span className="font-mono text-[10px] text-outline">SRM CAMPUS NODE</span>
                <span className="font-mono text-[9px] text-[#58B887]">CHENNAI LOGISTICS</span>
              </div>
            ) : null}
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-1 rounded text-outline hover:text-on-surface hover:bg-surface-container"
              title={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
            >
              <span className="material-symbols-outlined text-sm">
                {sidebarOpen ? 'chevron_left' : 'chevron_right'}
              </span>
            </button>
          </div>
        </aside>

        {/* Mobile Flyout Drawer */}
        {mobileMenuOpen && (
          <div
            className="fixed inset-0 z-50 bg-black/80 md:hidden flex"
            onClick={() => setMobileMenuOpen(false)}
          >
            <div
              className="w-72 bg-surface-container-lowest h-full p-4 flex flex-col border-r border-surface-variant"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex items-center justify-between pb-3 border-b border-surface-variant mb-4">
                <span className="font-display font-bold text-sm tracking-wider uppercase text-on-surface">
                  NOURISH<span className="text-primary-container">NET</span>
                </span>
                <button
                  onClick={() => setMobileMenuOpen(false)}
                  className="p-1 text-outline hover:text-on-surface"
                >
                  <span className="material-symbols-outlined text-lg">close</span>
                </button>
              </div>

              <nav className="flex-1 space-y-4 overflow-y-auto">
                {navSections.map(
                  (section, sIdx) =>
                    section.show && (
                      <div key={sIdx} className="space-y-1">
                        <p className="px-2 py-1 font-display text-[10px] uppercase tracking-wider text-outline font-bold">
                          {section.title}
                        </p>
                        {section.items.map((item) => {
                          if (item.show === false) return null;
                          const isActive = pathname === item.href;
                          return (
                            <Link
                              key={item.href}
                              href={item.href}
                              onClick={() => setMobileMenuOpen(false)}
                              className={`flex items-center gap-2.5 px-2.5 py-2 rounded text-xs font-display uppercase tracking-wide ${
                                isActive
                                  ? 'bg-primary-container text-white font-bold'
                                  : 'text-on-surface-variant hover:bg-surface-container hover:text-on-surface'
                              }`}
                            >
                              <span className="material-symbols-outlined text-[18px]">
                                {item.icon}
                              </span>
                              <span>{item.label}</span>
                            </Link>
                          );
                        })}
                      </div>
                    )
                )}
              </nav>
            </div>
          </div>
        )}

        {/* 3. Main Page Content Viewport */}
        <main
          className={`flex-1 transition-all duration-200 ${
            sidebarOpen ? 'md:ml-64' : 'md:ml-16'
          } min-h-[calc(100vh-3.5rem)] bg-surface p-4 md:p-6 overflow-x-hidden`}
        >
          {children}
        </main>
      </div>
    </div>
  );
};
