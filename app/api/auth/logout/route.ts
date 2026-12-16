import { NextResponse } from 'next/server';
import { MODE_COOKIE, ROLE_COOKIE, TOKEN_COOKIE } from '@/lib/session';

export async function POST() {
  const out = NextResponse.json({ ok: true });
  for (const c of [TOKEN_COOKIE, MODE_COOKIE, ROLE_COOKIE]) out.cookies.delete(c);
  return out;
}
