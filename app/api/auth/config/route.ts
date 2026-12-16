import { NextResponse } from 'next/server';
import { apiBase } from '@/lib/session';

export async function GET() {
  try {
    const r = await fetch(`${apiBase()}/auth/config`, { cache: 'no-store', signal: AbortSignal.timeout(8000) });
    if (r.ok) return NextResponse.json({ online: true, ...(await r.json()) });
  } catch { /* unreachable or waking up */ }
  return NextResponse.json({ online: false });
}
