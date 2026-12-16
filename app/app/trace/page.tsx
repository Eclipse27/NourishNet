'use client';
import { useEffect, useState } from 'react';
import { Qr } from '@/components/Qr';
import { useRun } from '@/components/RunProvider';
import { Loading, PageTitle, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';
import { verifyChain } from '@/lib/custody';
import type { CustodyRecord } from '@/lib/types';
import { siteById } from '@/lib/data';

const lbl = (id: string) => { const s = siteById(id); return s ? `${s.code} ${s.label}` : id; };

interface Item { code: string; kg: number; from: string; to: string; status: string }

export default function Trace() {
  const { view, loading, session } = useRun();
  const live = view?.kind === 'live';
  const [items, setItems] = useState<Item[]>([]);
  const [sel, setSel] = useState<string | null>(null);
  const [chain, setChain] = useState<CustodyRecord[]>([]);
  const [qr, setQr] = useState<string | null>(null);
  const [serverCheck, setServerCheck] = useState<string>('');
  const [msg, setMsg] = useState('');

  useEffect(() => {
    if (!view) return;
    setSel(null); setChain([]); setMsg(''); setServerCheck('');
    if (live) {
      api<any[]>(`/shipments?run_id=${view.runId}`).then((rows) => setItems(rows.map((s) => ({ code: s.code, kg: s.quantity_kg, from: lbl(s.donor_id), to: lbl(s.ngo_id), status: s.status })))).catch((e) => setMsg(e.message));
    } else {
      setItems(view.run.shipments.map((s) => ({ code: s.code, kg: s.quantity_kg, from: `${s.donor_code} ${s.donor_label}`, to: `${s.ngo_code} ${s.ngo_label}`, status: s.status })));
    }
  }, [view, live]);

  useEffect(() => {
    if (!sel || !view) return;
    setMsg(''); setServerCheck('');
    if (live) {
      api(`/shipments/${sel}`).then((d) => {
        setChain(d.events.map((e: any) => ({ ...e, shipment_code: d.code })));
        setQr(d.qr_payload);
        setServerCheck(d.chain_ok ? 'Server check: chain intact' : `Server check FAILED: ${d.chain_message}`);
      }).catch((e) => setMsg(e.message));
    } else {
      setChain(view.run.custody?.[sel] ?? []);
      setQr(null);
    }
  }, [sel, view, live]);

  if (loading || !view) return <Loading />;
  const cur = items.find((x) => x.code === sel);
  return (
    <>
      <PageTitle title="Traceability">Each hand-off is a record whose SHA-256 hash includes the previous record, so changing any stored record breaks the chain. {live ? 'Records are written by the API when drivers and NGOs scan.' : 'Recorded run: pickup and drop records use the planned times (T+min); no physical scans happened.'}</PageTitle>
      <div className="grid lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.4fr)] gap-5">
        <div className="bg-white border border-rule max-h-[640px] overflow-y-auto">
          <ul aria-label="Shipments">
            {items.map((x) => (
              <li key={x.code}>
                <button onClick={() => setSel(x.code)} aria-pressed={sel === x.code}
                  className={`w-full text-left px-4 py-3 border-b border-rule2 flex justify-between items-start gap-3 ${sel === x.code ? 'bg-ink text-white' : 'hover:bg-well'}`}>
                  <span><span className="mono">{x.code}</span> · <span className="mono">{x.kg.toFixed(2)} kg</span><span className="block text-[12px] opacity-80">{x.from} → {x.to}</span></span>
                  <StatusTag s={x.status} />
                </button>
              </li>
            ))}
          </ul>
          {items.length === 0 && <p className="p-4 cap">No shipments in this run.</p>}
        </div>
        <section className="bg-white border border-ink p-5" aria-live="polite">
          {cur ? (
            <>
              <div className="flex flex-wrap justify-between gap-4">
                <div><div className="kicker">{cur.code}</div><h2 className="text-lg font-semibold">{cur.from} → {cur.to}</h2></div>
                {qr ? (
                  <figure className="m-0 text-center"><Qr text={qr} size={132} label={`QR hand-off code for ${cur.code}`} /><figcaption className="cap mt-1">Scannable hand-off code<br />(print and attach to the lot)</figcaption></figure>
                ) : !live ? <p className="cap max-w-[200px]">No hand-off QR for recorded runs: there is no live shipment to scan.</p> : null}
              </div>
              <ol className="mt-4">
                {chain.map((e) => (
                  <li key={e.seq} className="py-3 border-b border-rule2">
                    <div className="flex flex-wrap justify-between gap-2"><span className="font-semibold">{e.seq} · {e.event_type.replace('_', ' ')}</span><span className="mono text-[12px] text-muted">{e.timestamp} · {e.actor}</span></div>
                    <div className="text-[13px] text-ink2 mono mt-1 break-all">{Object.entries(e.details).filter(([, v]) => v !== null && v !== undefined).map(([k, v]) => `${k}=${v}`).join(' · ')}</div>
                    <div className="mono text-[11px] mt-1 break-all"><span className="text-faint">sha256 </span>{e.hash}</div>
                    <div className="mono text-[11px] break-all text-faint">prev&nbsp;&nbsp; {e.prev_hash}</div>
                  </li>
                ))}
              </ol>
              <div className="flex flex-wrap items-center gap-3 mt-4">
                <button className="btn btn-ink" onClick={async () => { const r = await verifyChain(chain); setMsg((r.ok ? '✓ ' : '✗ ') + r.message); }}>Re-check chain in this browser</button>
                {msg && <span role="status" className={`tag ${msg.startsWith('✓') ? 'tag-safe' : 'tag-urgent'} !whitespace-normal`}>{msg}</span>}
              </div>
              {serverCheck && <p className="cap mt-2">{serverCheck}</p>}
            </>
          ) : <p className="text-ink2">Select a shipment to see its chain of custody.</p>}
          {session.mode === 'recorded' && <p className="cap mt-4">Read-only demo. Sign in to the live API to record real scans.</p>}
        </section>
      </div>
    </>
  );
}
