import { test, expect } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
import { randomUUID } from 'node:crypto'
import { rename, unlink, writeFile } from 'node:fs/promises'
import type { TrackingSnapshot, TrackingStory } from '@/generated'

for (const width of [1280, 1440, 412]) {
  test('tracks two stories without mutations at ' + width, async ({ page }, info) => {
    test.setTimeout(65000)
    expect(process.env.UI_CONTAINER, 'Seed only the isolated stack').toBe('1')
    await page.setViewportSize({ width, height: 800 })
    const name = 'Tracking ' + randomUUID()
    const created = await page.request.post('/api/v1/projects', {
      headers: { 'Idempotency-Key': randomUUID() }, data: { name },
    })
    expect(created.status()).toBe(201)
    const projectId: string = (await created.json()).id
    const path = '/api/v1/projects/' + projectId + '/tracking'
    const target = '/faults/' + projectId + '.json'
    const revision = 'a'.repeat(40)
    const preview = 'https://preview.example.org/' + projectId + '/001/001/1/' + revision + '/'
    const first: TrackingStory = {
      plan: { id: '001', criteria: ['c'.repeat(64)], dependencies: [], tasks: ['001'], milestones: ['Wave 2'] },
      cycle: '001', attempt: 1, revision, completed: ['001'], receipts: ['001'], verdict: 'GO',
      integrated: false, checks: 'PASSED', preview, expiresAt: Date.now() + 60000,
      evidence: [{ name: 'task-001', digest: 'd'.repeat(64) }],
    }
    const blocked: TrackingStory = {
      plan: { id: '002', dependencies: ['001'], criteria: [], milestones: [] },
      completed: [], receipts: [], evidence: [],
    }
    const baselineAt = Date.now() - 60000
    async function publish(story: TrackingStory, collectedAt = Date.now()) {
      const snapshot: TrackingSnapshot = {
        projectId, baselineAt, collectedAt, stories: [story, blocked],
        baseline: [{ ...first.plan, milestones: ['Wave 1'] }, blocked.plan],
      }
      await writeFile(target + '.tmp', JSON.stringify(snapshot))
      await rename(target + '.tmp', target)
    }

    const mutations: string[] = []
    page.on('request', request => {
      if (request.method() !== 'GET') mutations.push(request.method())
    })
    const cycle: TrackingStory = {
      plan: first.plan, cycle: '001', attempt: 1, baseRevision: revision, cycleVerdict: 'GO_WITH_RESERVATIONS',
      completed: [], receipts: [], evidence: [], integrated: false,
    }
    await publish(cycle)
    await page.goto('/')
    await page.getByRole('button', { name, exact: true }).press('Enter')
    await page.getByRole('button', { name: 'Story tracking' }).press('Enter')
    const panel = page.getByRole('region', { name: 'Story tracking' })
    const row = panel.getByRole('button', { name: /#001/ })
    // Wait for the first asynchronous snapshot before entering the story list.
    await expect(row).toBeVisible()
    await page.getByRole('button', { name: 'Story tracking' }).focus()
    await page.keyboard.press('Tab')
    await expect(row).toBeFocused()
    await page.keyboard.press('Enter')
    await expect(panel).toContainText('Deferred')
    const details = panel.locator('.tracking-details')
    const cycleVerdict = 'Cycle verdict · GO with reservations (revision unconfirmed)'
    await expect(details).toContainText(cycleVerdict)
    await expect(details).toContainText('Candidate revision · Unknown')
    await publish({ ...cycle, revision, checks: 'PASSED' })
    await expect(details).toContainText('Candidate revision · ' + revision, { timeout: 6000 })
    await expect(details).toContainText(cycleVerdict)
    await expect(details).toContainText('Candidate verdict · Unknown')
    await expect(row).toContainText('Verify candidate revision')
    await expect(row).toBeFocused()
    await expect(panel).toContainText('Validated 0/2 · Integrated 0/2 · Blocked 1/2')
    await expect(panel.getByRole('link', { name: /Open test/ })).toHaveCount(0)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)

    await publish(first)
    await expect(details).toContainText('Candidate verdict · GO', { timeout: 6000 })
    await expect(panel).not.toContainText('Cycle verdict')
    await expect(panel).toContainText('Validated 1/2 · Integrated 0/2 · Blocked 1/2')
    const link = panel.getByRole('link', { name: /Open test/ })
    await expect(link).toHaveAttribute('href', preview)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
    const { violations } = await new AxeBuilder({ page }).include('.tracking').analyze()
    expect(violations).toEqual([])

    const merged = { ...first, integrated: true }
    const start = Date.now()
    await publish(merged)
    await expect(panel).toContainText('Integrated 1/2 · Blocked 0/2', { timeout: 6000 })
    const elapsed = Date.now() - start
    await info.attach('tracking-latency', { body: String(elapsed), contentType: 'text/plain' })
    expect(elapsed).toBeLessThanOrEqual(6000)
    await expect(row).toBeFocused()

    const retry = { ...first, revision: 'b'.repeat(40), attempt: 2, verdict: undefined }
    await publish(retry)
    const response = await page.request.get(path)
    expect(response.status()).toBe(200)
    expect(await response.text()).not.toContain(preview)
    await expect(panel).toContainText('Attempt 2', { timeout: 6000 })
    await expect(panel).not.toContainText('GO')
    await expect(panel).toContainText('Validated 0/2')
    await expect(link).toHaveCount(0)

    await publish(first, baselineAt)
    await page.waitForResponse(r => r.url().endsWith(path))
    await expect(panel).toContainText('Attempt 2')
    await writeFile(target, '{')
    await expect(panel).toContainText('Connection lost', { timeout: 6000 })
    await expect(row).toHaveCount(1)
    await publish({ ...retry, preview: preview.replace('/1/' + revision, '/2/' + retry.revision), expiresAt: Date.now() - 1 })
    await expect(panel).toContainText('Test expired', { timeout: 6000 })
    await expect(link).toHaveCount(0)
    await expect(row).toBeFocused()
    const denial = '/faults/deny-' + projectId
    await writeFile(denial, '', { flag: 'wx' })
    try {
      expect((await page.request.get(path)).status()).toBe(403)
      await expect(panel).toContainText('Tracking unavailable', { timeout: 6000 })
      await expect(row).toHaveCount(0)
    } finally {
      await unlink(denial)
    }

    const projects = await page.request.get('/api/v1/projects')
    expect(projects.status()).toBe(200)
    expect(await projects.json()).toContainEqual(expect.objectContaining({ id: projectId }))
    expect(mutations).toEqual([])
  })
}
