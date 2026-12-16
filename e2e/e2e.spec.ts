import { expect, test, type Browser, type Page } from '@playwright/test';

const PW = 'demo1234';

async function login(browser: Browser, email: string, landing: RegExp, pw = PW): Promise<Page> {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto('/signin');
  await page.fill('#email', email);
  await page.fill('#password', pw);
  await page.click('button[type=submit]');
  await page.waitForURL(landing);
  return page;
}

test('showcase pages render audited numbers', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Rescuing food');
  await expect(page.getByText('1,867.9').first()).toBeVisible();
  await page.goto('/results');
  await page.getByRole('tab', { name: 'S5' }).click();
  await expect(page.getByText('S5 · Perishable cooked meals')).toBeVisible();
  await page.goto('/allocation');
  const before = await page.locator('tbody tr').first().locator('td').last().innerText();
  await page.locator('#g').fill('4');
  await expect(page.locator('tbody tr').first().locator('td').last()).not.toHaveText(before);
  for (const p of ['/system', '/models', '/routing', '/data', '/limitations', '/paper']) {
    const r = await page.goto(p);
    expect(r?.status()).toBe(200);
    await expect(page.locator('h1')).toBeVisible();
  }
});

test('app routes are guarded', async ({ page }) => {
  await page.goto('/app/routes');
  await expect(page).toHaveURL(/\/signin\?next=/);
});

test('recorded mode works without the API and verifies a custody chain in the browser', async ({ page }) => {
  await page.goto('/signin');
  await page.selectOption('#rr', 'dispatcher');
  await page.getByRole('button', { name: 'Open research view' }).click();
  await page.waitForURL(/\/app$/);
  await expect(page.getByText('RECORDED RUN · S1').first()).toBeVisible();
  await expect(page.getByText('291.1 kg')).toBeVisible();
  await page.goto('/app/trace');
  await page.getByRole('button', { name: /^S021/ }).click();
  await page.getByRole('button', { name: 'Re-check chain in this browser' }).click();
  await expect(page.getByText(/chain intact · 4 records/)).toBeVisible();
  // role guard: recorded dispatcher cannot open nothing it should not; donor app is allowed for dispatcher
  await page.goto('/m/driver');
  await expect(page.getByText(/RECORDED ROUTE/)).toBeVisible();
});

