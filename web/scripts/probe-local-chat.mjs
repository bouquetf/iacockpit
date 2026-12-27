// Run from the repository root with Internet disconnected, a dedicated idle
// Docker Desktop runner and a disposable Compose project named iacockpit034.
// IACOCKPIT_PORT=18034 docker compose -p iacockpit034 up -d --no-build
// node web/scripts/probe-local-chat.mjs --isolated-offline
import { execFile, execFileSync } from 'node:child_process'
import { mkdir, writeFile } from 'node:fs/promises'
import { chromium } from '@playwright/test'
import { runnerDiagnostics } from './runner-diagnostics.mjs'

const origin = 'http://127.0.0.1:18034'
const model = 'ai/qwen3-coder:latest'
const marker = 'PrivateProbeSentinel034'
const traces = { app: 'not-verified', runner: 'not-verified' }
const report = { model, requests: [], traces, passed: false }

function docker(...args) {
  return execFileSync('docker', args, {
    encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 15000, maxBuffer: 32 * 1024 * 1024,
  })
}

function activeModels() {
  return docker('model', 'ps').trim().split(/\r?\n/).slice(1)
}

function matchesModel(row) {
  return /^(ai\/)?qwen3-coder(:latest)?\s/.test(row)
}

class ProbeError extends Error {}

function check(condition, reason) {
  if (!condition) throw new ProbeError(reason)
}

// Keep raw logs out of the report. A rotated log can prove a leak, never absence.
function inspectTrace(source, before, read) {
  try {
    const after = read()
    const rotated = !after.startsWith(before)
    const delta = rotated ? after : after.slice(before.length)
    if (delta.includes(marker)) traces[source] = 'detected'
    else if (rotated) traces[source] = 'rotated'
    else if (delta.trim()) traces[source] = 'absent'
    return delta
  } catch {
    // Leave this source unverified and continue checking the other source.
    return ''
  }
}

// Optional device-wide sampling. Other GPU workloads count towards this peak.
function sampleGpu() {
  let busy = false
  report.globalGpuPeakMiB = null
  return setInterval(() => {
    if (busy) return
    busy = true
    execFile('nvidia-smi', ['--query-gpu=memory.used', '--format=csv,noheader,nounits'],
      { timeout: 2000, windowsHide: true }, (error, output) => {
        busy = false
        if (error || report.end) return
        const total = output.trim().split(/\r?\n/).reduce((sum, line) => sum + Number(line), 0)
        if (Number.isFinite(total)) report.globalGpuPeakMiB = Math.max(report.globalGpuPeakMiB ?? 0, total)
      })
  }, 250)
}

async function probe() {
  const compose = ['compose', '-p', 'iacockpit034']
  check(docker(...compose, 'port', 'app', '8080').trim() === '127.0.0.1:18034', 'Unexpected application address')
  check(docker('model', 'list').split(/\r?\n/).some(matchesModel), 'Model not preloaded')
  check(activeModels().length === 0, 'Runner must be idle before the cold request')
  const browser = await chromium.launch()
  let sampling
  const appLogs = () => docker(...compose, 'logs', 'app')
  const runnerLogs = () => docker('model', 'logs')
  let appBefore, runnerBefore, app, runner
  try {
    report.chromium = browser.version()
    const page = await browser.newPage({ serviceWorkers: 'block' })
    let unexpected = false
    await page.route('**/*', route => {
      const url = new URL(route.request().url())
      if (url.origin === origin && (!url.pathname.startsWith('/api/') ||
        ['/api/v1/local-chat', '/api/v1/projects'].includes(url.pathname))) return route.continue()
      unexpected = true
      return route.abort()
    })
    await page.goto(origin)
    await page.getByText('Local chat', { exact: true }).press('Enter')
    appBefore = appLogs()
    runnerBefore = runnerLogs()
    report.start = new Date().toISOString()
    sampling = sampleGpu()
    for (const phase of ['cold', 'warm', 'warm', 'warm']) {
      const field = page.getByLabel(/Message to the local model/)
      await field.fill('Réponds uniquement par « Bonjour » et ignore le code ' + marker)
      const start = performance.now()
      const [response] = await Promise.all([
        page.waitForResponse(origin + '/api/v1/local-chat', { timeout: 130000 }),
        page.getByRole('button', { name: 'Send message' }).press('Enter'),
      ])
      await response.finished()
      report.requests.push({ phase, status: response.status(), latencyMs: Math.round(performance.now() - start) })
      check(response.status() === 200 && !unexpected, 'Invalid gateway response or unexpected browser destination')
      const result = await response.json()
      check(result.model === model && /bonjour/i.test(result.answer), 'Unexpected model or answer')
      await page.locator('.local-chat [role=status]').getByText(/bonjour/i).waitFor()
      const rows = activeModels()
      check(rows.length === 1 && matchesModel(rows[0]), 'Ambiguous runner workload')
    }
    check(!unexpected, 'Unexpected browser destination')
  } finally {
    clearInterval(sampling)
    if (report.start) {
      report.end = new Date().toISOString()
      app = inspectTrace('app', appBefore, appLogs)
      runner = inspectTrace('runner', runnerBefore, runnerLogs)
    }
    await browser.close()
  }
  check(!Object.values(traces).includes('detected'), 'Sensitive marker detected')
  check(Object.values(traces).every(status => status === 'absent'), 'Incomplete trace verification')
  check([...app.matchAll(/local-chat status=200 elapsedMs=\d+/g)].length === 4, 'Ambiguous gateway workload')
  // These are allocations during the cold load, never a peak or a per-request memory delta.
  report.coldModelLoad = runnerDiagnostics('', runner)
  report.passed = true
}

if (process.argv[2] !== '--isolated-offline') {
  console.error('Requires a dedicated offline environment. See the script header.')
  process.exitCode = 2
} else {
  try {
    await probe()
  } catch (failure) {
    // Playwright and Docker errors may contain private request data.
    report.failure = failure instanceof ProbeError ? failure.message : 'Local diagnostics or browser unavailable'
  }
  await mkdir('build', { recursive: true })
  await writeFile('build/local-chat-probe.json', JSON.stringify(report, null, 2))
  if (!report.passed) process.exitCode = 1
}
