// Typed access to lib/generated/*.json, written by scripts/export_frontend_data.py
// from the audited CSVs in results/. Do not hand-edit numbers here or in the JSON.
import sitesJson from './generated/sites.json';
import phaseD from './generated/phase_d.json';
import phaseC from './generated/phase_c.json';
import modelsJson from './generated/models.json';
import paps from './generated/paps.json';
import v2 from './generated/v2.json';
import type { Site } from './types';

type Row = Record<string, any>;

export const SITES = sitesJson.sites as Site[];
export const DIST_KM = sitesJson.distance_km as Record<string, Record<string, number>>;
export const DUR_MIN = sitesJson.duration_min as Record<string, Record<string, number>>;
export const siteById = (id: string) => SITES.find((s) => s.node_id === id.split('#')[0]);

export const PHASE_D = phaseD as unknown as {
  scenario_comparison: Row[]; summary: Row[]; comparability_summary: Row[]; ablation: Row[]; reconciled_summary: Row[];
};
export const PHASE_C = phaseC as unknown as { scenario_comparison: Row[] };
export const MODELS = modelsJson as unknown as {
  perishability: Row[]; demand: Row[]; surplus: Row[]; clustering: Row[]; verification: Row[]; datasets: Row[];
};
export const PAPS = paps as unknown as { baseline_comparison: Row[]; ablation: Row[]; defaults: Record<string, number | string> };
export const V2 = v2 as unknown as Record<string, Row[] | undefined>;

export const PIPELINES = [
  'Proposed (PAPS 2.0 + PA-VRP)',
  'Baseline 1 (FCFS + NN)',
  'Baseline 2 (HPF + CW)',
  'Baseline 3 (Prop + NN)',
] as const;
export const PIPELINE_LABEL: Record<string, string> = {
  'Proposed (PAPS 2.0 + PA-VRP)': 'PAPS 2.0 + PA-VRP',
  'Baseline 1 (FCFS + NN)': 'FCFS + nearest neighbour',
  'Baseline 2 (HPF + CW)': 'Priority-first + Clarke–Wright',
  'Baseline 3 (Prop + NN)': 'Proportional + nearest neighbour',
};
export const SCENARIO_NAMES: Record<string, string> = {
  SCENARIO_01_NORMAL_OPERATIONS: 'Normal operations',
  SCENARIO_02_SEVERE_SCARCITY: 'Severe scarcity',
  SCENARIO_03_ABUNDANT_SUPPLY: 'Abundant supply',
  SCENARIO_04_HIGH_PRIORITY_DEMAND: 'High-priority demand',
  SCENARIO_05_PERISHABLE_COOKED_MEALS: 'Perishable cooked meals',
  SCENARIO_06_STORAGE_BOTTLENECK: 'Storage bottleneck',
  SCENARIO_07_VEHICLE_CAPACITY_LIMITS: 'Vehicle capacity limits',
  SCENARIO_08_GEOGRAPHIC_DISPERSION: 'Geographic dispersion',
  SCENARIO_09_ROAD_DISRUPTION: 'Road disruption',
  CUSTOM: 'Custom scenario',
  LIVE_OPEN_DONATIONS: 'Live cycle (open donations)',
};
export const SCENARIO_IDS = Object.keys(SCENARIO_NAMES).filter((k) => k.startsWith('SCENARIO_'));

export const summaryFor = (pipeline: string) => PHASE_D.summary.find((r) => r.pipeline === pipeline)!;
export const reconciledFor = (pipeline: string) => PHASE_D.reconciled_summary.find((r) => r.pipeline === pipeline)!;
export const scenarioRows = (scenarioId: string) => PHASE_D.scenario_comparison.filter((r) => r.scenario_id === scenarioId);
export const scenarioRow = (scenarioId: string, pipeline: string) =>
  PHASE_D.scenario_comparison.find((r) => r.scenario_id === scenarioId && r.pipeline === pipeline)!;

export const sum = (xs: number[]) => xs.reduce((a, b) => a + b, 0);
export const totalSupply = () => sum(SCENARIO_IDS.map((s) => scenarioRow(s, PIPELINES[0]).total_supply_kg));
export const totalDemand = () => sum(SCENARIO_IDS.map((s) => scenarioRow(s, PIPELINES[0]).total_demand_kg));

// ---------- number formatting (presentation only) ----------
export const fmt = (v: number | null | undefined, digits = 1) =>
  v === null || v === undefined || Number.isNaN(v)
    ? '—'
    : Number(v).toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits });
export const fmt0 = (v: number | null | undefined) => fmt(v, 0);
export const fmtJ = (v: number | null | undefined) => (v === null || v === undefined ? '—' : Number(v).toFixed(4));