test('live flow: donor posts, dispatcher runs pipeline, driver scans, NGO confirms, chain verifies', async ({ browser }) => {
  // 1. Donor posts surplus; Stage 1 shelf-life prediction comes back.
  const donor = await login(browser, 'donor.d03@demo.nourishnet.local', /\/m\/donor/);
  await donor.getByRole('tab', { name: 'Post surplus' }).click();
  await donor.fill('#kg', '42');
  await donor.getByRole('button', { name: /^Post 42 kg/ }).click();
  await expect(donor.getByText(/Model shelf life [\d.]+ h/)).toBeVisible();

  // 2. Dispatcher runs the real pipeline on open donations.
  const disp = await login(browser, 'dispatch@demo.nourishnet.local', /\/app$/);
  await disp.getByRole('button', { name: 'Run pipeline' }).click();
  await expect(disp.getByText(/Run #\d+: pipeline [\d.]+ s on the server/)).toBeVisible({ timeout: 60_000 });
  await expect(disp.getByText(/LIVE RUN #\d+/).first()).toBeVisible();
  let runs = await (await disp.request.get('/api/nn/runs/latest')).json();
  expect(runs.source).toBe('open_donations');
  expect(runs.invariants.mass_conservation).toBe(true);
  let ships: any[] = await (await disp.request.get(`/api/nn/shipments?run_id=${runs.id}`)).json();
  let mine = ships.filter((s) => s.vehicle_id === 'VEH_04');
  if (mine.length === 0) {
    // On a long-lived database the open lots may all go to other vans. Scenario 1
    // always gives van V04 a route, so use a scenario run for the hand-off part.
    await disp.selectOption('#src', '1');
    await disp.getByRole('button', { name: 'Run pipeline' }).click();
    await expect(disp.getByText(/Run #\d+: pipeline [\d.]+ s on the server/)).toBeVisible({ timeout: 60_000 });
    runs = await (await disp.request.get('/api/nn/runs/latest')).json();
    ships = await (await disp.request.get(`/api/nn/shipments?run_id=${runs.id}`)).json();
    mine = ships.filter((s) => s.vehicle_id === 'VEH_04');
  }
  expect(mine.length).toBeGreaterThan(0);
  const target = mine.find((s) => s.ngo_id === 'REC_03') ?? mine[0];
  const payloadOf = async (code: string) => (await (await disp.request.get(`/api/nn/shipments/${code}`)).json()).qr_payload as string;

  // 3. Driver works through the route with the manual-entry fallback until the target is delivered.
  const driver = await login(browser, 'driver.v04@demo.nourishnet.local', /\/m\/driver/);
  await expect(driver.getByText(/LIVE ROUTE/)).toBeVisible();
  for (let i = 0; i < 40; i++) {
    const st = await (await disp.request.get(`/api/nn/shipments/${target.code}`)).json();
    if (st.status === 'DELIVERED') break;
    const codeText = await driver.locator('section span.mono').filter({ hasText: /^R\d+-S\d+$/ }).first().innerText();
    await driver.getByRole('button', { name: /Scan label at (pickup|drop)/ }).click();
    await driver.fill('#manual-code', await payloadOf(codeText));
    await driver.getByRole('button', { name: 'Submit' }).click();
    await expect(driver.getByText(new RegExp(`${codeText}: (picked up|delivered)`))).toBeVisible();
  }
  const delivered = await (await disp.request.get(`/api/nn/shipments/${target.code}`)).json();
  expect(delivered.status).toBe('DELIVERED');

  // 4. NGO confirms receipt (or the dispatcher, if the drop is for another NGO).
  if (target.ngo_id === 'REC_03') {
    const ngo = await login(browser, 'ngo.n03@demo.nourishnet.local', /\/m\/ngo/);
    const row = ngo.locator('li', { hasText: target.code });
    await row.getByRole('button', { name: 'Confirm receipt' }).click();
    await row.getByRole('button', { name: 'Confirm receipt' }).last().click();
    await expect(ngo.getByText(new RegExp(`${target.code} received`))).toBeVisible();
  } else {
    const r = await disp.request.post(`/api/nn/shipments/${target.code}/confirm`, { data: { accepted: true } });
    expect(r.ok()).toBeTruthy();
  }

  // 5. Custody chain: 5 hash-linked records, verified by the API and by the browser.
  const final = await (await disp.request.get(`/api/nn/shipments/${target.code}`)).json();
  expect(final.events.map((e: any) => e.event_type)).toEqual(['POSTED', 'ALLOCATED', 'PICKED_UP', 'DELIVERED', 'RECEIVED']);
  expect(final.chain_ok).toBe(true);
  await disp.goto('/app/trace');
  await disp.getByRole('button', { name: new RegExp(`^${target.code}`) }).click();
  await disp.getByRole('button', { name: 'Re-check chain in this browser' }).click();
  await expect(disp.getByText(/chain intact · 5 records/)).toBeVisible();
  await expect(disp.getByRole('img', { name: new RegExp(`QR hand-off code for ${target.code}`) })).toBeVisible();
});

test('self sign-up waits for approval, then the NGO can sign in', async ({ browser, page }) => {
  const email = `kitchen${Date.now()}@example.org`;
  await page.goto('/signup');
  await page.getByRole('radio', { name: 'NGO / shelter' }).click();
  await page.fill('#name', 'Meena R');
  await page.fill('#email', email);
  await page.fill('#pw', 'Shelter-2026-ok');
  await page.fill('#pw2', 'Shelter-2026-ok');
  await page.fill('#site', 'Riverside night shelter');
  await page.fill('#zone', 'Chromepet');
  await page.locator('.leaflet-container').click({ position: { x: 120, y: 120 } });
  await expect(page.getByText(/^Selected /)).toBeVisible();
  await page.getByLabel(/I confirm the details/).check();
  await page.getByRole('button', { name: 'Submit registration' }).click();
  await expect(page.getByRole('heading', { name: 'Thank you.' })).toBeVisible();

  // cannot sign in yet
  await page.goto('/signin');
  await page.fill('#email', email); await page.fill('#password', 'Shelter-2026-ok');
  await page.click('button[type=submit]');
  await expect(page.locator('form').getByRole('alert')).toContainText('waiting for approval');

  // dispatcher approves
  const disp = await login(browser, 'dispatch@demo.nourishnet.local', /\/app$/);
  await disp.goto('/app/users');
  const row = disp.locator('li', { hasText: email });
  await row.getByRole('button', { name: 'Approve' }).click();
  await expect(disp.getByText(`${email} approved`)).toBeVisible();

  // now the NGO signs in and lands on its app
  await page.fill('#password', 'Shelter-2026-ok');
  await page.click('button[type=submit]');
  await page.waitForURL(/\/m\/ngo/);
});

test('admin adds a driver; temporary password must be changed first', async ({ browser }) => {
  const admin = await login(browser, 'owner@example.org', /\/app$/, 'Owner-pass-2026');
  await admin.goto('/app/users');
  const email = `driver${Date.now()}@example.org`;
  await admin.selectOption('#u-role', 'driver');
  await admin.fill('#u-name', 'New driver');
  await admin.fill('#u-email', email);
  await admin.selectOption('#u-veh', 'VEH_03');
  await admin.getByRole('button', { name: 'Create' }).click();
  const temp = await admin.locator('.select-all').innerText();
  expect(temp.length).toBeGreaterThanOrEqual(14);

  const drv = await login(browser, email, /\/account\?first=1/, temp);
  await expect(drv.getByText(/temporary password/)).toBeVisible();
  await drv.goto('/m/driver');
  await expect(drv).toHaveURL(/\/account\?first=1/);   // blocked until changed
  await drv.fill('#cur', temp); await drv.fill('#npw', 'Driver-2026-new'); await drv.fill('#npw2', 'Driver-2026-new');
  await drv.getByRole('button', { name: 'Save new password' }).click();
  await drv.waitForURL(/\/m\/driver/);
});
