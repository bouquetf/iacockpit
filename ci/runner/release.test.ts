import { test, expect, type Locator } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
import { randomUUID } from 'node:crypto'

for (const [width, scale] of [[1280, 1], [390, 1], [320, 1], [640, 2]]) {
  for (const input of ['keyboard', 'pointer']) {
    test(`packaged workflow ${input} at ${width} CSS pixels scale ${scale}`, async ({ browser }, info) => {
      // A 1280px display at 200% has a 640 CSS pixel layout. Native zoom also needs manual review.
      const context = await browser.newContext({
        baseURL: 'http://127.0.0.1:8080', viewport: { width, height: 800 / scale }, deviceScaleFactor: scale,
      })
      const page = await context.newPage()
      const key = input === 'keyboard'
      const button = (name: string) => page.getByRole('button', { name, exact: true })
      const tabTo = async (target: Locator) => {
        await expect(target).toBeVisible()
        await expect(target).toBeEnabled()
        // Allow one full traversal, including the browser chrome when wrapping.
        const limit = await page.locator('button,input,textarea,select,a[href],[tabindex]').count() + 2
        for (let i = 0; i < limit; i++) {
          if (await target.evaluate(el => el === document.activeElement)) break
          await page.keyboard.press('Tab')
        }
        await expect(target).toBeFocused()
      }
      const activate = async (name: string) => {
        if (!key) return button(name).click()
        await tabTo(button(name))
        await page.keyboard.press('Enter')
      }
      const enterText = async (target: Locator, text: string) => {
        if (!key) return target.fill(text)
        await tabTo(target)
        await page.keyboard.press('Control+a')
        await page.keyboard.type(text)
        await expect(target).toHaveValue(text)
      }
      const create = async () => {
        const response = await page.request.post('/api/v1/projects', {
          headers: { 'Idempotency-Key': randomUUID() }, data: { name: 'Release ' + randomUUID() },
        })
        expect(response.status()).toBe(201)
        return response.json()
      }
      const a = await create()
      const b = await create()
      await page.goto('/')
      await expect(button(a.name)).toBeVisible()
      if (key) {
        await tabTo(button(a.name))
        await expect(button(a.name)).not.toHaveCSS('outline-style', 'none')
      }
      await activate(a.name)
      const path = '/api/v1/projects/' + a.id
      const title = page.getByLabel('Action Title')
      const field = page.getByLabel('Name', { exact: true })
      const description = page.getByLabel('Project description')
      const save = button('Save Project')
      const edit = button('Edit Project')
      const readProject = async () => (await page.request.get(path)).json()
      const patches: string[] = []
      page.on('request', request => {
        if (request.method() === 'PATCH' && request.url().endsWith(path)) patches.push(request.url())
      })
      const focus = await page.evaluateHandle(() => {
        const events = { edit: false, save: false }
        // Exclude the focus caused by tabbing to or clicking Save Project before submission.
        document.addEventListener('submit', event => {
          if (event.submitter?.textContent === 'Save Project') events.save = false
        }, true)
        document.addEventListener('focusin', event => {
          if (!(event.target instanceof HTMLButtonElement)) return
          if (event.target.textContent === 'Edit Project') events.edit = true
          if (event.target.textContent === 'Save Project') events.save = true
        })
        return events
      })
      const checkFocus = async (target: 'save' | 'edit') => {
        const control = target === 'save' ? save : edit
        const state = await control.evaluate(el => {
          const rect = el.getBoundingClientRect()
          return {
            active: document.activeElement === el,
            visible: rect.width > 0 && rect.height > 0 && rect.left >= 0 && rect.top >= 0 &&
              rect.bottom <= innerHeight && rect.right <= innerWidth,
          }
        })
        if (!state.active) {
          const reason = await focus.evaluate((events, name) => events[name] ? 'lost' :
            document.activeElement === document.body ? 'body' : 'other', target)
          await info.attach('save-focus', { body: reason, contentType: 'text/plain' })
        }
        expect(state).toEqual({ active: true, visible: true })
        await expect(control).toBeFocused()
        await expect(control).toBeEnabled()
      }
      const send = async (mode: 'immediate' | 'move' | 'delayed' | 'double' | 'fast') => {
        const before = patches.length
        const held = mode !== 'immediate' && mode !== 'fast'
        let release!: () => void
        const gate = new Promise<void>(resolve => { release = resolve })
        if (mode !== 'fast') {
          await page.route('**' + path, async route => {
            if (held) await gate
            if (mode === 'double') return route.continue()
            if (mode === 'delayed') await new Promise(resolve => setTimeout(resolve, 300))
            await route.fulfill({ status: 503 })
          }, { times: 1 })
        }
        await focus.evaluate(events => { events.edit = events.save = false })
        try {
          if (!key && mode === 'double') await save.dblclick()
          else await activate('Save Project')
          if (held) {
            await expect.poll(() => patches.length).toBe(before + 1)
            await expect(save).toBeDisabled()
            await expect(page.getByRole('status').filter({ hasText: 'Saving project...' })).toBeVisible()
            await focus.evaluate(events => { events.save = false })
            if (mode === 'move') {
              if (key) await tabTo(title)
              else await title.click()
              await expect(title).toBeFocused()
            }
          }
        } finally {
          release()
        }
        if (mode === 'double' || mode === 'fast') {
          await expect(page.getByRole('status').filter({ hasText: 'Project saved.' })).toBeVisible()
          await checkFocus('edit')
        } else {
          await expect(page.getByRole('alert')).toContainText('Could not save this project')
          if (mode === 'move') await expect(title).toBeFocused()
          else await checkFocus('save')
        }
        expect(patches).toHaveLength(before + 1)
      }

      const projectRecovery = async () => {
        let current = a
        for (const text of ['', 'New description']) {
          await activate('Edit Project')
          await expect(field).toBeFocused()
          await enterText(field, 'Temporary')
          await page.keyboard.press('Escape')
          await activate('Cancel Project Edit')
          await checkFocus('edit')
          await activate('Edit Project')
          await expect(field).toHaveValue(current.name)
          await page.keyboard.press('Tab')
          await expect(description).toBeFocused()
          await page.keyboard.press('Shift+Tab')
          await expect(field).toBeFocused()
          const name = 'Retry ' + randomUUID()
          await enterText(field, name)
          if (text) await enterText(description, text)
          for (const mode of ['immediate', 'move', 'delayed'] as const) {
            await send(mode)
            await expect(field).toHaveValue(name)
            await expect(description).toHaveValue(text)
            expect(await readProject()).toMatchObject({ name: current.name, revision: current.revision })
            if (mode === 'move' && key) {
              await expect(title).toBeFocused()
              const tracking = button('Story tracking')
              await page.keyboard.press('Shift+Tab')
              if (await tracking.count()) {
                await expect(tracking).toBeFocused()
                await expect(tracking).toHaveAttribute('aria-expanded', 'false')
                await page.keyboard.press('Shift+Tab')
              }
              await expect(button('Cancel Project Edit')).toBeFocused()
              await page.keyboard.press('Shift+Tab')
              await expect(save).toBeFocused()
            }
          }
          await send(text ? 'fast' : 'double')
          const persisted = await readProject()
          expect(persisted).toMatchObject({ name, revision: current.revision + 1 })
          expect(persisted.description ?? '').toBe(text)
          current = persisted
        }
      }

      // Keep conflict and link coverage independent of the project editor verdict.
      const failures: unknown[] = []
      try {
        await projectRecovery()
      } catch (error) {
        failures.push(error)
        await page.unrouteAll({ behavior: 'wait' })
        await page.reload()
        await activate((await readProject()).name)
      }
      const draft = (await readProject()).name
      await enterText(title, 'Initial')
      const creation = page.waitForResponse(r => r.request().method() === 'POST' && r.url().endsWith('/actions'))
      await activate('Save Action')
      const action = await (await creation).json()
      await activate('Edit Initial')
      await enterText(title, 'Draft')
      const changed = await page.request.patch('/api/v1/actions/' + action.id, {
        headers: { 'Idempotency-Key': randomUUID(), 'If-Match': '"' + action.revision + '"' },
        data: { title: 'Remote' },
      })
      expect(changed.status()).toBe(200)
      await activate('Save Action')
      await expect(page.getByRole('alert')).toContainText('Title: Remote')
      await expect(title).toHaveValue('Draft')
      await activate('Save draft over current version')
      await activate('Edit Draft')
      await activate('Link to another project')
      const target = page.getByLabel('Select Target Project')
      if (key) {
        await expect(page.getByRole('heading', { name: 'Link to Another Project' })).toBeFocused()
        await tabTo(target)
        const index = await target.evaluate((el: HTMLSelectElement, id) =>
          Array.from(el.options).findIndex(option => option.value === id), b.id)
        expect(index).toBeGreaterThan(0)
        await page.keyboard.press('Home')
        for (let i = 0; i < index; i++) await page.keyboard.press('ArrowDown')
      } else {
        await target.selectOption(b.id)
      }
      await expect(target).toHaveValue(b.id)
      await activate('Confirm Link')
      await expect(page.getByRole('heading', { name: 'Create New Action' })).toBeFocused()
      await activate(b.name)
      await expect(page.getByTestId('action-' + action.id)).toContainText('Draft')
      await activate(draft)
      await expect(page.getByTestId('project-id')).toHaveText('ID: ' + a.id)
      await page.reload()
      await activate(draft)
      await expect(page.getByTestId('action-' + action.id)).toContainText('Draft')
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
      const { violations, incomplete } = await new AxeBuilder({ page })
        .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze()
      await info.attach('release-axe', { body: JSON.stringify({ violations, incomplete }), contentType: 'application/json' })
      expect(violations).toEqual([])
      await context.close()
      if (failures.length) throw failures[0]
    })
  }
}
