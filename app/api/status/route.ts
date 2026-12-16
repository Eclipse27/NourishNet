import { NextResponse } from 'next/server';
import { apiBase } from '@/lib/session';

export async function GET() {
  try {
    const r = await fetch(`${apiBase()}/health`, { cache: 'no-store', signal: AbortSignal.timeout(3000) });
    if (r.ok) return NextResponse.json({ online: true, ...(await r.json()) });
  } catch { /* unreachable */ }
  return NextResponse.json({ online: false });
}
