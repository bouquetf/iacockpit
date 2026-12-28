// Run inside the isolated browser container via tools/verify_project_profiles.py.
import { chromium, expect } from '@playwright/test'
import { AxeBuilder } from '@axe-core/playwright'
import { log } from 'node:console'
import { once } from 'node:events'
import { createServer } from 'node:http'
import process from 'node:process'
import { URL } from 'node:url'

const button = (root, name) => root.getByRole('button', { name, exact: true })
const workflow = root => root.getByRole('combobox', { name: 'Workflow profile' })

async function focused(control) {
  await expect(control).toBeFocused()
  await expect(control).toBeInViewport()
  await expect(control).toBeVisible()
  expect(await control.evaluate(element => {
    const style = element.ownerDocument.defaultView.getComputedStyle(element)
    return element.matches(':focus-visible') && parseFloat(style.outlineWidth) > 0
      && !['none', 'hidden'].includes(style.outlineStyle) && style.outlineColor !== 'rgba(0, 0, 0, 0)'
  })).toBe(true)
}

async function tab(page, control, key = 'Tab') {
  await page.keyboard.press(key)
  await focused(control)
}

async function audit(page, width, state) {
  expect(await page.locator('html').evaluate(root => root.scrollWidth)).toBeLessThanOrEqual(width)
  const { violations, incomplete, passes } = await new AxeBuilder({ page })
    .include('main').analyze()
  // Keep the targets and reasons for manual review without logging page content.
  log(width, state, 'axe incomplete', JSON.stringify(incomplete.map(rule => ({
    id: rule.id, nodes: rule.nodes.map(node => [node.target, node.failureSummary]),
  }))))
  expect(violations.map(rule => [rule.id, rule.nodes.map(node => node.target)])).toEqual([])
  const ratios = passes.find(rule => rule.id === 'color-contrast')?.nodes
    .flatMap(node => node.any.map(check => Number(check.data?.contrastRatio))).filter(Number.isFinite) ?? []
  log(width, state, 'minimum text contrast', Math.min(...ratios))
  expect(ratios.length).toBeGreaterThan(0)
  expect(Math.min(...ratios)).toBeGreaterThanOrEqual(4.5)
}

// Hold the first browser submission until the pending state has been observed.
// Only this refusal is simulated. The retry must go through the real gateway.
async function refuse(page, url, method, submit, controls, pending, payload, moveFocusTo) {
  const attempts = []
  const record = request => {
    if (new URL(request.url()).pathname === url && request.method() === method) {
      attempts.push(request.postDataJSON())
    }
  }
  page.on('request', record)
  const gate = Promise.withResolvers()
  await page.route(url, async route => {
    if (route.request().method() !== method) return route.continue()
    await gate.promise
    await route.fulfill({ status: 400 })
  })
  try {
    if (moveFocusTo) await submit.click()
    else await page.keyboard.press('Enter')
    await expect(pending).toBeVisible()
    for (const control of controls) await expect(control).toBeDisabled()
    await page.keyboard.press('Enter')
    await expect.poll(() => attempts).toEqual([payload])
    if (moveFocusTo) await moveFocusTo.click()
  } finally {
    gate.resolve()
  }
  await expect(page.getByRole('alert')).toContainText(/profile/)
  await expect(submit).toBeEnabled()
  await page.unroute(url)
  expect(attempts).toEqual([payload])
  if (moveFocusTo) {
    page.off('request', record)
    await expect(moveFocusTo).toBeFocused()
    return
  }
  return () => {
    page.off('request', record)
    expect(attempts).toEqual([payload, payload])
  }
}

