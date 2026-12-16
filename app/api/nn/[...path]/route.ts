// Proxy from the browser to the FastAPI service (NOURISHNET_API_URL), adding the
// bearer token from the httpOnly session cookie. Keeps the token out of JS.
import { NextRequest, NextResponse } from 'next/server';
import { TOKEN_COOKIE, apiBase } from '@/lib/session';

async function proxy(req: NextRequest, { params }: { params: { path: string[] } }) {
  const token = req.cookies.get(TOKEN_COOKIE)?.value;
  if (!token) return NextResponse.json({ detail: 'Not signed in to the live API' }, { status: 401 });
  const target = `${apiBase()}/${params.path.map(encodeURIComponent).join('/')}${req.nextUrl.search}`;
  const init: RequestInit = {
    method: req.method,
    headers: { authorization: `Bearer ${token}`, 'content-type': req.headers.get('content-type') || 'application/json' },
    cache: 'no-store',
  };
  if (!['GET', 'HEAD'].includes(req.method)) init.body = await req.text();
  let res: Response;
  try {
    res = await fetch(target, init);
  } catch {
    return NextResponse.json({ detail: 'api_unreachable' }, { status: 503 });
  }
  const headers = new Headers();
  const ct = res.headers.get('content-type');
  if (ct) headers.set('content-type', ct);
  return new NextResponse(res.status === 204 ? null : await res.arrayBuffer(), { status: res.status, headers });
}

export const GET = proxy, POST = proxy, PATCH = proxy, DELETE = proxy, PUT = proxy;
export const dynamic = 'force-dynamic';
// The API may need time on free hosting (cold start, pipeline runs on a small CPU).
export const maxDuration = 60;
