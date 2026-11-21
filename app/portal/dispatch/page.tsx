'use client';

import React, { useState } from 'react';
import { StatusBadge } from '@/components/StatusBadge';
import { CHENNAI_NODES } from '@/lib/chennai-data';

interface DispatchStop {
  id: string;
  stepNumber: number;
  type: 'PICKUP' | 'DELIVERY';
  nodeName: string;
  address: string;
  massKg: number;
  category: string;
  remainingShelfLife: string;
  status: 'PENDING' | 'ARRIVED' | 'CONFIRMED' | 'FAILED';
  eta: string;
  contactPerson: string;
  phone: string;
}

export default function VolunteerDispatchMobile() {
  const [activeVehicle] = useState({
    code: 'Tata Ace 01',
    regNumber: 'TN-19-AX-4821',
    capacityKg: 250,
    currentLoadKg: 110,
    shiftElapsed: '2h 15m',
    shiftRemaining: '5h 45m',
    driver: 'Muthu Kumar',
  });

  const [stops, setStops] = useState<DispatchStop[]>([
    {
      id: 'STP-01',
      stepNumber: 1,
      type: 'PICKUP',
      nodeName: CHENNAI_NODES.DON_01.name,
      address: 'Tech Park Campus Dining Bay 2, Kattankulathur',
      massKg: 60.0,
      category: 'Cooked Meals (Rice & Sambar)',
      remainingShelfLife: '3.8 Hours Safe Window',
      status: 'CONFIRMED',
      eta: '11:45 AM (Done)',
      contactPerson: 'Chef Ravi Chandran',
      phone: '+91 98401 22841',
    },
    {
      id: 'STP-02',
      stepNumber: 2,
      type: 'PICKUP',
      nodeName: CHENNAI_NODES.DON_02.name,
      address: 'Java Green Main Cafeteria, SRM Campus',
      massKg: 50.0,
      category: 'Cooked Meals (Rotis & Dal)',
      remainingShelfLife: '3.5 Hours Safe Window',
      status: 'ARRIVED',
      eta: 'Arrived at Dock',
      contactPerson: 'Supervisor Mohan',
      phone: '+91 94440 18274',
    },
    {
      id: 'STP-03',
      stepNumber: 3,
      type: 'DELIVERY',
      nodeName: CHENNAI_NODES.REC_07.name,
      address: 'Village High Road, Kattankulathur West',
      massKg: 60.0,
      category: 'Cooked Meals (from DON_01)',
      remainingShelfLife: '3.1 Hours Margin',
      status: 'PENDING',
      eta: 'ETA: 18 mins',
      contactPerson: 'S. Ramanathan',
      phone: '+91 98842 99182',
    },
    {
      id: 'STP-04',
      stepNumber: 4,
      type: 'DELIVERY',
      nodeName: CHENNAI_NODES.REC_02.name,
      address: 'Guduvanchery Child Welfare Mission',
      massKg: 50.0,
      category: 'Cooked Meals (from DON_02)',
      remainingShelfLife: '2.8 Hours Margin',
      status: 'PENDING',
      eta: 'ETA: 42 mins',
      contactPerson: 'Sister Mary',
      phone: '+91 97908 41258',
    },
  ]);

  const [activeStopIndex, setActiveStopIndex] = useState(1); // Currently on Stop #2

  const handleAction = (stopIndex: number, action: 'CONFIRMED' | 'FAILED') => {
    setStops(
      stops.map((s, idx) => (idx === stopIndex ? { ...s, status: action } : s))
    );
    if (action === 'CONFIRMED' && stopIndex < stops.length - 1) {
      setActiveStopIndex(stopIndex + 1);
    }
  };

  const currentStop = stops[activeStopIndex];

  return (
    <div className="max-w-md mx-auto space-y-4 pb-12">
      {/* 1. Mobile Driver & Vehicle Header Card */}
      <div className="p-4 rounded-lg bg-surface-container border border-surface-variant shadow-lg space-y-3">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-on-primary">
              <span className="material-symbols-outlined text-[18px]">person</span>
            </div>
            <div>
              <h1 className="font-display text-sm font-bold uppercase text-on-surface leading-tight">
                {activeVehicle.driver}
              </h1>
              <span className="font-mono text-[10px] text-outline block">
                {activeVehicle.code} ({activeVehicle.regNumber})
              </span>
            </div>
          </div>
          <StatusBadge status="ACTIVE SHIFT" variant="nominal" pulse />
        </div>

        {/* Shift & Capacity Meters */}
        <div className="grid grid-cols-2 gap-2 text-xs font-mono">
          <div className="p-2 bg-surface-container-low rounded border border-surface-variant">
            <span className="text-[10px] text-outline uppercase block">Current Load</span>
            <span className="text-sm font-bold text-[#58B887]">
              {activeVehicle.currentLoadKg} / {activeVehicle.capacityKg} kg
            </span>
            <div className="w-full bg-surface-container-lowest h-1 rounded mt-1 overflow-hidden">
              <div
                className="bg-[#58B887] h-full"
                style={{ width: `${(activeVehicle.currentLoadKg / activeVehicle.capacityKg) * 100}%` }}
              />
            </div>
          </div>

          <div className="p-2 bg-surface-container-low rounded border border-surface-variant">
            <span className="text-[10px] text-outline uppercase block">Shift Elapsed</span>
            <span className="text-sm font-bold text-on-surface">{activeVehicle.shiftElapsed}</span>
            <span className="text-[10px] text-outline block mt-0.5">{activeVehicle.shiftRemaining} left</span>
          </div>
        </div>
      </div>

      {/* 2. Current Active Stop Spotlight (Large Touch Controls) */}
      {currentStop && (
        <div className="p-5 rounded-lg bg-surface-container-high border-2 border-primary-container shadow-2xl space-y-4">
          <div className="flex items-center justify-between">
            <span className="font-mono text-xs font-bold text-primary uppercase tracking-wider">
              // CURRENT OBJECTIVE (STOP #{currentStop.stepNumber})
            </span>
            <StatusBadge
              status={currentStop.type}
              variant={currentStop.type === 'PICKUP' ? 'critical' : 'nominal'}
            />
          </div>

          <div>
            <h2 className="font-display text-base font-bold text-on-surface uppercase">
              {currentStop.nodeName}
            </h2>
            <p className="font-mono text-xs text-outline mt-0.5">{currentStop.address}</p>
          </div>

          <div className="grid grid-cols-2 gap-2 p-2.5 bg-surface-container-low rounded border border-surface-variant text-xs font-mono">
            <div>
              <span className="text-outline text-[10px] uppercase block">Consignment Payload</span>
              <span className="text-on-surface font-bold text-sm text-[#58B887]">{currentStop.massKg} kg</span>
            </div>
            <div>
              <span className="text-outline text-[10px] uppercase block">Perishability SLA</span>
              <span className="text-primary font-bold text-[11px]">{currentStop.remainingShelfLife}</span>
            </div>
          </div>

          <div className="p-2.5 bg-surface-container rounded border border-surface-variant flex items-center justify-between text-xs font-mono">
            <div>
              <span className="text-outline text-[10px] uppercase block">Point of Contact</span>
              <span className="text-on-surface font-bold">{currentStop.contactPerson}</span>
            </div>
            <a
              href={`tel:${currentStop.phone}`}
              className="h-8 px-3 bg-[#218A45] hover:bg-[#27A151] text-white rounded font-display text-xs uppercase font-bold flex items-center gap-1"
            >
              <span className="material-symbols-outlined text-sm">call</span>
              <span>Call</span>
            </a>
          </div>

          {/* Large Touch Action Buttons */}
          <div className="space-y-2 pt-2">
            <button
              onClick={() => handleAction(activeStopIndex, 'CONFIRMED')}
              className="w-full h-12 bg-primary-container hover:bg-inverse-primary text-white font-display text-sm uppercase font-bold rounded-lg shadow-lg flex items-center justify-center gap-2 transition-transform active:scale-95"
            >
              <span className="material-symbols-outlined text-xl">verified</span>
              <span>Confirm {currentStop.type === 'PICKUP' ? 'Pickup & Inspection' : 'Safe Delivery Handover'}</span>
            </button>

            <button
              onClick={() => handleAction(activeStopIndex, 'FAILED')}
              className="w-full h-9 bg-surface-container hover:bg-surface-container-highest text-primary border border-primary-container/40 font-display text-xs uppercase font-bold rounded flex items-center justify-center gap-1.5"
            >
              <span className="material-symbols-outlined text-base">report_problem</span>
              <span>Report Transit Exception / Refusal</span>
            </button>
          </div>
        </div>
      )}

      {/* 3. Itinerary Queue (Full Route List) */}
      <div className="p-4 rounded-lg bg-surface-container border border-surface-variant space-y-3">
        <div className="flex items-center justify-between pb-2 border-b border-surface-variant">
          <h3 className="font-display text-xs uppercase font-bold text-on-surface">
            Route Schedule Itinerary ({stops.length} Stops)
          </h3>
          <span className="font-mono text-[11px] text-outline">Tata Ace 01</span>
        </div>

        <div className="space-y-2">
          {stops.map((s, idx) => {
            const isCurrent = idx === activeStopIndex;
            return (
              <div
                key={s.id}
                onClick={() => setActiveStopIndex(idx)}
                className={`p-2.5 rounded border transition-all cursor-pointer ${
                  isCurrent
                    ? 'bg-surface-container-high border-primary-container shadow-md'
                    : s.status === 'CONFIRMED'
                    ? 'bg-surface-container-low/50 border-surface-variant opacity-75'
                    : 'bg-surface-container-low border-surface-variant'
                }`}
              >
                <div className="flex items-center justify-between text-xs font-mono">
                  <div className="flex items-center gap-2">
                    <span className="w-5 h-5 rounded-full bg-surface-container text-outline text-[11px] flex items-center justify-center font-bold">
                      {s.stepNumber}
                    </span>
                    <span className="font-bold text-on-surface">{s.nodeName}</span>
                  </div>
                  <span className={s.status === 'CONFIRMED' ? 'text-[#58B887] font-bold' : 'text-outline'}>
                    {s.status === 'CONFIRMED' ? 'DONE' : s.eta}
                  </span>
                </div>

                <div className="mt-1 flex items-center justify-between text-[11px] font-mono text-outline pl-7">
                  <span>{s.type}: {s.massKg} kg</span>
                  <span>{s.category.split('(')[0]}</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

