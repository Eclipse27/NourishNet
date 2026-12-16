'use client';
// Supplies the run every app screen displays. Live sessions load the latest run
// from the API; recorded sessions (or a live session whose API is unreachable)
// use a recorded run, which is always labelled as such.
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react';
import { api, ApiError } from '@/lib/client';
import { RECORDED_KEYS, recordedView } from '@/lib/recorded';
import type { RunView, Session } from '@/lib/types';

interface Ctx {
  session: Session;
  view: RunView | null;
  loading: boolean;
  apiOnline: boolean | null;
  recordedKey: string;
  setRecordedKey: (k: string) => void;
  refresh: () => Promise<void>;
  runPipeline: (body: Record<string, unknown>) => Promise<RunView>;
}
const RunCtx = createContext<Ctx | null>(null);

export function useRun() {
  const c = useContext(RunCtx);
  if (!c) throw new Error('useRun outside RunProvider');
  return c;
}

const KEY = 'nn_recorded_key';

export function liveView(j: any): RunView {
  return {
    kind: 'live', run: j.result, runId: j.id, runtimeSeconds: j.runtime_seconds, createdAt: j.created_at,
    label: `LIVE RUN #${j.id} · ${j.scenario_ref ?? j.source}`,
  };
}

export function RunProvider({ session, children }: { session: Session; children: ReactNode }) {
  const [recordedKey, setKey] = useState('S1');
  const [view, setView] = useState<RunView | null>(null);
  const [loading, setLoading] = useState(true);
  const [apiOnline, setApiOnline] = useState<boolean | null>(null);

  useEffect(() => {
    try { const k = localStorage.getItem(KEY); if (k && RECORDED_KEYS.includes(k)) setKey(k); } catch { /* storage blocked */ }
  }, []);

  const setRecordedKey = (k: string) => {
    setKey(k);
    try { localStorage.setItem(KEY, k); } catch { /* ignore */ }
  };

  const refresh = useCallback(async () => {
    setLoading(true);
    if (session.mode === 'recorded') {
      setView(recordedView(recordedKey));
      setApiOnline(null);
      setLoading(false);
      return;
    }
    try {
      const j = await api('/runs/latest');
      setView(liveView(j));
      setApiOnline(true);
    } catch (e) {
      const err = e as ApiError;
      if (err.status === 404) {
        setApiOnline(true);
        setView(recordedView(recordedKey, 'No live pipeline run yet. Showing a recorded run until you run the pipeline.'));
      } else if (err.status === 401) {
        window.location.href = '/signin?expired=1';
        return;
      } else {
        setApiOnline(false);
        setView(recordedView(recordedKey, 'The NourishNet API is unreachable. Showing a recorded run instead.'));
      }
    } finally {
      setLoading(false);
    }
  }, [session.mode, recordedKey]);

  useEffect(() => { refresh(); }, [refresh]);

  const runPipeline = async (body: Record<string, unknown>) => {
    const j = await api('/pipeline/run', { method: 'POST', body: JSON.stringify(body) });
    if (j.status === 'ERROR') throw new ApiError(422, j.error || 'Pipeline rejected the input');
    const v = liveView(j);
    setView(v);
    return v;
  };

  return (
    <RunCtx.Provider value={{ session, view, loading, apiOnline, recordedKey, setRecordedKey, refresh, runPipeline }}>
      {children}
    </RunCtx.Provider>
  );
}
