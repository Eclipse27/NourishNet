import { NextResponse } from 'next/server';
import { apiBase } from '@/lib/session';

export async function GET() {
  try {
    const r = await fetch(`${apiBase()}/auth/demo-accounts`, { cache: 'no-store' });
    if (r.ok) return NextResponse.json({ online: true, accounts: await r.json() });
  } catch { /* API down */ }
  return NextResponse.json({ online: false, accounts: [] });
}
