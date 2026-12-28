const assert = require('node:assert/strict')
const { createRequire } = require('node:module')
const web = createRequire(require.resolve('../web/package.json'))
const { chromium, expect } = web('@playwright/test')
const { AxeBuilder } = web('@axe-core/playwright')

async function audit(page) {
  const { violations } = await new AxeBuilder({ page }).analyze()
  assert.deepEqual(violations.map(item => item.id), [])
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth))
}

async function probe(browser, dashboard, attempt, revision, sentinel) {
  const context = await browser.newContext({ viewport: { width: 320, height: 800 } })
  const page = await context.newPage()
  await page.goto(dashboard)
  await audit(page)
  const reports = page.getByRole('link', { name: 'Reports for attempt ' + attempt })
  for (let index = 0; index < 12; index++) {
    await page.keyboard.press('Tab')
    if (await reports.evaluate(element => element === document.activeElement)) break
  }
  await expect(reports).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.locator('pre')).toContainText('Build PASS')
  await audit(page)
  await page.keyboard.press('Tab')
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: /Open TEST/ })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('region', { name: 'Test deployment' }))
    .toContainText('TEST · Attempt ' + attempt + ' · SHA ' + revision)
  await expect(page.getByText(sentinel, { exact: true })).toBeVisible()
  await audit(page)
  await context.close()
  console.log('Keyboard and axe passed for', sentinel)
}

async function run() {
  const browser = await chromium.launch()
  try {
    const [dashboard, ...args] = process.argv.slice(2)
    while (args.length) await probe(browser, dashboard, ...args.splice(0, 3))
  } finally {
    await browser.close()
  }
}
run().catch(error => { console.error(error); process.exitCode = 1 })
