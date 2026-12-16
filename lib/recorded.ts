// Recorded runs: Phase D scenarios 1-9 re-run by scripts/export_frontend_data.py and
// checked against results/phase_d/csv/phase_d_scenario_comparison.csv.
import runs from './generated/recorded_runs.json';
import type { RunResult, RunView } from './types';

export const RECORDED = runs as unknown as Record<string, RunResult>;
export const RECORDED_KEYS = Object.keys(RECORDED); // S1..S9

export function recordedView(key = 'S1', fallbackReason?: string): RunView {
  const k = RECORDED[key] ? key : 'S1';
  return { kind: 'recorded', run: RECORDED[k], label: `RECORDED RUN · ${k}`, fallbackReason };
}
