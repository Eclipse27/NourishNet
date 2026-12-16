import { NextResponse } from 'next/server';
import { apiBase } from '@/lib/session';

export const maxDuration = 60;

export async function POST(req: Request) {
  const body = await req.text();
  try {
    const r = await fetch(`${apiBase()}/auth/register`, {
      method: 'POST', headers: { 'content-type': 'application/json', 'x-forwarded-for': req.headers.get('x-forwarded-for') ?? '' },
      body, cache: 'no-store',
    });
    return new NextResponse(await r.text(), { status: r.status, headers: { 'content-type': 'application/json' } });
  } catch {
    return NextResponse.json({ detail: 'The NourishNet server is not reachable. Please try again in a minute.' }, { status: 503 });
  }
}
