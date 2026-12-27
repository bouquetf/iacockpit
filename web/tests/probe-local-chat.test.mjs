import process from 'node:process'
import { afterEach, expect, test, vi } from 'vitest'
import { execFileSync } from 'node:child_process'
import { writeFile } from 'node:fs/promises'
import { chromium } from '@playwright/test'

vi.mock('node:child_process', () => {
  const api = { execFile: vi.fn(), execFileSync: vi.fn() }
  return { ...api, default: api }
})
vi.mock('node:fs/promises', () => {
  const api = { mkdir: vi.fn(), writeFile: vi.fn() }
  return { ...api, default: api }
})
vi.mock('@playwright/test', () => {
  const api = { chromium: { launch: vi.fn() } }
  return { ...api, default: api }
})

afterEach(() => {
  vi.unstubAllGlobals()
  vi.resetAllMocks()
  vi.resetModules()
})

const marker = 'PrivateProbeSentinel034'
const appLog = 'local-chat status=200 elapsedMs=15\n'.repeat(4)
const runnerLog = 'offloaded 0/24 layers to GPU\nCPU model buffer size = 100 MiB\n'

async function run({ status = 200, timeout = false, answer = 'Bonjour', app = appLog, runner = runnerLog } = {}) {
  const cli = Object.create(process, {
    argv: { value: ['node', 'probe-local-chat.mjs', '--isolated-offline'] },
    exitCode: { value: 0, writable: true },
  })
  vi.stubGlobal('process', cli)
  let sent = false
  const model = 'ai/qwen3-coder:latest'
  execFileSync.mockImplementation((_, args) => {
    if (args.includes('port')) return '127.0.0.1:18034'
    if (args.includes('list')) return model + ' loaded'
    if (args.includes('ps')) return sent ? 'MODEL\n' + model + ' running' : 'MODEL'
    if (!args.includes('logs')) throw new Error('Unexpected command')
    if (!sent) return 'history\n'
    const data = args.includes('app') ? app : runner
    if (data === null) throw new Error(marker)
    return data.startsWith('rotated') ? data : 'history\n' + data
  })
  const page = {
    route: vi.fn(), goto: vi.fn(), getByText: () => ({ press: vi.fn(), waitFor: vi.fn() }),
    locator: () => page, getByLabel: () => ({ fill: vi.fn() }),
    getByRole: () => ({ press: () => { sent = true } }),
    waitForResponse: async () => {
      if (timeout) throw new Error(marker)
      return { finished: vi.fn(), status: () => status, json: () => ({ model, answer }) }
    },
  }
  chromium.launch.mockResolvedValue({ version: () => 'test', newPage: () => page, close: vi.fn() })
  await import('../scripts/probe-local-chat.mjs')
  const json = writeFile.mock.calls[0][1]
  expect(json).not.toContain(marker)
  const report = JSON.parse(json)
  expect(cli.exitCode).toBe(report.passed ? 0 : 1)
  return report
}

test.each([{ status: 503 }, { timeout: true }, { answer: 'wrong' }])(
  'checks both traces after %j', async failure => {
    expect(await run({ ...failure, runner: marker })).toMatchObject({
      passed: false, traces: { app: 'absent', runner: 'detected' },
    })
  },
)

test('requires both trace checks for success', async () => {
  expect(await run()).toMatchObject({ passed: true, traces: { app: 'absent', runner: 'absent' } })
})

test('still checks the runner when application logs are unavailable', async () => {
  expect(await run({ app: null, runner: marker })).toMatchObject({
    passed: false, traces: { app: 'not-verified', runner: 'detected' },
  })
})

test('distinguishes rotation from a missing marker', async () => {
  expect(await run({ app: marker, runner: 'rotated' })).toMatchObject({
    passed: false, traces: { app: 'detected', runner: 'rotated' },
  })
})

test('reports a leak even in the retained portion of a rotated log', async () => {
  expect(await run({ runner: 'rotated' + marker })).toMatchObject({
    passed: false, traces: { app: 'absent', runner: 'detected' },
  })
})

test('does not claim absence without fresh evidence after a timeout', async () => {
  expect(await run({ timeout: true, runner: '', app: '' })).toMatchObject({
    passed: false, traces: { app: 'not-verified', runner: 'not-verified' },
  })
})

test('does not turn a failed request into a pass when both traces are clean', async () => {
  expect(await run({ status: 503 })).toMatchObject({
    passed: false, requests: [{ status: 503 }], traces: { app: 'absent', runner: 'absent' },
  })
})