async function exercise(page, width, name, first, second, path, read) {
  await page.setViewportSize({ width, height: 900 })
  await page.goto('/')
  const keyboard = page.keyboard
  const list = page.getByRole('navigation', { name: 'Project list' })
  await expect(button(list, 'Historical')).toBeVisible()
  for (const project of await list.getByRole('button').all()) await tab(page, project)
  const input = page.getByRole('textbox', { name: 'Project Name', exact: true })
  const select = workflow(page)
  const create = button(page, 'Create Project')
  await tab(page, input)
  await keyboard.type(name)
  await expect(select).toBeEnabled()
  await tab(page, select)
  await keyboard.press('ArrowDown')
  await expect(select).toHaveValue(first)
  await tab(page, create)
  await audit(page, width, 'create')
  const checkCreate = await refuse(page, path, 'POST', create, [input, select, button(page, 'Creating...')],
    button(page, 'Creating...'), { name, profileRevision: first })
  await expect(input).toHaveValue(name)
  await expect(select).toHaveValue(first)
  await expect(page.getByRole('alert')).toContainText('choose an available profile')
  await audit(page, width, 'create refused')
  await focused(create)
  log(width, 'create focus restored after refusal')
  await tab(page, select, 'Shift+Tab')
  await tab(page, create)
  await keyboard.press('Enter')
  const project = button(list, name)
  await expect(project).toBeVisible()
  await expect(input).toHaveValue('')
  await expect(select).toHaveValue('')
  checkCreate()
  await focused(input)
  log(width, 'project name focused after creation')
  await audit(page, width, 'created')
  const items = await list.getByRole('button').all()
  const position = (await list.getByRole('button').allTextContents()).indexOf(name)
  expect(position).toBeGreaterThanOrEqual(0)
  for (const item of items.slice(position).reverse()) await tab(page, item, 'Shift+Tab')
  await focused(project)
  await keyboard.press('Enter')
  await expect(page.getByText(first, { exact: true })).toBeVisible()
  await expect(page.getByText('Review: required.')).toBeVisible()
  const created = (await read(path)).find(row => row.name === name)
  expect(created.profile).toMatchObject({ revision: first, manifest: { review: 'required' } })
  for (const item of items.slice(position + 1)) await tab(page, item)
  await tab(page, input)
  await tab(page, select)
  const edit = button(page, 'Edit Project')
  await tab(page, edit)
  await keyboard.press('Enter')
  const form = page.getByRole('form', { name: 'Edit project' })
  const field = form.getByRole('textbox', { name: 'Name', exact: true })
  const choice = workflow(form)
  const confirm = form.getByRole('checkbox', { name: 'Confirm profile revision change' })
  const save = button(form, 'Save Project')
  await focused(field)
  await tab(page, form.getByRole('textbox', { name: 'Project description' }))
  await tab(page, form.getByRole('combobox', { name: 'Project status' }))
  await expect(choice).toBeEnabled()
  await tab(page, choice)
  await keyboard.press('ArrowDown')
  await expect(choice).toHaveValue(second)
  await tab(page, confirm)
  await expect(confirm).not.toBeChecked()
  await expect(save).toBeDisabled()
  await tab(page, button(form, 'Cancel Project Edit'))
  await tab(page, confirm, 'Shift+Tab')
  await keyboard.press('Space')
  await expect(save).toBeEnabled()
  await keyboard.press('Space')
  await expect(save).toBeDisabled()
  await keyboard.press('Space')
  await tab(page, save)
  await audit(page, width, 'edit')
  const checkEdit = await refuse(page, path + '/' + created.id, 'PATCH', save, [field, choice, confirm, save],
    page.getByRole('status').filter({ hasText: 'Saving project...' }), { profileRevision: second })
  await expect(form.getByRole('alert')).toContainText('Check the profile revision')
  await expect(field).toHaveValue(name)
  await expect(choice).toHaveValue(second)
  await expect(confirm).toBeChecked()
  await focused(save)
  await audit(page, width, 'edit refused')
  await keyboard.press('Enter')
  await expect(page.getByText('Project saved.')).toBeVisible()
  await focused(edit)
  checkEdit()
  await expect(page.getByText(second, { exact: true })).toBeVisible()
  await audit(page, width, 'saved')

  // Exercise pointer activation separately after the entire keyboard journey.
  await edit.click()
  await choice.selectOption(first)
  await expect(save).toBeDisabled()
  await confirm.click()
  await expect(save).toBeEnabled()
  await button(form, 'Cancel Project Edit').click()
  await expect(page.getByText(second, { exact: true })).toBeVisible()
  await input.fill('Pointer')
  await select.selectOption(first)
  await refuse(page, path, 'POST', create, [input, select, button(page, 'Creating...')],
    button(page, 'Creating...'), { name: 'Pointer', profileRevision: first }, project)
  await expect(input).toHaveValue('Pointer')
  await expect(select).toHaveValue(first)
  await select.selectOption('')
  log(width, 'pointer confirmation and focus preservation verified')
}


