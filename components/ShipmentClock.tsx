import type { Lot, RunShipment } from '@/lib/types';

/** Fig. 1 — one real shipment from a recorded run on the clock (relative minutes). */
export function ShipmentClock({ s, lot, buffer = 60 }: { s: RunShipment; lot?: Lot; buffer?: number }) {
  const prepared = -Math.round((lot?.prepared_hours_ago ?? 0) * 60);
  const deadline = Math.round(s.shelf_life_hours * 60);
  const pickup = Math.round(s.pickup_min ?? 0);
  const drop = Math.round(s.delivery_min ?? 0);
  const handover = drop + 15; // service time, src/routing/perishability.py
  const lo = Math.min(prepared, 0) - 10, hi = deadline + 10;
  const x = (m: number) => `${((m - lo) / (hi - lo)) * 100}%`;
  const w = (a: number, b: number) => `${((b - a) / (hi - lo)) * 100}%`;
  const spare = s.spare_after_buffer_min ?? 0;
  const ticks = [0, 60, 120, 180, 240, 300, 360, 420].filter((t) => t <= hi);
  return (
    <div className="bg-white border border-ink px-6 pt-5 pb-6">
      <div className="mono flex justify-between gap-3 text-[12px] text-muted flex-wrap">
        <span>SHIPMENT {s.code} · {s.category_label.toUpperCase()} · {s.quantity_kg.toFixed(2)} KG · {s.donor_code}→{s.ngo_code}</span>
        <span>SHELF LIFE {s.shelf_life_hours.toFixed(2)} H · RF MODEL</span>
      </div>
      <div className="relative h-[176px] mt-6" role="img"
        aria-label={`Prepared ${-prepared} minutes before dispatch, picked up at T+${pickup}, delivered at T+${drop}, safe until T+${deadline}; ${spare.toFixed(0)} minutes spare after the ${buffer}-minute buffer.`}>
        <div className="absolute left-0 right-0 top-[74px] h-px bg-ink" />
        <div className="absolute top-[62px] h-6 bg-[#D6EBE8]" style={{ left: x(prepared), width: w(prepared, deadline) }} />
        <div className="absolute top-[62px] h-6" style={{ left: x(deadline - buffer), width: w(deadline - buffer, deadline), background: 'repeating-linear-gradient(135deg,#E8590C 0 2px,#FDE5D6 2px 7px)' }} />
        <div className="absolute top-[52px] w-0.5 h-11 bg-ink" style={{ left: x(prepared) }} />
        <div className="mono absolute top-[14px] text-[12px] leading-tight" style={{ left: x(prepared) }}>prepared<br />T{prepared}</div>
        <div className="absolute top-[67px] w-3.5 h-3.5 bg-ink -translate-x-1/2" style={{ left: x(pickup) }} />
        <div className="mono absolute top-[100px] text-[12px] leading-tight -translate-x-1/2 text-center" style={{ left: x(pickup) }}>pickup<br />T+{pickup}</div>
        <div className="absolute top-[66px] w-4 h-4 rounded-full bg-safe -translate-x-1/2" style={{ left: x(handover) }} />
        <div className="mono absolute top-[100px] text-[12px] leading-tight -translate-x-1/2 text-center" style={{ left: x(handover) }}>handover<br />T+{handover}</div>
        <div className="absolute top-[40px] h-2.5 border border-urgent border-b-0" style={{ left: x(handover), width: w(handover, deadline - buffer) }} />
        <div className="mono absolute top-[14px] text-[12px] text-urgenttext -translate-x-1/2" style={{ left: x((handover + deadline - buffer) / 2) }}>{spare.toFixed(0)} min spare</div>
        <div className="mono absolute top-[100px] text-[12px] leading-tight text-urgenttext" style={{ left: x(deadline - buffer) }}>{buffer}-min<br />buffer</div>
        <div className="mono absolute right-0 top-[14px] text-[12px] text-right leading-tight">safe until<br />T+{deadline}</div>
        <div className="mono absolute left-0 right-0 top-[150px] text-[11px] text-faint">
          {ticks.map((t) => <span key={t} className="absolute -translate-x-1/2" style={{ left: x(t) }}>T+{t}</span>)}
        </div>
      </div>
    </div>
  );
}
