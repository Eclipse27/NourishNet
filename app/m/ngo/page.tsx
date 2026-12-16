'use client';
import { useCallback, useEffect, useState } from 'react';
import { MobileHeader } from '@/components/MobileHeader';
import { QrScanner } from '@/components/QrScanner';
import { useRun } from '@/components/RunProvider';
import { Loading, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';
import { siteById } from '@/lib/data';

export default function NgoApp() {
  const { session, view, loading } = useRun();
  const ngoId = session.ngo_id || 'REC_03';
  const site = siteById(ngoId);
  const live = session.mode === 'live' && view?.kind === 'live';
  const [ships, setShips] = useState<any[]>([]);
  const [open, setOpen] = useState<string | null>(null);
  const [simConfirmed, setSimConfirmed] = useState<string[]>([]);
  const [msg, setMsg] = useState('');
  const load = useCallback(() => {
    if (live && view) api(`/shipments?run_id=${view.runId}`).then((r) => setShips(session.role === 'ngo' ? r : r.filter((s: any) => s.ngo_id === ngoId))).catch((e) => setMsg(e.message));
  }, [live, view, ngoId, session.role]);
  useEffect(() => { load(); }, [load]);
  if (loading || !view) return <Loading />;

  const rec = view.run.shipments.filter((s) => s.ngo_id === ngoId);
  const demand = view.run.ngos.find((n) => n.ngo_id === ngoId)?.demand_kg;
  const list = live
    ? ships.map((s) => ({ code: s.code, kg: s.quantity_kg, from: siteById(s.donor_id)?.label ?? s.donor_id, cat: s.food_category.replace('_', ' '), eta: s.planned_delivery_min, status: s.status }))
    : rec.map((s) => ({ code: s.code, kg: s.quantity_kg, from: s.donor_label, cat: s.category_label, eta: s.delivery_min, status: simConfirmed.includes(s.code) ? 'RECEIVED' : s.status }));
  const expected = list.filter((x) => x.status !== 'HELD_BACK').reduce((a, x) => a + x.kg, 0);
  const received = list.filter((x) => x.status === 'RECEIVED').reduce((a, x) => a + x.kg, 0);

  async function confirm(code: string, accepted: boolean, payload?: string) {
    setMsg('');
    if (!live) { setSimConfirmed([...simConfirmed, code]); setOpen(null); setMsg('Simulated in recorded mode: nothing was written.'); return; }
    try {
      const body: Record<string, unknown> = { accepted };
      if (payload) { if (payload.startsWith('NNSHIP:')) body.qr_payload = payload; else body.token = payload; }
      const d = await api(`/shipments/${code}/confirm`, { method: 'POST', body: JSON.stringify(body) });
      setMsg(`${code} ${d.status.toLowerCase()}. Custody record ${d.events.length - 1} written; chain ${d.chain_ok ? 'intact' : 'BROKEN'}.`);
      setOpen(null); load();
    } catch (x) { setMsg((x as Error).message); }
  }

  return (
    <>
      <MobileHeader role="NGO" site={`${site?.code ?? ngoId} · ${site?.label ?? ''}`.toUpperCase()} />
      <div className="p-4">
        <div className="grid grid-cols-2 gap-3">
          <div className="border border-ink bg-white p-3"><div className="kicker">EXPECTED</div><div className="mono text-xl">{expected.toFixed(1)} kg</div>{demand !== undefined && <div className="cap">of {demand} kg need</div>}</div>
          <div className="border border-ink bg-white p-3"><div className="kicker">RECEIVED</div><div className="mono text-xl text-safe">{received.toFixed(1)} kg</div><div className="cap">{list.filter((x) => x.status === 'RECEIVED').length} confirmed</div></div>
        </div>
        <h2 className="font-semibold mt-5">Coming today</h2>
        <ul>
          {list.map((x) => (
            <li key={x.code} className="py-3 border-b border-rule2">
              <div className="flex justify-between gap-2"><span>{x.cat} · <span className="mono">{x.kg.toFixed(2)} kg</span></span><StatusTag s={x.status} /></div>
              <div className="text-[13px] text-ink2">from {x.from} · <span className="mono">{x.code}</span>{x.eta !== null && x.eta !== undefined ? ` · ETA T+${Math.round(x.eta)}` : ''}</div>
              {x.status === 'HELD_BACK' && <div className="cap">Not dispatched: no route could deliver it with 60 min to spare.</div>}
              {(x.status === 'DELIVERED' || (!live && x.status === 'SAFE')) && (
                open === x.code ? (
                  <div className="mt-2 border border-rule p-3 bg-white flex flex-col gap-3">
                    <p className="text-[13px]">Check the food. Scan the label to confirm it is the right lot, or confirm without scanning.</p>
                    <QrScanner onCode={(c) => confirm(x.code, true, c)} manualLabel="Label code (optional)" />
                    <div className="flex gap-2"><button className="btn btn-safe flex-1" onClick={() => confirm(x.code, true)}>Confirm receipt</button><button className="btn btn-line" onClick={() => confirm(x.code, false)}>Reject</button></div>
                  </div>
                ) : <button className="btn btn-ink mt-2 w-full" onClick={() => setOpen(x.code)}>Confirm receipt</button>
              )}
            </li>
          ))}
        </ul>
        {list.length === 0 && <p className="cap">Nothing addressed to this NGO in the current run.</p>}
        {msg && <p role="status" className="mt-3 tag tag-base !whitespace-normal !text-[12px]">{msg}</p>}
        <p className="cap mt-4">Confirming records the hand-off in the chain of custody.</p>
      </div>
    </>
  );
}
