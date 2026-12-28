import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { projectApi } from '@/api'
import { ProjectTracking } from '@/components/ProjectTracking'
import type { TrackingSnapshot, TrackingStory } from '@/generated'

const projectId = '00000000-0000-0000-0000-000000000062'
const start = Date.UTC(2026, 11, 27)
const first: TrackingStory = {
  plan: { id: '001', criteria: ['a'], dependencies: [], milestones: ['Wave 2'], tasks: ['001'] },
  cycle: '001', attempt: 1, revision: 'a'.repeat(40), receipts: ['001'], completed: ['001'],
  verdict: 'GO', integrated: false, evidence: [{ name: 'plan', digest: 'c'.repeat(64) }],
  preview: 'https://preview.example.org/test/', expiresAt: start + 3000,
}
const second: TrackingStory = {
  plan: { id: '002', criteria: [], dependencies: ['001'], milestones: [] },
  receipts: [], completed: [], evidence: [],
}
const snapshot: TrackingSnapshot = {
  projectId, collectedAt: start, baselineAt: start - 5000,
  baseline: [{ ...first.plan, milestones: ['Wave 1'] }, { ...second.plan, id: '003' }],
  stories: [first, second],
}
const sync = () => vi.spyOn(projectApi, 'apiV1ProjectsProjectIdTrackingGet')
const advance = async (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms) })

beforeEach(() => {
  vi.useFakeTimers()
  vi.setSystemTime(start)
})
afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

