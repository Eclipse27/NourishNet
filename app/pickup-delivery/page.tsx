'use client';

import React, { useState } from 'react';
import { MetricTile } from '@/components/MetricTile';
import { StatusBadge } from '@/components/StatusBadge';
import { TelemetryTable, ColumnDef } from '@/components/TelemetryTable';
import { DonorItem } from '@/lib/types';
import { CHENNAI_NODES } from '@/lib/chennai-data';

export default function PickupDeliveryOperations() {
  const [activeFilter, setActiveFilter] = useState<'ALL' | 'Available' | 'Assigned' | 'Picked_Up' | 'Delivered'>('ALL');
  const [selectedDonation, setSelectedDonation] = useState<DonorItem | null>(null);

  const initialDonations: DonorItem[] = [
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
      status: 'Assigned',
      createdAt: '11:45 AM Today'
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
      createdAt: '11:30 AM Today'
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
      createdAt: '12:00 PM Today'
    },
    {
      donor_id: 'DON_04',
      name: CHENNAI_NODES.DON_04.name,
      lat: CHENNAI_NODES.DON_04.lat,
      lon: CHENNAI_NODES.DON_04.lon,
      food_category: 'Bakery_Pastry',
      dietary_type: 'Vegetarian',
      quantity_kg: 70.0,
      preparation_time_hours_ago: 3.0,
      ambient_temp_c: 29.0,
      storage_type: 'Ambient Storage',
      reported_shelf_life_hours: 12.0,
      requires_cold_chain: false,
      status: 'Available',
      createdAt: '10:00 AM Today'
    },
    {
      donor_id: 'DON_05',
      name: CHENNAI_NODES.DON_05.name,
      lat: CHENNAI_NODES.DON_05.lat,
      lon: CHENNAI_NODES.DON_05.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Any',
      quantity_kg: 90.0,
      preparation_time_hours_ago: 2.0,
      ambient_temp_c: 32.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.0,
      requires_cold_chain: false,
      status: 'Picked_Up',
      createdAt: '11:15 AM Today'
    },
    {
      donor_id: 'DON_06',
      name: CHENNAI_NODES.DON_06.name,
      lat: CHENNAI_NODES.DON_06.lat,
      lon: CHENNAI_NODES.DON_06.lon,
      food_category: 'Fresh_Produce',
      dietary_type: 'Vegetarian',
      quantity_kg: 85.0,
      preparation_time_hours_ago: 4.0,
      ambient_temp_c: 28.0,
      storage_type: 'Ambient Storage',
      reported_shelf_life_hours: 24.0,
      requires_cold_chain: false,
      status: 'Delivered',
      createdAt: '09:30 AM Today'
    },
    {
      donor_id: 'DON_07',
      name: CHENNAI_NODES.DON_07.name,
      lat: CHENNAI_NODES.DON_07.lat,
      lon: CHENNAI_NODES.DON_07.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Any',
      quantity_kg: 65.0,
      preparation_time_hours_ago: 1.2,
      ambient_temp_c: 30.5,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.8,
      requires_cold_chain: false,
      status: 'Available',
      createdAt: '12:45 PM Today'
    },
    {
      donor_id: 'DON_08',
      name: CHENNAI_NODES.DON_08.name,
      lat: CHENNAI_NODES.DON_08.lat,
      lon: CHENNAI_NODES.DON_08.lon,
      food_category: 'Cooked_Meals',
      dietary_type: 'Any',
      quantity_kg: 110.0,
      preparation_time_hours_ago: 2.1,
      ambient_temp_c: 31.0,
      storage_type: 'Insulated Container',
      reported_shelf_life_hours: 4.2,
      requires_cold_chain: false,
      status: 'Assigned',
      createdAt: '11:00 AM Today'
    }
  ];

  const filteredDonations = initialDonations.filter(d => {
    if (activeFilter === 'ALL') return true;
    return d.status === activeFilter;
  });

  const columns: ColumnDef<DonorItem>[] = [
    {
      key: 'donor_id',
      header: 'Donor ID',
      width: 'w-24',
      render: (r) => <span className="font-mono text-primary font-bold">{r.donor_id}</span>,
    },
    {
      key: 'name',
      header: 'Origin Facility / Facility Name',
      render: (r) => <span className="font-semibold text-on-surface">{r.name}</span>,
    },
    {
      key: 'food_category',
      header: 'Category',
      render: (r) => <span>{r.food_category.replace(/_/g, ' ')}</span>,
    },
    {
      key: 'quantity_kg',
      header: 'Payload',
      align: 'right',
      render: (r) => <span className="font-bold text-[#58B887]">{r.quantity_kg.toFixed(1)} kg</span>,
    },
    {
      key: 'reported_shelf_life_hours',
      header: 'Shelf Life',
      align: 'right',
      render: (r) => <span className="font-mono">{r.reported_shelf_life_hours.toFixed(1)}h</span>,
    },
    {
      key: 'storage_type',
      header: 'Storage Conditions',
      render: (r) => <span className="text-outline text-xs">{r.storage_type}</span>,
    },
    {
      key: 'status',
      header: 'Status',
      align: 'center',
      render: (r) => {
        const variant =
          r.status === 'Delivered'
            ? 'nominal'
            : r.status === 'Picked_Up'
            ? 'critical'
            : r.status === 'Assigned'
            ? 'warning'
            : 'neutral';
        return <StatusBadge status={r.status.replace(/_/g, ' ')} variant={variant} />;
      },
    },
  ];

  return (
    <div className="space-y-6">
      {/* Top Header Bar */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 p-4 rounded bg-surface-container-low border border-surface-variant">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="font-display text-xl font-bold tracking-tight uppercase text-on-surface">
              Pickup &amp; Delivery Operations
            </h1>
            <StatusBadge status="ACTIVE DISPATCH" variant="critical" pulse />
            <span className="font-mono text-[11px] text-outline px-2 py-0.5 bg-surface-container rounded border border-surface-variant">
              METRO CORRIDOR DISPATCH
            </span>
          </div>
          <p className="font-body text-xs text-outline mt-1 max-w-2xl">
            Real-time multi-depot consignment listings, volunteer assignment, and chain-of-custody tracking.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2 flex-wrap">
          <button
            onClick={() => alert('Opening Schedule Rescue Run Modal...')}
            className="h-8 px-3 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded flex items-center gap-1.5 transition-all shadow-[0_0_12px_rgba(227,38,54,0.4)]"
          >
            <span className="material-symbols-outlined text-[16px]">add_circle</span>
            <span>+ Schedule Rescue</span>
          </button>
          <button
            onClick={() => alert('Generating Batch QR Manifests for active shipments...')}
            className="h-8 px-3 bg-surface-container hover:bg-surface-container-high text-on-surface border border-surface-variant font-display text-xs uppercase font-bold rounded flex items-center gap-1.5 transition-colors"
          >
            <span className="material-symbols-outlined text-[16px] text-outline">qr_code_scanner</span>
            <span>Batch QR Manifest</span>
          </button>
        </div>
      </div>

      {/* KPI Ribbon (6 Tiles) */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        <MetricTile label="Active Pickups" value="8" unit="runs" subtext="3 in transit • 5 at dock" icon="forklift" />
        <MetricTile label="Active Deliveries" value="6" unit="consignments" subtext="En route to shelters" icon="local_shipping" highlight />
        <MetricTile label="Available Volunteers" value="24" unit="/ 38" subtext="6 Motorized | 18 Van" icon="badge" />
        <MetricTile label="Assigned Capacity" value="610" unit="kg" subtext="76.2% fleet utilization" icon="scale" />
        <MetricTile label="Perishability SLA" value="100%" subtext="Zero spoilage violations" icon="hourglass_empty" trend="OPTIMAL" trendType="positive" />
        <MetricTile label="Total Handover Mass" value="2,340" unit="kg" subtext="Audited Phase D sum" icon="fact_check" />
      </div>

      {/* Filter Tabs Strip */}
      <div className="flex items-center gap-2 border-b border-surface-variant pb-2 overflow-x-auto">
        <span className="font-display text-xs uppercase font-bold text-outline mr-2">Filter:</span>
        {(['ALL', 'Available', 'Assigned', 'Picked_Up', 'Delivered'] as const).map(tab => (
          <button
            key={tab}
            onClick={() => setActiveFilter(tab)}
            className={`px-3 py-1 rounded text-xs font-display uppercase font-bold transition-colors ${
              activeFilter === tab
                ? 'bg-primary-container text-white shadow-md'
                : 'bg-surface-container text-outline hover:text-on-surface hover:bg-surface-container-high'
            }`}
          >
            {tab.replace(/_/g, ' ')}
          </button>
        ))}
      </div>

      {/* Consignments Data Table */}
      <TelemetryTable
        title="Active Food Rescue Consignments"
        subtitle="Click any row to inspect donation payload, temperature parameters, and chain of custody."
        columns={columns}
        data={filteredDonations}
        keyField="donor_id"
        onRowClick={(row) => setSelectedDonation(row)}
      />

      {/* Detail Inspection Modal */}
      {selectedDonation && (
        <div
          className="fixed inset-0 z-50 bg-black/80 flex items-center justify-center p-4 backdrop-blur-sm"
          onClick={() => setSelectedDonation(null)}
        >
          <div
            className="w-full max-w-lg bg-surface-container border border-primary-container rounded p-5 space-y-4 shadow-2xl"
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center justify-between pb-3 border-b border-surface-variant">
              <div>
                <span className="font-mono text-xs text-primary font-bold">{selectedDonation.donor_id}</span>
                <h3 className="font-display text-base font-bold text-on-surface uppercase">{selectedDonation.name}</h3>
              </div>
              <button onClick={() => setSelectedDonation(null)} className="text-outline hover:text-white">
                <span className="material-symbols-outlined text-lg">close</span>
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 text-xs font-mono">
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Payload Mass</span>
                <span className="text-base font-bold text-[#58B887]">{selectedDonation.quantity_kg} kg</span>
              </div>
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Remaining Shelf Life</span>
                <span className="text-base font-bold text-on-surface">{selectedDonation.reported_shelf_life_hours} hours</span>
              </div>
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Preparation Time</span>
                <span className="text-on-surface">{selectedDonation.preparation_time_hours_ago} hours ago</span>
              </div>
              <div className="p-2.5 bg-surface-container-low rounded border border-surface-variant">
                <span className="text-outline uppercase text-[10px] block">Storage Mode</span>
                <span className="text-on-surface">{selectedDonation.storage_type}</span>
              </div>
            </div>

            <div className="pt-2 border-t border-surface-variant flex items-center justify-between">
              <StatusBadge status={selectedDonation.status.replace(/_/g, ' ')} variant="nominal" />
              <button
                onClick={() => {
                  alert(`Consignment ${selectedDonation.donor_id} status updated!`);
                  setSelectedDonation(null);
                }}
                className="h-8 px-4 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded"
              >
                Dispatch Volunteer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

