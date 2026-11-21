import type { Metadata } from 'next';
import '@/styles/globals.css';
import { AppShell } from '@/components/AppShell';
import { CustomCursor } from '@/components/CustomCursor';

export const metadata: Metadata = {
  title: 'NourishNet // AI-Driven Food Rescue & Perishability-Aware Logistics',
  description: 'AI-driven food surplus rescue, PAPS 2.0 fair allocation and PA-VRP vehicle routing platform.',
  icons: {
    icon: '/favicon.ico',
    shortcut: '/favicon.ico',
    apple: '/branding/nourishnet-mark.png',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-surface text-on-surface antialiased">
        <CustomCursor />
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}

