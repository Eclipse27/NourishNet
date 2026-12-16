'use client';
import { useCallback, useEffect, useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { PageTitle, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';

export default function Fleet() {
  const { session } = useRun();
  const [vans, setVans] = useState<any[]>([]);
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null);
  const [form, setForm] = useState({ id: '', name: '', capacity_kg: 250, max_shift_hours: 8 });
  const load = useCallback(() => { api('/vehicles').then(setVans).catch((e) => setMsg({ ok: false, t: e.message })); }, []);
  useEffect(() => { if (session.mode === 'live') load(); }, [load, session.mode]);
  if (session.mode !== 'live') return (<><PageTitle kicker="OPERATIONS" title="Fleet" /><p>Sign in with a staff account to manage vans.</p></>);
  const act = async (fn: () => Promise<any>, ok: string) => { setMsg(null); try { await fn(); setMsg({ ok: true, t: ok }); load(); } catch (e) { setMsg({ ok: false, t: (e as Error).message }); } };
  return (
    <>
      <PageTitle kicker="OPERATIONS" title="Fleet">Vans available to the router. Capacity and shift length are hard limits in every pipeline run.</PageTitle>
      {msg && <p role="status" className={`tag ${msg.ok ? 'tag-safe' : 'tag-urgent'} !whitespace-normal mb-4`}>{msg.t}</p>}
      <section className="bg-white border border-rule overflow-x-auto">
        <table className="tbl min-w-[640px]">
          <thead><tr><th scope="col">Van</th><th scope="col">Name</th><th scope="col">Capacity kg</th><th scope="col">Shift h</th><th scope="col">Status</th><th scope="col"><span className="sr-only">Actions</span></th></tr></thead>
          <tbody>{vans.map((v) => (
            <tr key={v.id}><th scope="row" className="mono">{v.code}</th><td>{v.name}</td>
              <td><label className="sr-only" htmlFor={`cap-${v.id}`}>Capacity of {v.code}</label><input id={`cap-${v.id}`} type="number" min={1} defaultValue={v.capacity_kg} className="border border-[#9AA0A6] px-2 py-1 w-24 mono"
                onBlur={(e) => Number(e.target.value) !== v.capacity_kg && act(() => api(`/vehicles/${v.id}`, { method: 'PATCH', body: JSON.stringify({ capacity_kg: Number(e.target.value) }) }), `${v.code} capacity saved.`)} /></td>
              <td><label className="sr-only" htmlFor={`sh-${v.id}`}>Shift of {v.code}</label><input id={`sh-${v.id}`} type="number" min={1} max={24} step={0.5} defaultValue={v.max_shift_hours} className="border border-[#9AA0A6] px-2 py-1 w-20 mono"
                onBlur={(e) => Number(e.target.value) !== v.max_shift_hours && act(() => api(`/vehicles/${v.id}`, { method: 'PATCH', body: JSON.stringify({ max_shift_hours: Number(e.target.value) }) }), `${v.code} shift saved.`)} /></td>
              <td><StatusTag s={v.is_active ? 'ACTIVE' : 'DISABLED'} /></td>
              <td><button className="underline text-[13px]" onClick={() => act(() => api(`/vehicles/${v.id}`, { method: 'PATCH', body: JSON.stringify({ is_active: !v.is_active }) }), `${v.code} ${v.is_active ? 'taken out of service' : 'back in service'}.`)}>{v.is_active ? 'Take out of service' : 'Return to service'}</button></td></tr>
          ))}</tbody>
        </table>
      </section>
      <form className="bg-white border border-rule p-5 mt-5 grid sm:grid-cols-2 lg:grid-cols-5 gap-3 items-end"
        onSubmit={(e) => { e.preventDefault(); act(() => api('/vehicles', { method: 'POST', body: JSON.stringify({ ...form, id: form.id.toUpperCase(), code: form.id.toUpperCase() }) }), `Van ${form.id.toUpperCase()} added.`); }}>
        <div className="field"><label htmlFor="v-id">Van id</label><input id="v-id" required pattern="[A-Za-z0-9_\-]+" value={form.id} onChange={(e) => setForm({ ...form, id: e.target.value })} placeholder="V05" /></div>
        <div className="field"><label htmlFor="v-name">Name</label><input id="v-name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
        <div className="field"><label htmlFor="v-cap">Capacity kg</label><input id="v-cap" type="number" min={1} value={form.capacity_kg} onChange={(e) => setForm({ ...form, capacity_kg: Number(e.target.value) })} /></div>
        <div className="field"><label htmlFor="v-sh">Shift hours</label><input id="v-sh" type="number" min={1} max={24} step={0.5} value={form.max_shift_hours} onChange={(e) => setForm({ ...form, max_shift_hours: Number(e.target.value) })} /></div>
        <button className="btn btn-ink">Add van</button>
      </form>
    </>
  );
}
