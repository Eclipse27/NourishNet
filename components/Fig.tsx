import type { ReactNode } from 'react';

export function Sec({ children, className = '' }: { children: ReactNode; className?: string }) {
  return <div className={`sec ${className}`}>{children}</div>;
}

export function Fig({ n, caption, source, children, className = '' }:
  { n?: number | string; caption: ReactNode; source?: string; children: ReactNode; className?: string }) {
  return (
    <figure className={`m-0 ${className}`}>
      {children}
      <figcaption className="cap mt-3">
        {n !== undefined && <>Fig. {n} — </>}{caption}{source && <> Source: {source}</>}
      </figcaption>
    </figure>
  );
}

export function PageHead({ sec, title, children }: { sec: string; title: ReactNode; children?: ReactNode }) {
  return (
    <section className="gridbg border-b border-rule">
      <div className="max-w-page mx-auto px-4 md:px-10 pt-14 md:pt-16 pb-12">
        <Sec>{sec}</Sec>
        <h1 className="mt-3 text-[34px] md:text-[52px] font-semibold tracking-[-0.03em] leading-[1.05] max-w-[960px]">{title}</h1>
        {children}
      </div>
    </section>
  );
}

export function Bar({ value, max, color = '#0F766E', height = 22, label }:
  { value: number; max: number; color?: string; height?: number; label?: string }) {
  const w = max > 0 ? Math.max(0, Math.min(100, (value / max) * 100)) : 0;
  return (
    <div className="bg-well" style={{ height }} role={label ? 'img' : undefined} aria-label={label}>
      <div style={{ width: `${w}%`, height, background: color, transition: 'width .4s' }} />
    </div>
  );
}
