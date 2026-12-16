import { NextRequest, NextResponse } from 'next/server';
import { MODE_COOKIE, TOKEN_COOKIE, apiBase, homeFor } from '@/lib/session';

export const maxDuration = 60;

export async function POST(req: NextRequest) {
  const token = req.cookies.get(TOKEN_COOKIE)?.value;
  if (!token) return NextResponse.json({ detail: 'Not signed in' }, { status: 401 });
  let r: Response;
  try {
    r = await fetch(`${apiBase()}/auth/change-password`, {
      method: 'POST', headers: { 'content-type': 'application/json', authorization: `Bearer ${token}` },
      body: await req.text(), cache: 'no-store',
    });
  } catch {
    return NextResponse.json({ detail: 'The NourishNet server is not reachable.' }, { status: 503 });
  }
  const data = await r.json().catch(() => ({}));
  if (!r.ok) return NextResponse.json({ detail: typeof data.detail === 'string' ? data.detail : 'Could not change the password' }, { status: r.status });
  const out = NextResponse.json({ ok: true, home: homeFor(data.user.role) });
  const secure = process.env.NODE_ENV === 'production' && process.env.COOKIE_INSECURE !== '1';
  out.cookies.set(TOKEN_COOKIE, data.access_token, { httpOnly: true, sameSite: 'lax', secure, path: '/', maxAge: 60 * 60 * 8 });
  out.cookies.set(MODE_COOKIE, 'live', { sameSite: 'lax', secure, path: '/', maxAge: 60 * 60 * 8 });
  return out;
}