if (process.env.UI_CONTAINER !== '1') throw new Error('Disposable browser required')
const [phase, historical, foreign, first, second, scoped, incomplete, incompatible] = process.argv.slice(2)
// The disposable browser shares the application's loopback interface.
let calls = 0
const runner = createServer((request, response) => {
  calls++
  request.resume()
  response.writeHead(200, { 'Content-Type': 'application/json' })
  response.end(JSON.stringify({ choices: [{ message: { content: 'probe' } }] }))
})
const browser = await chromium.launch()
try {
  runner.listen(12434, '127.0.0.1')
  await once(runner, 'listening')
  const context = await browser.newContext({ baseURL: 'http://localhost:8080' })
  const control = await context.request.post('/api/v1/local-chat', { data: { message: 'probe' } })
  expect(control.status()).toBe(200)
  expect((await control.json()).answer).toBe('probe')
  expect(calls).toBe(1)
  const page = await context.newPage()
  const requests = []
  page.on('request', request => {
    if (new URL(request.url()).pathname.includes('local-chat')) requests.push(request.method())
  })
  await page.goto('/')
  const path = '/api/v1/projects'
  const denied = await page.request.get(path + '/profiles?projectId=' + foreign)
  expect(denied.status()).toBe(404)
  expect(await denied.text()).toBe('')
  const read = async url => {
    const response = await page.request.get(url)
    expect(response.status()).toBe(200)
    return response.json()
  }
  if (phase === 'write') {
    expect((await read(path + '/' + historical)).profile ?? null).toBeNull()
    const choices = await read(path + '/profiles')
    expect(choices.rejected).toBe(true)
    expect(JSON.stringify(choices)).not.toContain('canary-private')
    expect(choices.profiles.map(row => row.revision)).toEqual([first, second])
    expect((await read(path + '/profiles?projectId=' + historical)).profiles.map(row => row.revision))
      .toEqual([first, second, scoped])
    for (const profileRevision of [scoped, incomplete, incompatible, 'HEAD']) {
      const result = await page.request.post(path, {
        headers: { 'Idempotency-Key': profileRevision }, data: { name: 'Invalid', profileRevision },
      })
      expect(result.status()).toBe(400)
      expect(await result.text()).not.toContain('canary-private')
    }
    expect(await read(path)).toHaveLength(1)
    expect(calls).toBe(1)
    for (const [width, name] of [[1280, 'Desktop'], [1440, 'Wide'], [412, 'Pinned']]) {
      await exercise(page, width, name, first, second, path, read)
    }
  } else {
    expect((await read(path + '/profiles')).profiles).toEqual([])
    await page.getByRole('button', { name: 'Pinned' }).press('Enter')
  }
  await expect(page.getByText(second, { exact: true })).toBeVisible()
  await expect(page.getByText('Review: advisory.')).toBeVisible()
  await expect(page.getByText('model-reviewer', { exact: true })).toBeVisible()
  const pinned = (await read(path)).find(project => project.name === 'Pinned')
  expect(pinned.revision).toBe(1)
  expect(pinned.profile).toMatchObject({ revision: second, manifest: { review: 'advisory' } })
  expect((await read(path + '/profiles?projectId=' + pinned.id)).profiles.map(row => row.revision)).not.toContain(scoped)
  expect(requests).toEqual([])
  expect(calls).toBe(1)
  log('Verified profile phase ' + phase + ' with one control call and zero profile calls')
} finally {
  runner.close()
  await browser.close()
}
