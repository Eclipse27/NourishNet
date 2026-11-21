'use client';

import { UserRole, UserSession } from './types';

export const DEFAULT_USERS: Record<UserRole, UserSession> = {
  ADMIN: {
    userId: 'USR-ADMIN-01',
    name: 'Alex Mercer',
    role: 'ADMIN',
    title: 'HQ Dispatch & Operations Director',
    email: 'alex.mercer@nourishnet.org',
  },
  DONOR: {
    userId: 'USR-DONOR-01',
    name: 'Ravi Chandran',
    role: 'DONOR',
    title: 'SRM Tech Park Food Court Director',
    associatedNodeId: 'DON_01',
    email: 'catering@srmist.edu.in',
  },
  NGO: {
    userId: 'USR-NGO-01',
    name: 'Kavitha Sundaram',
    role: 'NGO',
    title: 'Udavum Karangal Operations Head',
    associatedNodeId: 'REC_03',
    email: 'kavitha@udavumkarangal.org',
  },
  DRIVER: {
    userId: 'USR-DRIVER-01',
    name: 'Muthu Kumar',
    role: 'DRIVER',
    title: 'Senior Transit Volunteer (Tata Ace 01)',
    associatedNodeId: 'DEPOT_01',
    email: 'muthu.k@nourishnet.volunteer',
  },
};

const AUTH_STORAGE_KEY = 'nourishnet_user_session';

export function getStoredSession(): UserSession {
  if (typeof window === 'undefined') return DEFAULT_USERS.ADMIN;
  try {
    const raw = localStorage.getItem(AUTH_STORAGE_KEY);
    if (raw) {
      return JSON.parse(raw);
    }
  } catch (e) {
    console.error('Failed to parse stored session', e);
  }
  return DEFAULT_USERS.ADMIN;
}

export function setStoredSession(session: UserSession): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(session));
}

export function hasPermission(user: UserSession, requiredRoles: UserRole[]): boolean {
  if (user.role === 'ADMIN') return true;
  return requiredRoles.includes(user.role);
}

