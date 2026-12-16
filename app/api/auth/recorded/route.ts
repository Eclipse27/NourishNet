// Read-only "recorded runs" session: no API needed, nothing is written anywhere.
import { NextResponse } from 'next/server';
import { MODE_COOKIE, ROLES, ROLE_COOKIE, TOKEN_COOKIE, homeFor } from '@/lib/session';
import type { Role } from '@/lib/types';

export async function POST(req: Request) {
  const { role } = await req.json().catch(() => ({ role: 'dispatcher' }));
  if (!ROLES.includes(role) || role === 'admin') return NextResponse.json({ error: 'bad_role' }, { status: 400 });
  const out = NextResponse.json({ home: homeFor(role as Role) });
  out.cookies.set(MODE_COOKIE, 'recorded', { sameSite: 'lax', path: '/', maxAge: 60 * 60 * 8 });
  out.cookies.set(ROLE_COOKIE, role, { sameSite: 'lax', path: '/', maxAge: 60 * 60 * 8 });
  out.cookies.delete(TOKEN_COOKIE);
  return out;
}
