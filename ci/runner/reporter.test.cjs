// Run with node --test reporter.test.cjs in the runner layout used by browser.py.
const assert = require('node:assert/strict')
const { test } = require('node:test')
const fs = require('node:fs')

test('a failed test keeps its suite index and bounded evidence without exposing its title', context => {
  let output
  context.mock.method(fs, 'writeFileSync', (path, data) => {
    assert.equal(path, '/tmp/ui.json')
    output = data
  })
  const Reporter = require('./reporter.cjs')
  const reporter = new Reporter()
  const item = { title: 'private title', location: { file: '/tests/release.test.ts', line: 42 } }
  reporter.onBegin({}, { allTests: () => [{}, item] })
  reporter.onTestEnd(item, {
    status: 'failed',
    duration: 17,
    attachments: [{
      name: 'initial-axe',
      body: Buffer.from(JSON.stringify({ incomplete: [{ id: 'unknown-rule' }], violations: [] })),
    }],
    steps: [{ category: 'expect', error: {}, title: 'expect.toBeVisible' }],
  })
  reporter.onEnd({ status: 'failed' })

  assert.ok(!output.includes(item.title))
  const report = JSON.parse(output)
  assert.equal(report.expected, 2)
  assert.equal(report.status, 'failed')
  assert.equal(report.cases.length, 1)
  const evidence = report.cases[0]
  assert.equal(evidence.index, 1)
  assert.equal(evidence.suite, 'release')
  assert.equal(evidence.assertion, 'toBeVisible')
  assert.deepEqual(evidence.audits, [{ state: 'initial', violations: 0, incomplete: 1, rules: [null] }])
})
