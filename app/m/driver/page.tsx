'use client';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { MobileHeader } from '@/components/MobileHeader';
import { QrScanner } from '@/components/QrScanner';
import { useRun } from '@/components/RunProvider';
import { Loading, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';

export default function DriverApp() {
  const { session, view, loading } = useRun();
  const isDriver = session.role === 'driver';
  const [picked, setPicked] = useState<string | null>(null);
  const live = session.mode === 'live' && view?.kind === 'live';
  const [status, setStatus] = useState<Record<string, string>>({});
  const [active, setActive] = useState<{ code: string; action: 'pickup' | 'deliver' } | null>(null);
  const [msg, setMsg] = useState('');

  // A driver only ever sees their own van's route. Dispatchers/admins viewing this
  // screen can pick any van in the run (recorded demo drivers default to V04).
  const ownVan = session.vehicle_id || 'VEH_04';
  const vehicleId = isDriver ? ownVan : (picked ?? view?.run.routes.find((r) => r.vehicle_id === ownVan)?.vehicle_id ?? view?.run.routes[0]?.vehicle_id ?? ownVan);
  const route = view?.run.routes.find((r) => r.vehicle_id === vehicleId);
  const dbCode = useCallback((c: string) => (live && view ? `R${view.runId}-${c}` : c), [live, view]);
  const load = useCallback(() => {
    if (!live || !view) return;
    api<any[]>(`/shipments?run_id=${view.runId}`).then((rows) => setStatus(Object.fromEntries(rows.map((s) => [s.code, s.status])))).catch((e) => setMsg(e.message));
  }, [live, view]);
  useEffect(() => { load(); }, [load]);

  const steps = useMemo(() => (route ? route.stops.flatMap((st) => st.actions.map((a) => ({ st, a }))) : []), [route]);
  if (loading || !view) return <Loading />;
  const vanPicker = !isDriver && view.run.routes.length > 0 ? (
    <label className="field block px-4 pt-3"><span className="block font-mono text-[12px] text-muted mb-1.5">Viewing van (dispatcher)</span>
      <select value={vehicleId} onChange={(e) => setPicked(e.target.value)} aria-label="Van">
        {view.run.routes.map((r) => <option key={r.vehicle_id} value={r.vehicle_id}>{r.code}</option>)}
      </select></label>
  ) : null;
  if (!route) return (
    <>
      <MobileHeader role="DRIVER" site={vehicleId.replace('VEH_', 'V')} />
      {vanPicker}
      <p className="p-4 text-[15px]">No route for your van in the current run{view.kind === 'live' ? ` (run #${view.runId})` : ''}. The dispatcher did not need this van, or nothing could be routed safely.</p>
    </>
  );
  const ship = (c: string) => view.run.shipments.find((s) => s.code === c);
  const done = (code: string, action: string) => {
    const s = status[dbCode(code)];
    return action === 'PICKUP' ? ['PICKED_UP', 'DELIVERED', 'RECEIVED'].includes(s) : ['DELIVERED', 'RECEIVED'].includes(s);
  };
  const next = steps.find(({ a }) => !done(a.shipment_code, a.action));
  const load_kg = steps.reduce((t, { a }) => t + (done(a.shipment_code, a.action) ? (a.action === 'PICKUP' ? a.quantity_kg : -a.quantity_kg) : 0), 0);

  async function scan(code: string, action: 'pickup' | 'deliver', text: string) {
    setMsg('');
    if (!live) {
      setStatus({ ...status, [code]: action === 'pickup' ? 'PICKED_UP' : 'DELIVERED' });
      setActive(null); setMsg('Simulated in recorded mode: nothing was written.');
      return;
    }
    const body: Record<string, unknown> = { action };
    if (text.startsWith('NNSHIP:')) body.qr_payload = text; else body.token = text;
    try {
      const d = await api(`/shipments/${dbCode(code)}/scan`, { method: 'POST', body: JSON.stringify(body) });
      setStatus({ ...status, [d.code]: d.status }); setActive(null);
      setMsg(`${d.code}: ${d.status.replace('_', ' ').toLowerCase()} · custody record ${d.events.length - 1} hashed.`);
    } catch (x) { setMsg((x as Error).message); }
  }

  const n = next ? ship(next.a.shipment_code) : null;
  return (
    <>
      <MobileHeader role="DRIVER" site={`${route.code} · ${live ? 'LIVE ROUTE' : 'RECORDED ROUTE'}`} />
      {vanPicker}
      <div className="p-4">
        <div className="flex justify-between mono text-[13px]"><span>Step {next ? steps.indexOf(next) + 1 : steps.length} of {steps.length}</span><span>load {load_kg.toFixed(1)} kg</span></div>
        {next && n ? (
          <section className="border border-ink bg-white p-4 mt-2">
            <div className="kicker">{next.a.action} · {next.st.code} · T+{Math.round(next.st.arrival_min)} min</div>
            <div className="text-lg font-semibold mt-1">{next.st.label}</div>
            <div className="text-[14px]">{next.a.action === 'PICKUP' ? 'Collect' : 'Hand over'} <span className="mono">{next.a.quantity_kg.toFixed(2)} kg</span> · {n.category_label} · <span className="mono">{dbCode(n.code)}</span></div>
            {next.a.action === 'DELIVERY' && <div className="mt-2 flex justify-between"><span className="text-[13px]">Spare after 60-min buffer</span><span className={`mono ${n.spare_after_buffer_min !== null && n.spare_after_buffer_min < 30 ? 'text-urgenttext' : 'text-safe'}`}>{Math.round(n.spare_after_buffer_min ?? 0)} min</span></div>}
            {active?.code === n.code ? (
              <div className="mt-3"><QrScanner onCode={(t) => scan(n.code, active.action, t)} /><button className="btn btn-line w-full mt-2" onClick={() => setActive(null)}>Cancel</button></div>
            ) : (
              <button className="btn btn-ink w-full mt-3" onClick={() => setActive({ code: n.code, action: next.a.action === 'PICKUP' ? 'pickup' : 'deliver' })}>
                {next.a.action === 'PICKUP' ? 'Scan label at pickup' : 'Scan label at drop'}
              </button>
            )}
            {!live && <p className="cap mt-2">Recorded route: scanning is simulated; any code is accepted and nothing is stored.</p>}
          </section>
        ) : <p className="mt-3 tag tag-safe">All stops on this route are done.</p>}
        {msg && <p role="status" className="mt-3 tag tag-base !whitespace-normal !text-[12px]">{msg}</p>}
        <h2 className="font-semibold mt-5">Route</h2>
        <ol>
          {steps.map(({ st, a }, k) => {
            const ok = done(a.shipment_code, a.action);
            return (
              <li key={k} className={`py-2 border-b border-rule2 flex justify-between gap-2 text-[14px] ${ok ? 'opacity-60' : ''}`}>
                <span><span className="mono">T+{Math.round(st.arrival_min)}</span> {st.code} · {a.action === 'PICKUP' ? 'Pickup' : 'Drop'} <span className="mono">{a.quantity_kg.toFixed(1)} kg</span></span>
                {ok ? <StatusTag s={a.action === 'PICKUP' ? 'PICKED_UP' : 'DELIVERED'} /> : <span className="mono text-[12px] text-muted">{dbCode(a.shipment_code)}</span>}
              </li>
            );
          })}
        </ol>
      </div>
    </>
  );
}
