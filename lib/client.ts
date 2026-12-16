'use client';
// Browser-side helpers for talking to the FastAPI service through /api/nn/*.

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

export async function api<T = any>(path: string, init: RequestInit = {}): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`/api/nn${path}`, {
      ...init, headers: { 'content-type': 'application/json', ...(init.headers || {}) }, cache: 'no-store',
    });
  } catch {
    throw new ApiError(503, 'The web server could not be reached.');
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = typeof data.detail === 'string' ? data.detail
      : Array.isArray(data.detail) ? data.detail.map((d: any) => d.msg).join('; ') : res.statusText;
    throw new ApiError(res.status, detail === 'api_unreachable' ? 'The NourishNet API is not reachable.' : detail);
  }
  return data as T;
}

export async function signOut() {
  await fetch('/api/auth/logout', { method: 'POST' });
  window.location.href = '/signin';
}

export const minutesLabel = (m: number | null | undefined) => (m === null || m === undefined ? '—' : `T+${Math.round(m)}`);
