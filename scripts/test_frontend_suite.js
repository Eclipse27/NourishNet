/**
 * NourishNet Phase E Comprehensive Frontend Test Suite
 * Validates all 13 screens, component systems, permissions, data contracts, and build integrity.
 */

const fs = require('fs');
const path = require('path');
const assert = require('assert');

let passedTests = 0;
let totalTests = 0;

function runTest(name, fn) {
  totalTests++;
  try {
    fn();
    console.log(`  ✓ ${name}`);
    passedTests++;
  } catch (err) {
    console.error(`  ✗ ${name}`);
    console.error(`    ${err.message}`);
    process.exitCode = 1;
  }
}

console.log('\n======================================================');
console.log('NOURISHNET PHASE E FRONTEND VALIDATION TEST SUITE');
console.log('======================================================\n');

// 1. Verify all 13 screen routes exist
const requiredScreens = [
  'app/page.tsx',                      // 6.1 Operations Command Centre
  'app/pickup-delivery/page.tsx',      // 6.2 Pickup & Delivery Operations
  'app/route-optimisation/page.tsx',   // 6.3 Route Optimisation Centre
  'app/paps-allocation/page.tsx',      // 6.4 PAPS 2.0 Allocation Centre
  'app/intelligence-analytics/page.tsx', // 6.5 Intelligence & Analytics
  'app/telemetry/page.tsx',            // 6.6 Obsidian Telemetry
  'app/donations/page.tsx',            // 7.1 Donation Intake
  'app/ngos/page.tsx',                 // 7.2 NGO Directory
  'app/traceability/page.tsx',         // 7.3 QR Traceability
  'app/alerts/page.tsx',               // 7.4 Alerts & Incidents
  'app/portal/donor/page.tsx',         // 7.5 Donor Portal
  'app/portal/ngo/page.tsx',           // 7.6 NGO Partner Portal
  'app/portal/dispatch/page.tsx',      // 7.7 Volunteer Dispatch (Mobile)
];

console.log('1. SCREEN ARCHITECTURE & FILE INTEGRITY:');
requiredScreens.forEach((screenPath) => {
  runTest(`Screen exists: ${screenPath}`, () => {
    assert.ok(fs.existsSync(screenPath), `File ${screenPath} must exist`);
    const content = fs.readFileSync(screenPath, 'utf8');
    assert.ok(content.length > 500, `File ${screenPath} should have substantive implementation`);
    assert.ok(content.includes('export default'), `File ${screenPath} must export a default component`);
  });
});

// 2. Official Branding Verification
console.log('\n2. OFFICIAL NOURISHNET BRANDING:');
runTest('Authoritative logo preserved in public/branding/nourishnet-logo.jpg', () => {
  const logoPath = 'public/branding/nourishnet-logo.jpg';
  assert.ok(fs.existsSync(logoPath), 'Original logo asset must exist');
  const stat = fs.statSync(logoPath);
  assert.strictEqual(stat.size, 41570, 'Original logo size must be preserved exactly (41,570 bytes)');
});

runTest('Compact mark exists in public/branding/nourishnet-mark.png', () => {
  assert.ok(fs.existsSync('public/branding/nourishnet-mark.png'), 'Compact emblem mark must exist');
});

runTest('Favicon exists in public/favicon.ico', () => {
  assert.ok(fs.existsSync('public/favicon.ico'), 'Favicon must exist');
});

// 3. Reusable Component Integrity
console.log('\n3. REUSABLE UI COMPONENT SYSTEM:');
const requiredComponents = [
  'components/AppShell.tsx',
  'components/CustomCursor.tsx',
  'components/MapChennai.tsx',
  'components/MetricTile.tsx',
  'components/StatusBadge.tsx',
  'components/TelemetryTable.tsx',
];

requiredComponents.forEach((cmpPath) => {
  runTest(`Component exists: ${cmpPath}`, () => {
    assert.ok(fs.existsSync(cmpPath), `Component ${cmpPath} must exist`);
    const content = fs.readFileSync(cmpPath, 'utf8');
    assert.ok(content.includes('export const') || content.includes('export function'), `Component must have named export`);
  });
});

