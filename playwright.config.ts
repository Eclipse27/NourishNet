import { defineConfig } from '@playwright/test';

// Starts a fresh API (temporary SQLite DB) and the built web app, then runs e2e/.
// Run: npm run build && npx playwright test --trace off
const API_PORT = Number(process.env.E2E_API_PORT || 8010);
const WEB_PORT = Number(process.env.E2E_WEB_PORT || 3010);
const SECRET = 'e2e-secret-0123456789abcdef0123456789abcdef';

export default defineConfig({
  testDir: './e2e',
  timeout: 120_000,
  workers: 1,
  reporter: [['list']],
  use: { baseURL: `http://localhost:${WEB_PORT}`, trace: 'off', viewport: { width: 1360, height: 900 } },
  webServer: [
    {
      command: `rm -f test-results/e2e.db && mkdir -p test-results && python -m uvicorn api.main:app --port ${API_PORT}`,
      url: `http://localhost:${API_PORT}/health`,
      env: { DATABASE_URL: 'sqlite:///./test-results/e2e.db', JWT_SECRET: SECRET, CORS_ORIGINS: `http://localhost:${WEB_PORT}`,
        SEED_DEMO_ACCOUNTS: 'true', ADMIN_EMAIL: 'owner@example.org', ADMIN_PASSWORD: 'Owner-pass-2026' },
      reuseExistingServer: false,
      timeout: 120_000,
    },
    {
      command: `npx next start -p ${WEB_PORT}`,
      url: `http://localhost:${WEB_PORT}/`,
      env: { NOURISHNET_API_URL: `http://localhost:${API_PORT}`, JWT_SECRET: SECRET, COOKIE_INSECURE: '1' },
      reuseExistingServer: false,
      timeout: 120_000,
    },
  ],
});