async function open() {
  render(<ProjectTracking projectId={projectId} />)
  fireEvent.click(screen.getByRole('button', { name: 'Story tracking' }))
  await advance(0)
  const button = screen.getByRole('button', { name: /#001/ })
  button.focus()
  fireEvent.click(button)
  return button
}

it('keeps focus and announces the merge once within the polling budget', async () => {
  const merged = { ...snapshot, collectedAt: start + 5000, stories: [{ ...first, integrated: true }, second] }
  const read = sync().mockResolvedValueOnce(snapshot).mockResolvedValueOnce(merged)
    .mockResolvedValueOnce({ ...merged, collectedAt: start + 10000 }).mockResolvedValue(snapshot)
  const button = await open()
  expect(button).toHaveTextContent('Deferred')
  expect(screen.getByText('Removed #003')).toBeVisible()
  expect(screen.getByText('#002 · Added')).toBeVisible()
  expect(screen.getByText(/0\/\? tasks/)).toHaveTextContent('Resolve dependencies')
  const live = screen.getByText(/Finished 1\/2/)
  expect(live).toHaveTextContent('Validated 1/2 · Integrated 0/2 · Blocked 1/2')
  expect(screen.getByRole('link', { name: /Open test/ })).toBeVisible()
  await advance(3000)
  expect(screen.queryByRole('link', { name: /Open test/ })).toBeNull()
  expect(screen.getByText('Test expired')).toBeVisible()
  const changed = vi.fn()
  const observer = new MutationObserver(changed)
  observer.observe(live, { characterData: true, childList: true, subtree: true })
  await advance(2000)
  expect(live).toHaveTextContent('Integrated 1/2 · Blocked 0/2')
  expect(Date.now() - start).toBeLessThanOrEqual(6000)
  await advance(10000)
  expect(changed).toHaveBeenCalledTimes(1)
  observer.disconnect()
  expect(live).toHaveTextContent('Integrated 1/2')
  expect(button).toHaveFocus()
  expect(screen.getAllByRole('button', { name: /#001/ })).toHaveLength(1)
  expect(read).toHaveBeenCalledTimes(4)
})

it('keeps an unbound verdict on the cycle across CI updates but clears it on retry', async () => {
  const unbound: TrackingStory = {
    plan: first.plan, cycle: '001', attempt: 1, baseRevision: first.revision,
    completed: [], evidence: [], receipts: [], cycleVerdict: 'GO_WITH_RESERVATIONS',
  }
  const candidate = { ...unbound, revision: first.revision, checks: 'PASSED', integrated: false }
  const read = sync()
  const updates: TrackingStory[] = [
    { ...unbound, receipts: ['001'], evidence: [{ name: 'result', digest: 'c'.repeat(64) }] },
    candidate, candidate, unbound,
    { ...unbound, attempt: 2, cycleVerdict: undefined, revision: 'b'.repeat(40), checks: 'PENDING' },
  ]
  updates.forEach((story, index) => read.mockResolvedValueOnce({
    ...snapshot, collectedAt: start + index * 5000, stories: [story, second],
  }))
  const row = await open()
  const live = screen.getByText(/Finished 0\/2/)
  const verdict = 'Cycle verdict · GO with reservations (revision unconfirmed)'
  expect(live).toHaveTextContent(verdict)
  fireEvent.click(screen.getByText('View result evidence'))
  expect(screen.getByText(verdict)).toBeVisible()
  for (const revision of [first.revision, first.revision, 'Unknown']) {
    await advance(5000)
    expect(screen.getByText(/Cycle 001 · Attempt 1/)).toHaveTextContent('Candidate revision · ' + revision)
    expect(live).toHaveTextContent(verdict)
    expect(live).toHaveTextContent('Validated 0/2 · Integrated 0/2 · Blocked 1/2')
    expect(screen.getByText(/Candidate verdict · Unknown/)).toHaveTextContent(verdict)
    expect(row).toHaveTextContent('Verify candidate revision')
    expect(row).toHaveFocus()
    expect(screen.queryByText('View result evidence')).toBeNull()
    expect(screen.queryByRole('link', { name: /Open test/ })).toBeNull()
  }
  await advance(5000)
  expect(live).toHaveTextContent('Attempt 2')
  expect(row).toHaveTextContent('Await checks')
  expect(document.body).not.toHaveTextContent('Cycle verdict')
})

it('marks a disconnected snapshot stale, resyncs and purges it after revocation', async () => {
  sync().mockResolvedValueOnce(snapshot).mockRejectedValueOnce(new Error('secret-marker'))
    .mockRejectedValueOnce({}).mockRejectedValueOnce({})
    .mockResolvedValueOnce({ ...snapshot, collectedAt: start + 20000,
      stories: [{ ...first, attempt: 2, revision: 'b'.repeat(40), preview: undefined, expiresAt: undefined }] })
    .mockRejectedValueOnce({ response: { status: 403 } }).mockRejectedValue({})
  await open()
  await advance(15000)
  expect(screen.getByText(/Connection lost/)).toHaveTextContent('Stale data')
  expect(screen.getByText(/Cycle 001 · Attempt 1/)).toBeVisible()
  expect(document.body).not.toHaveTextContent('secret-marker')
  await advance(5000)
  expect(screen.getByText(/Cycle 001 · Attempt 2/)).toBeVisible()
  expect(screen.queryByText(/Stale data/)).toBeNull()
  expect(screen.queryByRole('link', { name: /Open test/ })).toBeNull()
  await advance(5000)
  expect(screen.getByText(/Tracking unavailable/)).toHaveFocus()
  await advance(5000)
  expect(document.body).not.toHaveTextContent('b'.repeat(40))
  expect(screen.queryByText(/#001/)).toBeNull()
})

it('separates the plan base, candidate and integration and exposes safe evidence excerpts', async () => {
  const story = { ...first, baseRevision: 'c'.repeat(40), integrationRevision: 'd'.repeat(40),
    integrated: true, evidence: [{ name: 'task-001', digest: 'e'.repeat(64), mentions: ['Gradle', 'axe'] }] }
  sync().mockResolvedValueOnce({ ...snapshot, stories: [story] })
    .mockResolvedValue({ ...snapshot, collectedAt: start + 5000,
      stories: [{ ...first, integrated: undefined }] })
  await open()
  const revisions = screen.getByText(/Cycle 001/)
  expect(revisions).toHaveTextContent('Plan base · ' + story.baseRevision)
  expect(revisions).toHaveTextContent('Candidate revision · ' + first.revision)
  expect(revisions).toHaveTextContent('Integration evidence revision · ' + story.integrationRevision)
  fireEvent.click(screen.getByText('View task-001 evidence'))
  expect(screen.getByText('Tools mentioned · Gradle, axe')).toBeVisible()
  await advance(5000)
  expect(screen.getByText(/Delivery · Unknown/)).toHaveTextContent('Verify integration')
  expect(screen.queryByText(/Tools mentioned/)).toBeNull()
})

it('unmounts sensitive data and aborts outstanding reads on a project switch', async () => {
  const read = sync().mockResolvedValueOnce(snapshot).mockReturnValue(new Promise(() => {}))
  const { rerender } = render(<ProjectTracking key={projectId} projectId={projectId} />)
  fireEvent.click(screen.getByRole('button'))
  await advance(5000)
  const request = read.mock.calls[1][1] as RequestInit
  expect(request.signal?.aborted).toBe(false)
  rerender(<ProjectTracking key="other" projectId="other" />)
  expect(request.signal?.aborted).toBe(true)
  expect(screen.queryByText(/#001/)).toBeNull()
})
