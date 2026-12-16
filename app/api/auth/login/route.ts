import { NextResponse } from 'next/server';
import { MODE_COOKIE, ROLE_COOKIE, TOKEN_COOKIE, apiBase, homeFor } from '@/lib/session';

export const maxDuration = 60;

export async function POST(req: Request) {
  const body = await req.json().catch(() => ({}));
  let res: Response;
  try {
    res = await fetch(`${apiBase()}/auth/login`, {
      // pass the visitor's address so per-IP login limits apply to them, not to Vercel
      method: 'POST', headers: { 'content-type': 'application/json', 'x-forwarded-for': req.headers.get('x-forwarded-for') ?? '' },
      body: JSON.stringify({ email: body.email, password: body.password }), cache: 'no-store',
    });
  } catch {
    return NextResponse.json({ error: 'api_unreachable', detail: 'The NourishNet API is not reachable.' }, { status: 503 });
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) return NextResponse.json({ error: 'login_failed', detail: data.detail || 'Sign-in failed' }, { status: res.status });
  const out = NextResponse.json({ user: data.user, home: data.user.must_change_password ? '/account?first=1' : homeFor(data.user.role) });
  const secure = process.env.NODE_ENV === 'production' && process.env.COOKIE_INSECURE !== '1';
  out.cookies.set(TOKEN_COOKIE, data.access_token, { httpOnly: true, sameSite: 'lax', secure, path: '/', maxAge: 60 * 60 * 8 });
  out.cookies.set(MODE_COOKIE, 'live', { sameSite: 'lax', secure, path: '/', maxAge: 60 * 60 * 8 });
  out.cookies.delete(ROLE_COOKIE);
  return out;
}
