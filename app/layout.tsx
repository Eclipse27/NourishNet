import type { Metadata, Viewport } from 'next';
import '@/styles/globals.css';

export const metadata: Metadata = {
  title: { default: 'NourishNet', template: '%s · NourishNet' },
  description: 'Perishability-aware, fairness-driven food rescue: shelf-life prediction, PAPS 2.0 allocation and PA-VRP routing.',
  icons: { icon: [
    { url: '/favicon.ico?v=2', sizes: '16x16 24x24 32x32 48x48 64x64' },
    { url: '/favicon.svg', type: 'image/svg+xml', sizes: 'any' },
  ] },
};
export const viewport: Viewport = { width: 'device-width', initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        {/* eslint-disable-next-line @next/next/no-page-custom-font */}
        <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Serif:ital@1&display=swap" />
      </head>
      <body>
        <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 focus:bg-white focus:p-2 z-[2000]">Skip to content</a>
        {children}
      </body>
    </html>
  );
}
