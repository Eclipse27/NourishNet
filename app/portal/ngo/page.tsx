'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { CHENNAI_NODES } from '@/lib/chennai-data';

interface DeliveryRecord {
  shipmentId: string;
  donorName: string;
  category: string;
  massKg: number;
  driverName: string;
  vehicleCode: string;
  eta: string;
  status: 'PENDING_DELIVERY' | 'CONFIRMED_RECEIVED';
}

export default function NGOPartnerPortal() {
  const ngoNode = CHENNAI_NODES.REC_03; // Udavum Karangal Community Service Center

  const [dailyDemand, setDailyDemand] = useState(110);
  const [currentInv, setCurrentInv] = useState(45);
  const [saveNotice, setSaveNotice] = useState<string | null>(null);

  const [deliveries, setDeliveries] = useState<DeliveryRecord[]>([
    {
      shipmentId: 'SHP-S1-04',
      donorName: CHENNAI_NODES.DON_04.name,
      category: 'Bakery & Bread',
      massKg: 70.0,
      driverName: 'Karthik Raja',
      vehicleCode: 'Tata Ace 02',
      eta: '10 Mins (En Route)',
      status: 'PENDING_DELIVERY',
    },
    {
      shipmentId: 'SHP-S1-01B',
      donorName: CHENNAI_NODES.DON_01.name,
      category: 'Cooked Meals (Rice & Sambar)',
      massKg: 40.0,
      driverName: 'Muthu Kumar',
      vehicleCode: 'Tata Ace 01',
      eta: 'Completed 12:45 PM',
      status: 'CONFIRMED_RECEIVED',
    },
  ]);

  const handleConfirmReceipt = (shipmentId: string) => {
    setDeliveries(
      deliveries.map((d) =>
        d.shipmentId === shipmentId ? { ...d, status: 'CONFIRMED_RECEIVED', eta: 'Verified Just Now' } : d
      )
    );
    setSaveNotice(`Receipt confirmed for ${shipmentId}! Digital custody updated.`);
    setTimeout(() => setSaveNotice(null), 4000);
  };

  const handleUpdateRequisition = (e: React.FormEvent) => {
    e.preventDefault();
    setSaveNotice('Daily food requisition updated! PAPS 2.0 solver notified.');
    setTimeout(() => setSaveNotice(null), 4000);
  };

  const columns: ColumnDef<DeliveryRecord>[] = [
    { key: 'shipmentId', header: 'Manifest ID', width: 'w-28', render: (r) => <span className="font-mono text-primary font-bold">{r.shipmentId}</span> },
    { key: 'donorName', header: 'Donor Source', render: (r) => <span className="font-semibold text-on-surface">{r.donorName}</span> },
    { key: 'category', header: 'Food Category' },
    { key: 'massKg', header: 'Weight', align: 'right', render: (r) => <span className="font-mono font-bold text-[#58B887]">{r.massKg.toFixed(0)} kg</span> },
    { key: 'driverName', header: 'Transit Assigned', render: (r) => <span className="text-outline text-xs">{r.driverName} ({r.vehicleCode})</span> },
    { key: 'eta', header: 'Transit ETA', render: (r) => <span className="font-mono text-xs text-on-surface font-semibold">{r.eta}</span> },
    {
      key: 'status',
      header: 'Receipt Action',
      align: 'center',
      render: (r) =>
        r.status === 'CONFIRMED_RECEIVED' ? (
          <StatusBadge status="VERIFIED RECEIVED" variant="nominal" />
        ) : (
          <button
            onClick={() => handleConfirmReceipt(r.shipmentId)}
            className="h-7 px-3 bg-primary-container hover:bg-inverse-primary text-white font-display text-[11px] uppercase font-bold rounded shadow-sm"
          >
            Confirm Receipt
          </button>
        ),
    },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              NGO Partner Receiving Portal
            </h1>
            <StatusBadge status="PRIORITY 2.0x" variant="nominal" />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              SHELTER NODE: REC_03
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Logged in as <strong className="text-on-surface">Kavitha Sundaram</strong> — {ngoNode.name} (Tambaram Zone).
          </p>
        </div>

        <div className="font-mono text-xs text-[#58B887]">
          PAPS 2.0 Status: Verified Active Receiver
        </div>
      </div>

      {saveNotice && (
        <div className="p-3 bg-[#218A45]/20 border border-[#218A45] rounded text-xs font-mono text-[#58B887] animate-pulse">
          {saveNotice}
        </div>
      )}

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Today's Total Allocated" value="110" unit="kg" subtext="100% daily demand met" icon="local_mall" highlight />
        <MetricTile label="Storage Capacity" value={`${currentInv} / ${ngoNode.capacity_kg}`} unit="kg" subtext="20.4% current utilization" icon="warehouse" />
        <MetricTile label="Starvation Rounds" value="0" subtext="Consecutive unfulfilled days" icon="shield_with_heart" trend="PROTECTED" trendType="positive" />
        <MetricTile label="Vulnerability Priority" value="2.0x" subtext="Top-tier community weight" icon="star" />
      </div>

      {/* Requisition Update & Incoming Deliveries Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Requisition Form (4 Columns) */}
        <div className="lg:col-span-4 p-4 rounded bg-surface-container border border-surface-variant space-y-4">
          <div className="pb-2 border-b border-surface-variant">
            <h2 className="font-display text-sm font-bold uppercase text-on-surface">
              Daily Requisition Management
            </h2>
            <p className="font-mono text-[11px] text-outline mt-0.5">
              Update demand thresholds for tomorrow&apos;s solver.
            </p>
          </div>

          <form onSubmit={handleUpdateRequisition} className="space-y-3 font-mono text-xs">
            <div>
              <label className="text-outline uppercase text-[10px] block mb-1">Daily Beneficiary Demand (kg)</label>
              <input
                type="number"
                value={dailyDemand}
                onChange={(e) => setDailyDemand(Number(e.target.value))}
                className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
              />
            </div>

            <div>
              <label className="text-outline uppercase text-[10px] block mb-1">Current Stored Inventory (kg)</label>
              <input
                type="number"
                value={currentInv}
                onChange={(e) => setCurrentInv(Number(e.target.value))}
                className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
              />
            </div>

            <div className="p-2.5 rounded bg-surface-container-low border border-surface-variant text-[11px] text-outline space-y-1">
              <span className="text-on-surface font-semibold block">Accepted Food Types:</span>
              <span>Cooked Meals, Fresh Produce, Bakery, Packaged</span>
            </div>

            <button
              type="submit"
              className="w-full h-9 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded shadow-[0_0_12px_rgba(227,38,54,0.4)] transition-all"
            >
              Update Shelter Profile
            </button>
          </form>
        </div>

        {/* Incoming Deliveries Table (8 Columns) */}
        <div className="lg:col-span-8">
          <TelemetryTable
            title="Incoming Transshipments & Delivery Receipts"
            subtitle="Verify shipment arrival and log digital signature for custody transfer."
            columns={columns}
            data={deliveries}
            keyField="shipmentId"
          />
        </div>
      </div>
    </div>
  );
}

