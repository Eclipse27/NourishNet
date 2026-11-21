import { NextResponse } from 'next/server';
import { SCENARIOS_DATA, BENCHMARK_MACRO_TOTALS } from '@/lib/scenarios-data';

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url);
  const scenarioId = searchParams.get('id');

  if (scenarioId) {
    const found = SCENARIOS_DATA.find(
      s => s.scenario_id === scenarioId || s.scenario_number.toString() === scenarioId
    );
    if (!found) {
      return NextResponse.json({ error: 'Scenario not found' }, { status: 404 });
    }
    return NextResponse.json({ scenario: found });
  }

  return NextResponse.json({
    scenarios: SCENARIOS_DATA,
    macroTotals: BENCHMARK_MACRO_TOTALS,
  });
}

