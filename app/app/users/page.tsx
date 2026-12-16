'use client';
import { useCallback, useEffect, useState } from 'react';
import { useRun } from '@/components/RunProvider';
import { PageTitle, StatusTag } from '@/components/ui';
import { api } from '@/lib/client';

type U = { id: number; email: string; name: string; role: string; status: string; is_active: boolean; phone?: string | null;
  site_name?: string | null; site_zone?: string | null; donor_id?: string | null; ngo_id?: string | null; vehicle_id?: string | null;
  created_at: string; last_login_at?: string | null; review_note?: string | null };

export default function Users() {
  const { session } = useRun();
  const isAdmin = session.role === 'admin';
  const [users, setUsers] = useState<U[]>([]);
  const [vehicles, setVehicles] = useState<any[]>([]);
  const [donors, setDonors] = useState<any[]>([]);
  const [ngos, setNgos] = useState<any[]>([]);
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null);
  const [temp, setTemp] = useState<{ email: string; pw: string } | null>(null);
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [form, setForm] = useState({ email: '', name: '', role: 'driver', phone: '', vehicle_id: '', donor_id: '', ngo_id: '' });

  const load = useCallback(() => {
    api<U[]>('/users').then(setUsers).catch((e) => setMsg({ ok: false, t: e.message }));
    api('/vehicles').then(setVehicles).catch(() => {});
    api('/donors').then(setDonors).catch(() => {});
    api('/ngos').then(setNgos).catch(() => {});
  }, []);
  useEffect(() => { if (session.mode === 'live') load(); }, [load, session.mode]);

  if (session.mode !== 'live') return (<><PageTitle kicker="ADMINISTRATION" title="Users" /><p>Sign in with a staff account to manage users.</p></>);

  const act = async (fn: () => Promise<any>, ok: string) => {
    setMsg(null);
    try { await fn(); setMsg({ ok: true, t: ok }); load(); } catch (e) { setMsg({ ok: false, t: (e as Error).message }); }
  };
  const review = (u: U, decision: 'approve' | 'reject') => act(() => api(`/users/${u.id}/${decision}`, { method: 'POST', body: JSON.stringify({ note: notes[u.id] || null }) }),
    `${u.email} ${decision === 'approve' ? 'approved: they can sign in now' : 'rejected'}.`);
  const create = async (e: React.FormEvent) => {
    e.preventDefault(); setMsg(null); setTemp(null);
    const body: Record<string, unknown> = { email: form.email, name: form.name, role: form.role, phone: form.phone || null };
    if (form.role === 'driver') body.vehicle_id = form.vehicle_id;
    if (form.role === 'donor') body.donor_id = form.donor_id;
    if (form.role === 'ngo') body.ngo_id = form.ngo_id;
    try {
      const r = await api('/users', { method: 'POST', body: JSON.stringify(body) });
      setTemp({ email: r.user.email, pw: r.temporary_password });
      setForm({ ...form, email: '', name: '', phone: '' }); load();
    } catch (x) { setMsg({ ok: false, t: (x as Error).message }); }
  };
  const reset = async (u: U) => {
    try { const r = await api(`/users/${u.id}/reset-password`, { method: 'POST' }); setTemp({ email: u.email, pw: r.temporary_password }); } catch (x) { setMsg({ ok: false, t: (x as Error).message }); }
  };
  const pending = users.filter((u) => u.status === 'pending');
  const others = users.filter((u) => u.status !== 'pending');

  return (
    <>
      <PageTitle kicker="ADMINISTRATION" title="Users">Approve new donor kitchens and NGOs{isAdmin ? ', add staff and drivers, reset passwords and deactivate accounts' : ''}.</PageTitle>
      {msg && <p role="status" className={`tag ${msg.ok ? 'tag-safe' : 'tag-urgent'} !whitespace-normal mb-4`}>{msg.t}</p>}
      {temp && (
        <div className="bg-urgentbg border border-[#F3D4BF] p-4 mb-5" role="alert">
          <div className="font-semibold">Temporary password for {temp.email}</div>
          <div className="mono text-xl mt-1 select-all">{temp.pw}</div>
          <p className="text-[13px] mt-1">Shown only once. Share it privately; they must choose their own password at first sign-in.</p>
          <button className="underline text-[13px] mt-1" onClick={() => setTemp(null)}>Done</button>
        </div>
      )}
      <section className="bg-white border border-ink p-5">
        <h2 className="font-semibold">Waiting for approval ({pending.length})</h2>
        {pending.length === 0 ? <p className="cap mt-2">No pending registrations.</p> : (
          <ul className="mt-2">{pending.map((u) => (
            <li key={u.id} className="py-3 border-b border-rule2 grid md:grid-cols-[minmax(0,1.3fr)_minmax(0,1fr)_auto] gap-3 items-start">
              <div><div className="font-semibold">{u.site_name} <span className="tag tag-base ml-1">{u.role === 'ngo' ? 'NGO' : 'DONOR KITCHEN'}</span></div>
                <div className="text-[14px] text-ink2">{u.name} · {u.email}{u.phone ? ` · ${u.phone}` : ''}</div>
                <div className="cap">{u.site_zone || 'no area given'} · registered {new Date(u.created_at).toLocaleString()}</div></div>
              <div className="field"><label htmlFor={`note-${u.id}`}>Note (optional)</label><input id={`note-${u.id}`} value={notes[u.id] || ''} onChange={(e) => setNotes({ ...notes, [u.id]: e.target.value })} placeholder="e.g. verified by phone" /></div>
              <div className="flex gap-2 md:pt-5"><button className="btn btn-safe" onClick={() => review(u, 'approve')}>Approve</button><button className="btn btn-line" onClick={() => review(u, 'reject')}>Reject</button></div>
            </li>
          ))}</ul>
        )}
      </section>
      {isAdmin && (
        <section className="bg-white border border-rule p-5 mt-5">
          <h2 className="font-semibold">Add an account</h2>
          <form onSubmit={create} className="grid sm:grid-cols-2 lg:grid-cols-6 gap-3 items-end mt-3">
            <div className="field"><label htmlFor="u-role">Role</label><select id="u-role" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
              <option value="driver">Driver</option><option value="dispatcher">Dispatcher</option><option value="admin">Administrator</option><option value="donor">Donor (existing site)</option><option value="ngo">NGO (existing site)</option></select></div>
            <div className="field"><label htmlFor="u-name">Name</label><input id="u-name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div className="field lg:col-span-2"><label htmlFor="u-email">Email</label><input id="u-email" type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
            {form.role === 'driver' && <div className="field"><label htmlFor="u-veh">Van</label><select id="u-veh" required value={form.vehicle_id} onChange={(e) => setForm({ ...form, vehicle_id: e.target.value })}><option value="">Choose…</option>{vehicles.filter((v) => v.is_active).map((v) => <option key={v.id} value={v.id}>{v.code} · {v.name}</option>)}</select></div>}
            {form.role === 'donor' && <div className="field"><label htmlFor="u-don">Donor site</label><select id="u-don" required value={form.donor_id} onChange={(e) => setForm({ ...form, donor_id: e.target.value })}><option value="">Choose…</option>{donors.map((d) => <option key={d.id} value={d.id}>{d.code} · {d.name}</option>)}</select></div>}
            {form.role === 'ngo' && <div className="field"><label htmlFor="u-ngo">NGO</label><select id="u-ngo" required value={form.ngo_id} onChange={(e) => setForm({ ...form, ngo_id: e.target.value })}><option value="">Choose…</option>{ngos.map((n) => <option key={n.id} value={n.id}>{n.code} · {n.name}</option>)}</select></div>}
            <button className="btn btn-ink">Create</button>
          </form>
        </section>
      )}
      <section className="bg-white border border-rule mt-5 overflow-x-auto">
        <table className="tbl min-w-[820px]">
          <thead><tr><th scope="col">User</th><th scope="col">Role</th><th scope="col">Linked to</th><th scope="col">Status</th><th scope="col">Last sign-in</th><th scope="col"><span className="sr-only">Actions</span></th></tr></thead>
          <tbody>{others.map((u) => (
            <tr key={u.id}>
              <th scope="row" className="!font-normal"><span className="font-semibold">{u.name}</span><div className="text-[13px] text-muted">{u.email}</div></th>
              <td>{u.role}</td><td className="text-[13px]">{u.site_name || u.vehicle_id || '—'}</td>
              <td><StatusTag s={!u.is_active ? 'DISABLED' : u.status.toUpperCase()} /></td>
              <td className="mono text-[12px]">{u.last_login_at ? new Date(u.last_login_at).toLocaleString() : 'never'}</td>
              <td className="whitespace-nowrap">{isAdmin && u.status === 'active' && <>
                <button className="underline text-[13px] mr-3" onClick={() => reset(u)}>Reset password</button>
                <button className="underline text-[13px]" onClick={() => act(() => api(`/users/${u.id}`, { method: 'PATCH', body: JSON.stringify({ is_active: !u.is_active }) }), `${u.email} ${u.is_active ? 'deactivated' : 'reactivated'}.`)}>{u.is_active ? 'Deactivate' : 'Reactivate'}</button>
              </>}</td>
            </tr>
          ))}</tbody>
        </table>
      </section>
    </>
  );
}
