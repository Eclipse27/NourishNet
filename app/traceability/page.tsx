'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { QRShipmentManifest } from '@/lib/types';
import { CHENNAI_NODES } from '@/lib/chennai-data';

export default function QRTraceability() {
  const manifests: QRShipmentManifest[] = [
    {
      shipmentId: 'SHP-S1-01',
      donorId: 'DON_01',
      donorName: CHENNAI_NODES.DON_01.name,
      ngoId: 'REC_07',
      ngoName: CHENNAI_NODES.REC_07.name,
      category: 'Cooked Meals (Vegetarian Rice & Sambar)',
      massKg: 60.0,
      prepTime: '11:30 AM (2.5h ago)',
      safeExpiry: '04:00 PM (4.5h window)',
      currentStatus: 'DELIVERED',
      timeline: [
        { eventId: 'EVT-01', timestamp: '11:45 AM', action: 'INTAKE_REGISTERED', actorName: 'Ravi Chandran', actorRole: 'Donor Kitchen Lead', location: 'SRM Tech Park Food Court', notes: 'Food temperature verified at 68°C. Sealed in Container #04', hashSignature: 'sha256:7f8a9e21...04c8' },
        { eventId: 'EVT-02', timestamp: '12:15 PM', action: 'PICKUP_VERIFIED', actorName: 'Muthu Kumar', actorRole: 'Driver / Volunteer (Tata Ace 01)', location: 'SRM Tech Park Bay 2', notes: 'Vehicle bay inspection nominal. Tamper tape verified.', hashSignature: 'sha256:3d21b4a9...89b1' },
        { eventId: 'EVT-03', timestamp: '12:45 PM', action: 'TRANSIT_CHECKPOINT', actorName: 'PA-VRP Telemetry', actorRole: 'Automated GPS Beacon', location: 'GST Road Corridor km 42', notes: 'Transit speed 28 km/h. Perishability buffer nominal (+3.8h).', hashSignature: 'sha256:91bc782e...11a2' },
        { eventId: 'EVT-04', timestamp: '01:10 PM', action: 'HANDOVER_COMPLETED', actorName: 'S. Ramanathan', actorRole: 'NGO Receiving Officer', location: 'Kattankulathur Village Relief Society', notes: 'Zero spoilage. Delivered safely within 1.6h of intake.', hashSignature: 'sha256:4a7e90c1...ef34' }
      ]
    },
    {
      shipmentId: 'SHP-S1-02',
      donorId: 'DON_02',
      donorName: CHENNAI_NODES.DON_02.name,
      ngoId: 'REC_02',
      ngoName: CHENNAI_NODES.REC_02.name,
      category: 'Cooked Meals (Chapati & Dal)',
      massKg: 50.0,
      prepTime: '12:00 PM (2.0h ago)',
      safeExpiry: '04:30 PM (4.5h window)',
      currentStatus: 'IN_TRANSIT',
      timeline: [
        { eventId: 'EVT-05', timestamp: '12:15 PM', action: 'INTAKE_REGISTERED', actorName: 'Campus Dining Team', actorRole: 'Donor Staff', location: 'SRM Java Green', notes: 'Hot packed in double-wall containers', hashSignature: 'sha256:88fa2b10...32a1' },
        { eventId: 'EVT-06', timestamp: '12:50 PM', action: 'PICKUP_VERIFIED', actorName: 'Muthu Kumar', actorRole: 'Driver / Volunteer (Tata Ace 01)', location: 'SRM Java Green', notes: 'Loaded into Tata Ace 01 bay. Transit initiated.', hashSignature: 'sha256:2910c71a...58b2' }
      ]
    }
  ];

  const [activeShipment, setActiveShipment] = useState<QRShipmentManifest>(manifests[0]);

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              QR Traceability &amp; Digital Custody Protocol
            </h1>
            <StatusBadge status="PHASE E PREVIEW" variant="critical" />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              IMMUTABLE CHAIN-OF-CUSTODY
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Cryptographic custody transfer trail tracking consignment provenance, pickup verification, temperature logs, and delivery handover.
          </p>
        </div>

        {/* Phase E / Phase F Disclosure Badge */}
        <div className="p-2.5 rounded bg-surface-container border border-surface-variant max-w-sm">
          <span className="font-mono text-[10px] text-primary font-bold uppercase block">// Engineering Notice</span>
          <p className="font-mono text-[10px] text-outline leading-tight mt-0.5">
            QR verification interface established in Phase E. Cryptographic QR generation and camera scanning engines scheduled for Phase F.
          </p>
        </div>
      </div>

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Tracked Consignments" value="2" unit="active" subtext="End-to-end audit trail" icon="qr_code_scanner" />
        <MetricTile label="Custody Checkpoints" value="6" unit="events" subtext="Logged with SHA-256 hashes" icon="verified_user" highlight />
        <MetricTile label="Mean Delivery Latency" value="1.6h" subtext="From donor to shelter" icon="speed" />
        <MetricTile label="Verification Rate" value="100%" subtext="Modelled safe handovers" icon="fact_check" trend="ZERO LOSS" trendType="positive" />
      </div>

      {/* Main Grid: QR Manifest Preview + Timeline */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: QR Card Preview (4 Columns) */}
        <div className="lg:col-span-4 p-5 rounded bg-surface-container border border-surface-variant space-y-4 flex flex-col items-center text-center">
          <div className="w-full flex items-center justify-between pb-2 border-b border-surface-variant">
            <span className="font-mono text-xs font-bold text-primary">{activeShipment.shipmentId}</span>
            <StatusBadge status={activeShipment.currentStatus} variant={activeShipment.currentStatus === 'DELIVERED' ? 'nominal' : 'warning'} />
          </div>

          {/* Stylized QR Code SVG */}
          <div className="p-4 bg-white rounded-lg shadow-2xl flex flex-col items-center justify-center">
            <svg viewBox="0 0 160 160" width="160" height="160" className="shape-rendering-crispEdges">
              {/* Corner position markers */}
              <rect x="10" y="10" width="40" height="40" fill="#0c0e12" />
              <rect x="18" y="18" width="24" height="24" fill="#ffffff" />
              <rect x="24" y="24" width="12" height="12" fill="#e32636" />

              <rect x="110" y="10" width="40" height="40" fill="#0c0e12" />
              <rect x="118" y="18" width="24" height="24" fill="#ffffff" />
              <rect x="124" y="24" width="12" height="12" fill="#e32636" />

              <rect x="10" y="110" width="40" height="40" fill="#0c0e12" />
              <rect x="18" y="118" width="24" height="24" fill="#ffffff" />
              <rect x="24" y="124" width="12" height="12" fill="#e32636" />

              {/* Data bit simulation */}
              <rect x="60" y="20" width="8" height="8" fill="#0c0e12" />
              <rect x="76" y="20" width="16" height="8" fill="#0c0e12" />
              <rect x="60" y="36" width="16" height="8" fill="#0c0e12" />
              <rect x="84" y="36" width="8" height="8" fill="#0c0e12" />

              <rect x="20" y="60" width="8" height="16" fill="#0c0e12" />
              <rect x="36" y="60" width="16" height="8" fill="#0c0e12" />
              <rect x="60" y="60" width="32" height="32" fill="#0c0e12" />
              <rect x="68" y="68" width="16" height="16" fill="#e32636" />

              <rect x="100" y="60" width="16" height="8" fill="#0c0e12" />
              <rect x="124" y="60" width="8" height="16" fill="#0c0e12" />
              <rect x="100" y="76" width="8" height="16" fill="#0c0e12" />
              <rect x="116" y="76" width="16" height="8" fill="#0c0e12" />

              <rect x="60" y="100" width="16" height="8" fill="#0c0e12" />
              <rect x="84" y="100" width="8" height="16" fill="#0c0e12" />
              <rect x="60" y="116" width="8" height="16" fill="#0c0e12" />
              <rect x="76" y="124" width="16" height="8" fill="#0c0e12" />
              <rect x="100" y="116" width="24" height="8" fill="#0c0e12" />
              <rect x="132" y="124" width="8" height="16" fill="#0c0e12" />
            </svg>
            <span className="font-mono text-[9px] text-black font-bold uppercase tracking-widest mt-2">
              NOURISHNET // VERIFY TOKEN
            </span>
          </div>

          <div className="w-full text-left font-mono text-xs space-y-1.5 pt-2">
            <div>
              <span className="text-outline text-[10px] uppercase block">Consignment Payload</span>
              <span className="text-on-surface font-bold">{activeShipment.category} ({activeShipment.massKg} kg)</span>
            </div>
            <div>
              <span className="text-outline text-[10px] uppercase block">Origin Donor</span>
              <span className="text-on-surface">{activeShipment.donorName}</span>
            </div>
            <div>
              <span className="text-outline text-[10px] uppercase block">Destination Recipient</span>
              <span className="text-[#58B887] font-semibold">{activeShipment.ngoName}</span>
            </div>
          </div>

          {/* Shipment Switcher */}
          <div className="w-full pt-3 border-t border-surface-variant flex gap-2">
            {manifests.map((m) => (
              <button
                key={m.shipmentId}
                onClick={() => setActiveShipment(m)}
                className={`flex-1 py-1.5 rounded text-xs font-mono font-bold transition-colors ${
                  activeShipment.shipmentId === m.shipmentId
                    ? 'bg-primary-container text-white'
                    : 'bg-surface-container-low text-outline hover:text-white'
                }`}
              >
                {m.shipmentId}
              </button>
            ))}
          </div>
        </div>

        {/* Right: Custody Event Timeline (8 Columns) */}
        <div className="lg:col-span-8 p-5 rounded bg-surface-container border border-surface-variant space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
            <h2 className="font-display text-sm uppercase font-bold text-on-surface">
              Chain-of-Custody Digital Event Timeline
            </h2>
            <span className="font-mono text-xs text-outline">{activeShipment.timeline.length} Confirmed Milestones</span>
          </div>

          <div className="relative pl-6 space-y-6 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-surface-variant">
            {activeShipment.timeline.map((evt, idx) => (
              <div key={evt.eventId} className="relative group">
                {/* Timeline Node Icon */}
                <div className="absolute -left-6 top-1 w-4 h-4 rounded-full bg-surface-container-lowest border-2 border-primary-container flex items-center justify-center shadow-md">
                  <div className="w-1.5 h-1.5 rounded-full bg-primary-container" />
                </div>

                <div className="p-3.5 rounded bg-surface-container-low border border-surface-variant space-y-1.5 font-mono text-xs">
                  <div className="flex items-center justify-between flex-wrap gap-2">
                    <span className="font-bold text-primary">{evt.action.replace(/_/g, ' ')}</span>
                    <span className="text-outline">{evt.timestamp}</span>
                  </div>

                  <div className="text-on-surface font-semibold text-xs">
                    {evt.actorName} ({evt.actorRole})
                  </div>

                  <div className="text-outline text-[11px]">
                    Location: {evt.location}
                  </div>

                  <div className="text-[11px] text-on-surface-variant bg-surface-container px-2 py-1 rounded border border-surface-variant/40">
                    {evt.notes}
                  </div>

                  <div className="text-[10px] text-outline truncate pt-1">
                    Hash Signature: <span className="text-[#58B887]">{evt.hashSignature}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

