import AxeBuilder from '@axe-core/playwright'
import { expect, test } from '@playwright/test'

test('keyboard chat keeps drafts, stays local and recovers after a refusal or outage', async ({ page }, info) => {
  const requests: unknown[] = []
  const external: string[] = []
  let release!: () => void
  const pause = new Promise<void>(resolve => { release = resolve })
  const origin = process.env.LOCAL_CHAT_UI === '1' ? 'http://127.0.0.1:18034' : 'http://localhost:8080'
  await page.route('**/*', async route => {
    const url = new URL(route.request().url())
    if (url.origin !== origin) {
      external.push(url.origin)
      return route.abort()
    }
    if (url.pathname === '/api/v1/projects') return route.fulfill({ json: [] })
    if (url.pathname !== '/api/v1/local-chat') return route.continue()
    requests.push(route.request().postDataJSON())
    if (requests.length === 1) {
      await pause
      return route.fulfill({ status: 403 })
    }
    if (requests.length === 2) return route.fulfill({ status: 503 })
    return route.fulfill({ json: { model: 'ai/qwen3-coder:latest', answer: 'Bonjour <em>Élodie</em>' } })
  })

  async function audit(state: string) {
    const { violations, incomplete } = await new AxeBuilder({ page }).include('.local-chat').analyze()
    await info.attach(state, { body: JSON.stringify({ violations, incomplete }), contentType: 'application/json' })
    expect(violations.map(v => v.id)).toEqual([])
    expect(incomplete.filter(v => v.id === 'color-contrast')).toEqual([])
  }

  await page.goto(origin)
  const summary = page.getByText('Local chat', { exact: true })
  await summary.press('Enter')
  await page.keyboard.press('Tab')
  const field = page.getByRole('textbox', { name: /Message to the local model/ })
  const send = page.getByRole('button', { name: 'Send message' })
  await expect(field).toBeFocused()
  await expect(field).toHaveCSS('outline-style', 'solid')
  await expect(send).toBeDisabled()
  await audit('empty')
  const message = 'Réponds en français.'
  await field.fill(message)
  await page.keyboard.press('Tab')
  await expect(send).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('status')).toContainText('Waiting')
  await expect(send).toBeDisabled()
  await page.keyboard.press('Enter')
  await expect(page.getByLabel('Project Name')).toBeEditable()
  await audit('pending')
  expect(requests).toEqual([{ message }])
  release()
  await expect(page.getByRole('alert')).toContainText('permission')
  await expect(field).toHaveValue(message)
  await expect(send).toBeFocused()
  await audit('refusal')
  await page.keyboard.press('Enter')
  await expect(page.getByRole('alert')).toContainText('unavailable')
  await expect(field).toHaveValue(message)
  await page.keyboard.press('Enter')
  await expect(page.getByRole('status')).toContainText('Bonjour <em>Élodie</em>')
  await expect(field).toHaveValue('')
  await expect(send).toBeFocused()
  await audit('success')
  expect(requests).toEqual([{ message }, { message }, { message }])
  expect(external).toEqual([])
})
