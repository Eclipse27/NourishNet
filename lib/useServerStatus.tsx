'use client';
// The API runs on a free plan that sleeps when idle. This hook wakes it (a direct
// browser ping, not limited by the web host's function timeout) and polls until
// it answers, so pages can say "starting the server" instead of failing.
import { useEffect, useState } from 'react';

export type ServerState = 'checking' | 'waking' | 'online' | 'offline';

export function useServerStatus(maxWaitMs = 150_000) {
  const [state, setState] = useState<ServerState>('checking');
  const [config, setConfig] = useState<Record<string, any>>({});
  useEffect(() => {
    let stop = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const started = Date.now();
    const wake = process.env.NEXT_PUBLIC_API_PUBLIC_URL;
    if (wake) fetch(`${wake.replace(/\/$/, '')}/livez`, { mode: 'no-cors', cache: 'no-store' }).catch(() => {});
    const poll = async () => {
      if (stop) return;
      try {
        const j = await (await fetch('/api/auth/config', { cache: 'no-store' })).json();
        if (j.online) { if (!stop) { setConfig(j); setState('online'); } return; }
      } catch { /* keep polling */ }
      if (stop) return;
      if (!wake || Date.now() - started > maxWaitMs) { setState('offline'); return; }
      setState('waking');
      timer = setTimeout(poll, 5000);
    };
    poll();
    return () => { stop = true; if (timer) clearTimeout(timer); };
  }, [maxWaitMs]);
  return { state, config };
}

export function ServerStatusLine({ state }: { state: ServerState }) {
  if (state === 'online') return <span className="text-safe">online</span>;
  if (state === 'checking') return <span>checking…</span>;
  if (state === 'waking') return <span className="text-urgenttext">starting the server (free hosting sleeps when idle; up to a minute)…</span>;
  return <span className="text-urgenttext">offline. Research results are still available below.</span>;
}
