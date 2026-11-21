'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { CHENNAI_NODES } from '@/lib/chennai-data';
import { DonorItem, FoodCategory, DietaryType, StorageType } from '@/lib/types';

export default function DonationIntake() {
  const [donations, setDonations] = useState<DonorItem[]>([
    {
      donor_id: 'DON_01',
      name: CHENNAI_NODES.DON_01.name,
      lat: CHENNAI_NODES.DON_01.lat,
      lon: CHENNAI_NODES.DON_01.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Vegetarian',
      quantity_kg: 60.0,
      preparation_time_hours_ago: 1.0,
      ambient_temp_c: 30.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.5,
      requires_cold_chain: false,
      status: 'Available',
      createdAt: '11:45 AM Today',
    },
    {
      donor_id: 'DON_02',
      name: CHENNAI_NODES.DON_02.name,
      lat: CHENNAI_NODES.DON_02.lat,
      lon: CHENNAI_NODES.DON_02.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Any',
      quantity_kg: 50.0,
      preparation_time_hours_ago: 1.5,
      ambient_temp_c: 31.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.0,
      requires_cold_chain: false,
      status: 'Assigned',
      createdAt: '11:30 AM Today',
    },
    {
      donor_id: 'DON_03',
      name: CHENNAI_NODES.DON_03.name,
      lat: CHENNAI_NODES.DON_03.lat,
      lon: CHENNAI_NODES.DON_03.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Any',
      quantity_kg: 80.0,
      preparation_time_hours_ago: 1.0,
      ambient_temp_c: 30.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.5,
      requires_cold_chain: false,
      status: 'Picked_Up',
      createdAt: '12:00 PM Today',
    },
  ]);

  // Form State
  const [formData, setFormData] = useState({
    node_id: 'DON_01',
    category: 'Cooked_Meals' as FoodCategory,
    dietary: 'Vegetarian' as DietaryType,
    quantity: '75',
    prepHoursAgo: '1.0',
    ambientTemp: '30.0',
    storage: 'Insulated Container' as StorageType,
    shelfLife: '4.5',
    requiresColdChain: false,
  });

  const [formSuccess, setFormSuccess] = useState<string | null>(null);
  const [formError, setFormError] = useState<string | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
    setFormSuccess(null);

    const qty = parseFloat(formData.quantity);
    const sl = parseFloat(formData.shelfLife);
    const prep = parseFloat(formData.prepHoursAgo);

    // Validation matching Phase D contracts
    if (isNaN(qty) || qty <= 0) {
      setFormError('Payload mass (kg) must be a positive finite number.');
      return;
    }
    if (isNaN(sl) || sl <= 0) {
      setFormError('Reported shelf life must be strictly positive.');
      return;
    }
    if (isNaN(prep) || prep < 0) {
      setFormError('Preparation time cannot be negative.');
      return;
    }

    const node = CHENNAI_NODES[formData.node_id];
    const newDonation: DonorItem = {
      donor_id: `DON-${Date.now().toString().slice(-4)}`,
      name: node.name,
      lat: node.lat,
      lon: node.lon,
      food_category: formData.category,
      dietary_type: formData.dietary,
      quantity_kg: qty,
      preparation_time_hours_ago: prep,
      ambient_temp_c: parseFloat(formData.ambientTemp) || 30.0,
      storage_type: formData.storage,
      reported_shelf_life_hours: sl,
      requires_cold_chain: formData.requiresColdChain,
      status: 'Available',
      createdAt: 'Just Now',
    };

    setDonations([newDonation, ...donations]);
    setFormSuccess(`Donation batch registered successfully! ID: ${newDonation.donor_id} (${qty} kg)`);
    setFormData({ ...formData, quantity: '' });
    setTimeout(() => setFormSuccess(null), 5000);
  };

  const columns: ColumnDef<DonorItem>[] = [
    { key: 'donor_id', header: 'Batch ID', width: 'w-24', render: (r) => <span className="font-mono text-primary font-bold">{r.donor_id}</span> },
    { key: 'name', header: 'Donor Facility', render: (r) => <span className="font-semibold text-on-surface">{r.name}</span> },
    { key: 'food_category', header: 'Category', render: (r) => <span>{r.food_category.replace(/_/g, ' ')}</span> },
    { key: 'quantity_kg', header: 'Payload (kg)', align: 'right', render: (r) => <span className="font-mono font-bold text-[#58B887]">{r.quantity_kg.toFixed(1)} kg</span> },
    { key: 'reported_shelf_life_hours', header: 'Shelf Life', align: 'right', render: (r) => <span className="font-mono">{r.reported_shelf_life_hours}h</span> },
    { key: 'storage_type', header: 'Storage Mode', render: (r) => <span className="text-outline text-xs">{r.storage_type}</span> },
    { key: 'status', header: 'Status', align: 'center', render: (r) => <StatusBadge status={r.status.replace(/_/g, ' ')} variant={r.status === 'Available' ? 'nominal' : 'warning'} /> },
  ];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-4 rounded bg-surface-container-low border border-surface-variant flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Food Donation Intake &amp; Registration
            </h1>
            <StatusBadge status="INTAKE PROTOCOL" variant="nominal" />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              DATA CONTRACT VALIDATION
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Register surplus food batches with thermodynamic storage parameters and perishability shelf-life guarantees.
          </p>
        </div>
      </div>

      {/* KPI Pods */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricTile label="Registered Today" value="190" unit="kg" subtext="3 active batches" icon="inventory_2" />
        <MetricTile label="Pending Pickup" value="110" unit="kg" subtext="Assigned to fleet" icon="local_shipping" highlight />
        <MetricTile label="Mean Shelf Life" value="4.3" unit="hours" subtext="Cooked hot meals" icon="hourglass_top" />
        <MetricTile label="Validation SLA" value="100%" subtext="Strict schema compliance" icon="check_circle" trend="COMPLIANT" trendType="positive" />
      </div>

      {/* Main Grid: Registration Form + Recent Ingests */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Registration Form (5 Columns) */}
        <div className="lg:col-span-5 p-4 rounded bg-surface-container border border-surface-variant space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
            <h2 className="font-display text-sm font-bold uppercase text-on-surface">
              Register New Surplus Batch
            </h2>
            <span className="font-mono text-[11px] text-primary font-bold">// INGEST FORM</span>
          </div>

          {formSuccess && (
            <div className="p-3 bg-[#218A45]/20 border border-[#218A45] rounded text-xs font-mono text-[#58B887]">
              {formSuccess}
            </div>
          )}
          {formError && (
            <div className="p-3 bg-primary-container/20 border border-primary-container rounded text-xs font-mono text-primary">
              {formError}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-3.5 text-xs font-mono">
            {/* Donor Node */}
            <div>
              <label className="text-outline uppercase text-[10px] block mb-1">Donor Origin Facility</label>
              <select
                value={formData.node_id}
                onChange={(e) => setFormData({ ...formData, node_id: e.target.value })}
                className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
              >
                {Object.values(CHENNAI_NODES).filter(n => n.node_type === 'donor').map(n => (
                  <option key={n.node_id} value={n.node_id} className="bg-[#181B20]">
                    {n.node_id}: {n.name}
                  </option>
                ))}
              </select>
            </div>

            {/* Food Category & Dietary Type */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-outline uppercase text-[10px] block mb-1">Food Category</label>
                <select
                  value={formData.category}
                  onChange={(e) => setFormData({ ...formData, category: e.target.value as FoodCategory })}
                  className="w-full h-8 px-2 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
                >
                  <option value="Cooked_Meals">Cooked Meals</option>
                  <option value="Fresh_Produce">Fresh Produce</option>
                  <option value="Bakery_Pastry">Bakery / Pastry</option>
                  <option value="Packaged_Food">Packaged Food</option>
                </select>
              </div>

              <div>
                <label className="text-outline uppercase text-[10px] block mb-1">Dietary Type</label>
                <select
                  value={formData.dietary}
                  onChange={(e) => setFormData({ ...formData, dietary: e.target.value as DietaryType })}
                  className="w-full h-8 px-2 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
                >
                  <option value="Vegetarian">Vegetarian</option>
                  <option value="Non_Vegetarian">Non-Vegetarian</option>
                  <option value="Any">Any / Mixed</option>
                </select>
              </div>
            </div>

            {/* Quantity & Preparation Hours */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-outline uppercase text-[10px] block mb-1">Quantity (kg)</label>
                <input
                  type="number"
                  step="0.5"
                  required
                  placeholder="e.g. 75"
                  value={formData.quantity}
                  onChange={(e) => setFormData({ ...formData, quantity: e.target.value })}
                  className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
                />
              </div>

              <div>
                <label className="text-outline uppercase text-[10px] block mb-1">Prep Time (Hours Ago)</label>
                <input
                  type="number"
                  step="0.1"
                  required
                  value={formData.prepHoursAgo}
                  onChange={(e) => setFormData({ ...formData, prepHoursAgo: e.target.value })}
                  className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
                />
              </div>
            </div>

            {/* Storage Mode & Reported Shelf Life */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-outline uppercase text-[10px] block mb-1">Storage Conditions</label>
                <select
                  value={formData.storage}
                  onChange={(e) => setFormData({ ...formData, storage: e.target.value as StorageType })}
                  className="w-full h-8 px-2 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
                >
                  <option value="Insulated Container">Insulated Container</option>
                  <option value="Refrigerated Cold Chain">Refrigerated Cold Chain</option>
                  <option value="Ambient Storage">Ambient Storage</option>
                </select>
              </div>

              <div>
                <label className="text-outline uppercase text-[10px] block mb-1">Shelf Life (Hours)</label>
                <input
                  type="number"
                  step="0.1"
                  required
                  value={formData.shelfLife}
                  onChange={(e) => setFormData({ ...formData, shelfLife: e.target.value })}
                  className="w-full h-8 px-2.5 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
                />
              </div>
            </div>

            <button
              type="submit"
              className="w-full h-9 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded shadow-[0_0_12px_rgba(227,38,54,0.4)] transition-all flex items-center justify-center gap-1.5"
            >
              <span className="material-symbols-outlined text-[16px]">add_circle</span>
              <span>Register Donation Payload</span>
            </button>
          </form>
        </div>

        {/* Donation Intake Registry Table (7 Columns) */}
        <div className="lg:col-span-7">
          <TelemetryTable
            title="Active Donation Registrations"
            subtitle="Valid batches pending PAPS 2.0 LP allocation and vehicle dispatch."
            columns={columns}
            data={donations}
            keyField="donor_id"
          />
        </div>
      </div>
    </div>
  );
}

