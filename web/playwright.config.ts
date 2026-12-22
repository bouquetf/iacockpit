import { defineConfig, devices } from '@playwright/test';

const isolated = process.env.UI_CONTAINER === '1';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: isolated || process.env.CI ? 1 : undefined,
  reporter: isolated ? [
    ['list'],
    ['html', { outputFolder: '/reports/html', open: 'never' }],
    ['json', { outputFile: '/reports/results.json' }],
  ] : 'html',
  outputDir: isolated ? '/reports/artifacts' : 'test-results',
  updateSnapshots: 'none',
  snapshotPathTemplate: '{testDir}/visual/{arg}{ext}',
  use: {
    baseURL: 'http://localhost:8080',
    trace: isolated ? 'on' : 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
});
