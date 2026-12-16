import Link from 'next/link';
import type { ReactNode } from 'react';
import { Logo } from './Logo';

export function AuthFrame({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen gridbg">
      <header className="border-b border-rule bg-paper">
        <div className="max-w-page mx-auto px-4 md:px-10 h-16 flex items-center justify-between"><Logo />
          <nav className="flex gap-5 text-sm"><Link href="/" className="navlink">Project</Link><Link href="/privacy" className="navlink">Privacy</Link></nav>
        </div>
      </header>
      <main id="main" className="max-w-[1080px] mx-auto px-4 md:px-10 py-10 md:py-12">{children}</main>
    </div>
  );
}
