import { cookies } from 'next/headers';
import { sessionFromCookies } from './session';

export async function getSession() {
  const jar = cookies();
  return sessionFromCookies((n) => jar.get(n)?.value);
}
