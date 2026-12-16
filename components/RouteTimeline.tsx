import type { Route, RunResult } from '@/lib/types';

/** Stop list for one vehicle with "spare after buffer" bars (deadline − handover − buffer). */
export function RouteTimeline({ route, run, scale = 240 }: { route: Route; run: RunResult; scale?: number }) {
  const byReq = Object.fromEntries(run.shipments.map((s) => [s.request_id, s]));
  return (
    <table className="tbl">
      <thead><tr><th scope="col">#</th><th scope="col">Arrive</th><th scope="col">Stop</th><th scope="col" className="r">Load after</th><th scope="col">Spare after buffer</th></tr></thead>
      <tbody>
        {route.stops.map((st) => {
          const drops = st.actions.filter((a) => a.action === 'DELIVERY').map((a) => byReq[a.request_id]).filter(Boolean);
          return (
            <tr key={st.seq}>
              <td className="mono">{st.seq}</td>
              <td className="mono">T+{Math.round(st.arrival_min)}</td>
              <th scope="row" className="!font-normal"><span className="mono">{st.code}</span> · {st.stop_type}
                <div className="text-[12px] text-muted">{st.label}{st.actions.length > 0 && ` · ${st.actions.map((a) => `${a.action === 'PICKUP' ? '+' : '−'}${a.quantity_kg.toFixed(1)} kg ${a.shipment_code}`).join(', ')}`}</div></th>
              <td className="mono r">{st.load_on_departure_kg.toFixed(1)}</td>
              <td className="min-w-[150px]">
                {drops.map((s) => {
                  const spare = s.spare_after_buffer_min ?? 0;
                  return (
                    <div key={s.code} className="flex items-center gap-2" title={`${s.code}: ${spare.toFixed(0)} min spare`}>
                      <div className="h-2.5 bg-well flex-1"><div className="h-2.5" style={{ width: `${Math.min(100, (Math.max(0, spare) / scale) * 100)}%`, background: spare < 30 ? '#E8590C' : '#0F766E' }} /></div>
                      <span className="mono text-[12px] w-14 text-right">{spare.toFixed(0)} min</span>
                    </div>
                  );
                })}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
