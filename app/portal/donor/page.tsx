'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { DonorItem } from '@/lib/types';
import { CHENNAI_NODES } from '@/lib/chennai-data';

export default function DonorPortal() {
  const donorNode = CHENNAI_NODES.DON_01; // SRM Tech Park Food Court

  const [activeDonations, setActiveDonations] = useState<DonorItem[]>([
    {
      donor_id: 'DON-01-A',
      name: donorNode.name,
      lat: donorNode.lat,
      lon: donorNode.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Vegetarian',
      quantity_kg: 60.0,
      preparation_time_hours_ago: 1.0,
      ambient_temp_c: 30.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.5,
      requires_cold_chain: false,
      status: 'Assigned',
      createdAt: '11:45 AM Today',
    },
    {
      donor_id: 'DON-01-B',
      name: donorNode.name,
      lat: donorNode.lat,
      lon: donorNode.lon,
      food_category: 'Bakery_Pastry',
      dietary_type: 'Vegetarian',
      quantity_kg: 25.0,
      preparation_time_hours_ago: 2.5,
      ambient_temp_c: 29.0,
      storage_type: 'Ambient Storage',
      reported_shelf_life_hours: 12.0,
      requires_cold_chain: false,
      status: 'Available',
      createdAt: '10:00 AM Today',
    },
  ]);

  const [quickQty, setQuickQty] = useState('');
  const [quickCat, setQuickCat] = useState<'Cooked_Meals' | 'Bakery_Pastry' | 'Fresh_Produce'>('Cooked_Meals');
  const [successNotice, setSuccessNotice] = useState<string | null>(null);

  const handleQuickRegister = (e: React.FormEvent) => {
    e.preventDefault();
    const qty = parseFloat(quickQty);
    if (isNaN(qty) || qty <= 0) return;

    const newBatch: DonorItem = {
      donor_id: `DON-01-${Date.now().toString().slice(-3)}`,
      name: donorNode.name,
      lat: donorNode.lat,
      lon: donorNode.lon,
      food_category: quickCat,
      dietary_type: 'Vegetarian',
      quantity_kg: qty,
      preparation_time_hours_ago: 0.5,
      ambient_temp_c: 30.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.5,
      requires_cold_chain: false,
      status: 'Available',
      createdAt: 'Just now',
    };

    setActiveDonations([newBatch, ...activeDonations]);
    setSuccessNotice(`Surplus registered! ${qty} kg scheduled for pickup.`);
    setQuickQty('');
    setTimeout(() => setSuccessNotice(null), 4000);
  };

  const columns: ColumnDef<DonorItem>[] = [
    { key: 'donor_id', header: 'Consignment ID', width: 'w-32', render: (r) => <span className="font-mono text-primary font-bold">{r.donor_id}</span> },
    { key: 'food_category', header: 'Food Category', render: (r) => <span>{r.food_category.replace(/_/g, ' ')}</span> },
    { key: 'quantity_kg', header: 'Payload (kg)', align: 'right', render: (r) => <span className="font-mono font-bold text-[#58B887]">{r.quantity_kg.toFixed(1)} kg</span> },
    { key: 'reported_shelf_life_hours', header: 'Safe Shelf Life', align: 'right', render: (r) => <span className="font-mono">{r.reported_shelf_life_hours}h</span> },
    { key: 'createdAt', header: 'Logged Time', render: (r) => <span className="text-outline text-xs">{r.createdAt}</span> },
    {
      key: 'status',
      header: 'Pickup Status',
      align: 'center',
      render: (r) => <StatusBadge status={r.status.replace(/_/g, ' ')} variant={r.status === 'Available' ? 'nominal' : 'warning'} />
    },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Food Donor Partner Portal
            </h1>
            <StatusBadge status="PARTNER VERIFIED" variant="nominal" />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              DONOR NODE: DON_01
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Logged in as <strong className="text-on-surface">Ravi Chandran</strong> — SRM Tech Park Food Court &amp; Cafeteria.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="font-mono text-xs text-[#58B887]">Fleet Assigned: Tata Ace 01 (ETA: 25 mins)</span>
        </div>
      </div>

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Total Food Rescued" value="845" unit="kg" subtext="Since joining NourishNet" icon="volunteer_activism" highlight />
        <MetricTile label="Meals Provided" value="1,870" unit="meals" subtext="Equitable shelter distribution" icon="restaurant" />
        <MetricTile label="Zero Food Waste" value="100%" subtext="100% of donated food safe" icon="eco" trend="ZERO LOSS" trendType="positive" />
        <MetricTile label="Carbon Mitigated" value="186" unit="kg CO2" subtext="Landfill diversion" icon="co2" />
      </div>

      {/* Quick Registration & Active Batches Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Quick Ingest Card (4 Columns) */}
        <div className="lg:col-span-4 p-4 rounded bg-surface-container border border-surface-variant space-y-4">
          <div className="pb-2 border-b border-surface-variant">
            <h2 className="font-display text-sm font-bold uppercase text-on-surface">
              Quick Surplus Registration
            </h2>
            <p className="font-mono text-[11px] text-outline mt-0.5">
              Notify dispatch for immediate pickup.
            </p>
          </div>

          {successNotice && (
            <div className="p-2.5 bg-[#218A45]/20 border border-[#218A45] rounded text-xs font-mono text-[#58B887]">
              {successNotice}
            </div>
          )}

          <form onSubmit={handleQuickRegister} className="space-y-3 font-mono text-xs">
            <div>
              <label className="text-outline uppercase text-[10px] block mb-1">Food Category</label>
              <select
                value={quickCat}
                onChange={(e) => setQuickCat(e.target.value as any)}
                className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
              >
                <option value="Cooked_Meals">Cooked Meals (Rice / Curries)</option>
                <option value="Bakery_Pastry">Bakery &amp; Bread</option>
                <option value="Fresh_Produce">Fresh Fruits / Veg</option>
              </select>
            </div>

            <div>
              <label className="text-outline uppercase text-[10px] block mb-1">Surplus Quantity (kg)</label>
              <input
                type="number"
                step="0.5"
                required
                placeholder="e.g. 40"
                value={quickQty}
                onChange={(e) => setQuickQty(e.target.value)}
                className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
              />
            </div>

            <button
              type="submit"
              className="w-full h-9 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded shadow-[0_0_12px_rgba(227,38,54,0.4)] transition-all flex items-center justify-center gap-1.5"
            >
              <span className="material-symbols-outlined text-[16px]">add_circle</span>
              <span>Schedule Immediate Pickup</span>
            </button>
          </form>
        </div>

        {/* Active Donations Table (8 Columns) */}
        <div className="lg:col-span-8">
          <TelemetryTable
            title="My Registered Donations & Pickup Status"
            subtitle="Consignments logged from SRM Tech Park Food Court."
            columns={columns}
            data={activeDonations}
            keyField="donor_id"
          />
        </div>
      </div>
    </div>
  );
}

