'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useState } from 'react';
import { Logo } from './Logo';

export const SHOWCASE_NAV = [
  ['/system', 'System'], ['/models', 'Models'], ['/allocation', 'Allocation'], ['/routing', 'Routing'],
  ['/results', 'Results'], ['/data', 'Data'], ['/limitations', 'Limitations'], ['/paper', 'Paper & team'],
] as const;

export function ShowcaseHeader() {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  return (
    <header className="border-b border-rule bg-paper">
      <div className="max-w-page mx-auto px-4 md:px-10 h-16 flex items-center gap-8">
        <Logo />
        <nav aria-label="Project" className="hidden lg:flex gap-[22px] flex-1">
          {SHOWCASE_NAV.map(([href, label]) => (
            <Link key={href} href={href} className="navlink" aria-current={path === href ? 'page' : undefined}>{label}</Link>
          ))}
        </nav>
        <div className="flex-1 lg:hidden" />
        <Link href="/signin" className="btn btn-ink hidden sm:inline-flex" style={{ minHeight: 38 }}>Sign in →</Link>
        <button className="btn btn-line lg:hidden" aria-expanded={open} aria-controls="mnav" onClick={() => setOpen(!open)}>
          Menu
        </button>
      </div>
      {open && (
        <nav id="mnav" aria-label="Project (mobile)" className="lg:hidden border-t border-rule px-4 py-2 flex flex-col">
          {SHOWCASE_NAV.map(([href, label]) => (
            <Link key={href} href={href} className="py-3 border-b border-rule2 no-underline" onClick={() => setOpen(false)}
              aria-current={path === href ? 'page' : undefined}>{label}</Link>
          ))}
          <Link href="/signin" className="py-3 no-underline font-semibold">Sign in →</Link>
        </nav>
      )}
    </header>
  );
}

export function ShowcaseFooter() {
  return (
    <footer className="max-w-page mx-auto px-4 md:px-10 pt-12 pb-14 flex flex-wrap justify-between gap-5 text-sm text-muted border-t border-rule">
      <div>
        <div className="text-ink font-semibold">Dr. P. Balaji Srikaanth · S Rajat Pandey · Achintya Dwivedi</div>
        <div className="mt-1">BTech major project · SRM Institute of Science and Technology, Kattankulathur</div>
      </div>
      <div className="flex flex-col items-end gap-1"><div className="mono text-[13px]">Python · scikit-learn · FastAPI · OSRM · Next.js</div><a href="/privacy" className="text-[13px] underline">Privacy</a></div>
    </footer>
  );
}
