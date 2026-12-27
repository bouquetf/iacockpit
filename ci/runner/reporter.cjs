// Emit only bounded counters and identifiers. Keep raw traces, DOM and requests in tmpfs.
const { createHash } = require('node:crypto')
const { readFileSync, statSync, writeFileSync } = require('node:fs')
const { basename } = require('node:path')

const axe = require('./node_modules/axe-core')
const knownRules = new Set(axe.getRules().map(rule => rule.ruleId))

module.exports = class PackageReporter {
  cases = []
  onBegin(_config, suite) {
    this.tests = suite.allTests()
  }

  onTestEnd(test, result) {
    const audits = result.attachments.filter(a => a.name.endsWith('-axe')).map(a => {
      const { incomplete, violations } = JSON.parse(a.body || readFileSync(a.path))
      const rules = incomplete.map(rule => knownRules.has(rule.id) ? rule.id : null)
      return { state: a.name.slice(0, -4), violations: violations.length, incomplete: incomplete.length, rules }
    })
    const trace = result.attachments.find(a => a.name === 'trace')
    const focus = result.attachments.find(a => a.name === 'save-focus')
    const assertion = result.steps.find(s => s.error && s.category === 'expect')?.title || ''
    const kind = ['toEqual', 'toBeVisible', 'toBeFocused', 'toBeDisabled', 'toHaveText', 'toHaveValue',
      'toHaveLength', 'toHaveScreenshot', 'toContainText', 'toMatchObject', 'toBe'].find(name => assertion.includes(name))
    const categories = { expect: 'E', hook: 'H', 'pw:api': 'P', 'test.step': 'T', attach: 'A', fixture: 'F' }
    const sequence = result.steps.map(step => categories[step.category] || 'X').join('')
    this.cases.push({
      suite: basename(test.location.file).split('.')[0],
      index: this.tests.indexOf(test),
      line: result.error?.location?.line || test.location.line,
      assertion: kind || null,
      ...(focus ? { saveFocus: (focus.body || readFileSync(focus.path)).toString() } : {}),
      durationMs: result.duration,
      status: result.status,
      traceBytes: trace?.path ? statSync(trace.path).size : 0,
      trace: sequence.slice(0, 256),
      traceSha256: trace?.path ? createHash('sha256').update(readFileSync(trace.path)).digest('hex') : null,
      steps: result.steps.length,
      id: createHash('sha256').update(test.title).digest('hex'),
      audits,
    })
  }

  onEnd(result) {
    writeFileSync('/tmp/ui.json', JSON.stringify({
      playwright: require('@playwright/test/package.json').version,
      axe: axe.version,
      adapter: require('./node_modules/@axe-core/playwright/package.json').version,
      status: result.status,
      expected: this.tests.length,
      cases: this.cases,
    }))
  }
}
