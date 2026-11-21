'use client';

import React, { useState } from 'react';
import Image from 'next/image';
import { useRouter } from 'next/navigation';
import { DEFAULT_USERS, setStoredSession } from '@/lib/auth';
import { UserRole } from '@/lib/types';
import { StatusBadge } from '@/components/StatusBadge';

export default function LoginPage() {
  const router = useRouter();
  const [selectedRole, setSelectedRole] = useState<UserRole>('ADMIN');
  const [passcode, setPasscode] = useState('nourishnet2026');
  const [loading, setLoading] = useState(false);

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setTimeout(() => {
      const user = DEFAULT_USERS[selectedRole];
      setStoredSession(user);
      setLoading(false);
      if (selectedRole === 'ADMIN') router.push('/');
      else if (selectedRole === 'DONOR') router.push('/portal/donor');
      else if (selectedRole === 'NGO') router.push('/portal/ngo');
      else if (selectedRole === 'DRIVER') router.push('/portal/dispatch');
    }, 600);
  };

  return (
    <div className="min-h-[80vh] flex items-center justify-center p-4">
      <div className="w-full max-w-md p-6 bg-surface-container rounded-lg border border-surface-variant shadow-2xl space-y-6">
        {/* Brand Banner */}
        <div className="flex flex-col items-center text-center space-y-2">
          <div className="relative w-12 h-12 rounded-lg overflow-hidden border border-surface-variant shadow-md">
            <Image
              src="/branding/nourishnet-mark.png"
              alt="NourishNet"
              fill
              className="object-cover"
              priority
            />
          </div>
          <div>
            <h1 className="font-display text-lg font-bold uppercase tracking-wider text-on-surface">
              NourishNet Terminal Ingest
            </h1>
            <p className="font-mono text-xs text-outline">
              Operational Access &amp; RBAC Identity Authentication
            </p>
          </div>
        </div>

        <form onSubmit={handleLogin} className="space-y-4 font-mono text-xs">
          <div>
            <label className="text-outline uppercase text-[10px] block mb-1">
              Select Operating Role
            </label>
            <div className="grid grid-cols-2 gap-2">
              {(['ADMIN', 'DONOR', 'NGO', 'DRIVER'] as UserRole[]).map((r) => (
                <button
                  type="button"
                  key={r}
                  onClick={() => setSelectedRole(r)}
                  className={`p-2.5 rounded border text-left font-display uppercase text-xs font-bold transition-all ${
                    selectedRole === r
                      ? 'bg-primary-container text-white border-primary shadow-[0_0_10px_rgba(227,38,54,0.35)]'
                      : 'bg-surface-container-low text-outline border-surface-variant hover:text-white'
                  }`}
                >
                  <span className="block">{r}</span>
                  <span className="text-[9px] font-mono opacity-80 normal-case block">
                    {r === 'ADMIN' ? 'Headquarters' : r === 'DONOR' ? 'SRM Cafeteria' : r === 'NGO' ? 'Shelter Recipient' : 'Transit Driver'}
                  </span>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="text-outline uppercase text-[10px] block mb-1">
              Authenticated Passkey
            </label>
            <input
              type="password"
              value={passcode}
              onChange={(e) => setPasscode(e.target.value)}
              className="w-full h-9 px-3 bg-surface-container-lowest border border-surface-variant rounded text-on-surface focus:outline-none focus:border-primary-container"
              placeholder="••••••••••••"
            />
          </div>

          <div className="p-3 rounded bg-surface-container-low border border-surface-variant text-[11px] text-outline space-y-1">
            <div className="flex items-center justify-between">
              <span>Active Identity:</span>
              <span className="text-on-surface font-bold">{DEFAULT_USERS[selectedRole].name}</span>
            </div>
            <div className="flex items-center justify-between">
              <span>Role Permissions:</span>
              <StatusBadge status={selectedRole} variant="nominal" />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full h-10 bg-primary-container hover:bg-inverse-primary text-white font-display text-xs uppercase font-bold rounded shadow-[0_0_12px_rgba(227,38,54,0.4)] transition-all flex items-center justify-center gap-2"
          >
            <span className="material-symbols-outlined text-[16px]">key</span>
            <span>{loading ? 'Authenticating...' : 'Authenticate & Enter Workspace'}</span>
          </button>
        </form>

        <div className="pt-2 border-t border-surface-variant text-center font-mono text-[10px] text-outline">
          NOURISHNET LOGISTICS NODE // CHENNAI SECURE CORRIDOR
        </div>
      </div>
    </div>
  );
}

