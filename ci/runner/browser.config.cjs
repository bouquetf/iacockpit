const { defineConfig, devices } = require('@playwright/test')

module.exports = defineConfig({
  testDir: './tests',
  testMatch: ['**/accessibility.test.ts', '**/workflow.test.ts', '**/ui.test.ts', '**/release.test.ts'],
  outputDir: '/tmp/results',
  forbidOnly: true,
  workers: 1,
  retries: 0,
  updateSnapshots: 'none',
  snapshotPathTemplate: '{testDir}/visual/{arg}{ext}',
  reporter: [['./reporter.cjs']],
  use: {
    ...devices['Desktop Chrome'],
    baseURL: 'http://127.0.0.1:8080',
    trace: 'on',
  },
})
