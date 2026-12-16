import Link from 'next/link';

export function LogoMark({ size = 22, dark = false }: { size?: number; dark?: boolean }) {
  return (
    <svg width={size} height={size} viewBox="0 0 22 22" aria-hidden="true">
      <rect x="1" y="1" width="20" height="20" fill="none" stroke={dark ? '#F6F6F3' : '#111418'} strokeWidth="2" />
      <path d="M5 15 L10 9 L13 12 L17 6" fill="none" stroke={dark ? '#5EB8AE' : '#0F766E'} strokeWidth="2" />
      <circle cx="17" cy="6" r="2" fill="#E8590C" />
    </svg>
  );
}

export function Logo({ dark = false, href = '/' }: { dark?: boolean; href?: string }) {
  return (
    <Link href={href} className="flex items-center gap-2.5 no-underline font-bold text-lg tracking-tight"
      style={{ color: dark ? '#F6F6F3' : '#111418' }}>
      <LogoMark dark={dark} />NourishNet
    </Link>
  );
}
