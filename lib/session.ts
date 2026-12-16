// Session handling shared by middleware, route handlers and server components.
// Live sessions carry the FastAPI JWT in an httpOnly cookie. If JWT_SECRET is set
// on the web server the signature is verified here; otherwise the token is only
// decoded for routing and every data request is still verified by the API.
import { decodeJwt, jwtVerify } from 'jose';
import type { Role, Session } from './types';

export const TOKEN_COOKIE = 'nn_token';
export const MODE_COOKIE = 'nn_mode';
export const ROLE_COOKIE = 'nn_role';
export const ROLES: Role[] = ['admin', 'dispatcher', 'donor', 'ngo', 'driver'];

export const apiBase = () => (process.env.NOURISHNET_API_URL || 'http://localhost:8000').replace(/\/$/, '');

export async function sessionFromCookies(get: (name: string) => string | undefined): Promise<Session | null> {
  const mode = get(MODE_COOKIE);
  if (mode === 'recorded') {
    const role = get(ROLE_COOKIE) as Role | undefined;
    if (!role || !ROLES.includes(role)) return null;
    return { mode: 'recorded', role, name: `Research view (${role})` };
  }
  const token = get(TOKEN_COOKIE);
  if (!token) return null;
  try {
    let claims: Record<string, any>;
    const secret = process.env.JWT_SECRET;
    if (secret) {
      claims = (await jwtVerify(token, new TextEncoder().encode(secret), { algorithms: ['HS256'] })).payload;
    } else {
      claims = decodeJwt(token);
      if (typeof claims.exp === 'number' && claims.exp * 1000 < Date.now()) return null;
    }
    if (!ROLES.includes(claims.role)) return null;
    return {
      mode: 'live', role: claims.role, name: claims.name, email: claims.email,
      donor_id: claims.donor_id, ngo_id: claims.ngo_id, vehicle_id: claims.vehicle_id,
      mustChangePassword: !!claims.mcp,
    };
  } catch {
    return null;
  }
}

/** Landing page per role. */
export function homeFor(role: Role): string {
  switch (role) {
    case 'donor': return '/m/donor';
    case 'ngo': return '/m/ngo';
    case 'driver': return '/m/driver';
    default: return '/app';
  }
}

/** May `role` open `path`? Admin may open everything. */
export function canAccess(role: Role, path: string): boolean {
  if (path.startsWith('/account')) return true;
  if (role === 'admin') return true;
  if (path.startsWith('/app')) return role === 'dispatcher';
  if (path.startsWith('/m/donor')) return role === 'donor' || role === 'dispatcher';
  if (path.startsWith('/m/ngo')) return role === 'ngo' || role === 'dispatcher';
  if (path.startsWith('/m/driver')) return role === 'driver' || role === 'dispatcher';
  return true;
}
