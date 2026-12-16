import { NextRequest, NextResponse } from 'next/server';
import { canAccess, homeFor, sessionFromCookies } from './lib/session';

export async function middleware(req: NextRequest) {
  const session = await sessionFromCookies((n) => req.cookies.get(n)?.value);
  const { pathname, search } = req.nextUrl;
  if (!session) {
    const url = req.nextUrl.clone();
    url.pathname = '/signin';
    url.search = `?next=${encodeURIComponent(pathname + search)}`;
    return NextResponse.redirect(url);
  }
  if (session.mustChangePassword && !pathname.startsWith('/account')) {
    const url = req.nextUrl.clone();
    url.pathname = '/account';
    url.search = '?first=1';
    return NextResponse.redirect(url);
  }
  if (session.mode === 'recorded' && pathname.startsWith('/account')) {
    const url = req.nextUrl.clone();
    url.pathname = '/signin';
    url.search = '';
    return NextResponse.redirect(url);
  }
  if (!canAccess(session.role, pathname)) {
    const url = req.nextUrl.clone();
    url.pathname = homeFor(session.role);
    url.search = '?denied=1';
    return NextResponse.redirect(url);
  }
  return NextResponse.next();
}

export const config = { matcher: ['/app/:path*', '/m/:path*', '/account/:path*', '/account'] };
