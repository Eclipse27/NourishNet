// Browser re-verification of a custody chain. Mirrors api/custody.py exactly:
// sha256(canonical JSON of {shipment_code, seq, event_type, actor, timestamp,
// details, prev_hash}) with sorted keys, no whitespace, integral floats as ints
// and other floats rounded to 6 decimals.
import type { CustodyRecord } from './types';

export const GENESIS = '0'.repeat(64);

function normalize(v: unknown): unknown {
  if (v === null || typeof v === 'boolean' || typeof v === 'string') return v;
  if (typeof v === 'number') {
    if (!Number.isFinite(v)) return String(v);
    const r = Math.round(v * 1e6) / 1e6;
    return Object.is(r, -0) ? 0 : r;
  }
  if (Array.isArray(v)) return v.map(normalize);
  if (typeof v === 'object') {
    const o = v as Record<string, unknown>;
    return Object.fromEntries(Object.keys(o).sort().map((k) => [k, normalize(o[k])]));
  }
  return String(v);
}

export function canonical(r: CustodyRecord): string {
  const fields = {
    actor: r.actor || '', details: r.details || {}, event_type: r.event_type, prev_hash: r.prev_hash,
    seq: Number(r.seq), shipment_code: r.shipment_code, timestamp: r.timestamp || '',
  };
  return JSON.stringify(normalize(fields));
}

async function sha256Hex(text: string): Promise<string> {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return Array.from(new Uint8Array(buf)).map((b) => b.toString(16).padStart(2, '0')).join('');
}

export async function verifyChain(chain: CustodyRecord[]): Promise<{ ok: boolean; badSeq: number | null; message: string }> {
  if (typeof crypto === 'undefined' || !crypto.subtle) return { ok: false, badSeq: null, message: 'WebCrypto unavailable (needs HTTPS or localhost).' };
  let prev = GENESIS;
  for (let i = 0; i < chain.length; i++) {
    const r = chain[i];
    if (Number(r.seq) !== i) return { ok: false, badSeq: i, message: `record ${i}: sequence out of order` };
    if (r.prev_hash !== prev) return { ok: false, badSeq: i, message: `record ${i}: prev_hash does not match record ${i - 1}` };
    if ((await sha256Hex(canonical(r))) !== r.hash) return { ok: false, badSeq: i, message: `record ${i}: hash does not match its contents` };
    prev = r.hash;
  }
  return { ok: true, badSeq: null, message: `chain intact · ${chain.length} records re-hashed in this browser` };
}