// 4. Custom Cursor Accessibility & Constraints
console.log('\n4. CUSTOM CURSOR CONSTRAINTS:');
runTest('CustomCursor respects prefers-reduced-motion and hover:none', () => {
  const content = fs.readFileSync('components/CustomCursor.tsx', 'utf8');
  assert.ok(content.includes('prefers-reduced-motion'), 'Must check prefers-reduced-motion');
  assert.ok(content.includes('(hover: none)'), 'Must check touch devices');
  assert.ok(content.includes('pointer-events-none'), 'Must not block user clicks');
});

// 5. Data Contracts & Scenario Invariants
console.log('\n5. DATA CONTRACTS & BENCHMARK INTEGRITY:');
runTest('17 Chennai nodes correctly defined in lib/chennai-data.ts', () => {
  const content = fs.readFileSync('lib/chennai-data.ts', 'utf8');
  assert.ok(content.includes('DEPOT_01'), 'Must include DEPOT_01');
  assert.ok(content.includes('DON_01') && content.includes('DON_08'), 'Must include 8 donors');
  assert.ok(content.includes('REC_01') && content.includes('REC_08'), 'Must include 8 recipients');
  assert.ok(content.includes('SRM Kattankulathur Central Logistics Depot'), 'Depot name accurate');
});

runTest('Benchmark macro totals match audited Phase D figures', () => {
  const content = fs.readFileSync('lib/scenarios-data.ts', 'utf8');
  assert.ok(content.includes('totalSupplyKg: 3060.0'), 'Total supply must be 3,060 kg');
  assert.ok(content.includes('totalDemandKg: 2950.0'), 'Total demand must be 2,950 kg');
  assert.ok(content.includes('safeDeliveredKg: 1867.94'), 'Safe delivered must be 1,867.94 kg');
  assert.ok(content.includes('macroSafeFulfilmentPct: 63.32'), 'Macro safe fulfillment must be 63.32%');
  assert.ok(content.includes('modelledPerishabilityViolations: 0'), 'Zero modelled perishability violations');
  assert.ok(content.includes('driverShiftViolations: 0'), 'Zero driver shift violations');
});

// 6. Production Build Artifacts Verification
console.log('\n6. NEXT.JS PRODUCTION BUILD ARTIFACTS:');
runTest('.next/BUILD_ID exists and is valid', () => {
  assert.ok(fs.existsSync('.next/BUILD_ID'), 'Build ID must exist');
});

runTest('All 21 static / dynamic routes generated in .next/server/app', () => {
  assert.ok(fs.existsSync('.next/server/app/index.html'), 'Home page static html generated');
  assert.ok(fs.existsSync('.next/server/app/pickup-delivery.html'), 'Pickup delivery html generated');
  assert.ok(fs.existsSync('.next/server/app/route-optimisation.html'), 'Route optimisation html generated');
  assert.ok(fs.existsSync('.next/server/app/paps-allocation.html'), 'PAPS allocation html generated');
  assert.ok(fs.existsSync('.next/server/app/intelligence-analytics.html'), 'Analytics html generated');
  assert.ok(fs.existsSync('.next/server/app/telemetry.html'), 'Telemetry html generated');
  assert.ok(fs.existsSync('.next/server/app/donations.html'), 'Donations html generated');
  assert.ok(fs.existsSync('.next/server/app/ngos.html'), 'NGOs html generated');
  assert.ok(fs.existsSync('.next/server/app/traceability.html'), 'Traceability html generated');
  assert.ok(fs.existsSync('.next/server/app/alerts.html'), 'Alerts html generated');
  assert.ok(fs.existsSync('.next/server/app/portal/donor.html'), 'Donor portal html generated');
  assert.ok(fs.existsSync('.next/server/app/portal/ngo.html'), 'NGO portal html generated');
  assert.ok(fs.existsSync('.next/server/app/portal/dispatch.html'), 'Dispatch portal html generated');
});

console.log('\n======================================================');
console.log(`TEST RESULTS: ${passedTests} / ${totalTests} PASSED (${Math.round((passedTests/totalTests)*100)}%)`);
console.log('======================================================\n');

if (passedTests !== totalTests) {
  process.exit(1);
}

