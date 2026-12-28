import { expect, test, type Locator, type Page, type Request } from '@playwright/test';

test.use({ viewport: { width: 412, height: 800 }, serviceWorkers: 'block' });

const original = {
  id: '00000000-0000-4000-8000-000000000001',
  name: 'Atlas', description: 'Initial description', status: 'ACTIVE', revision: 7,
};
const remote = {
  ...original, name: 'Remote Atlas', description: 'Remote description', status: 'PAUSED', revision: 8,
};
const draft = { name: 'Draft Atlas', description: 'Local description' };
const projects = '/api/v1/projects';
const detail = `${projects}/${original.id}`;

async function checkLayout(page: Page, form: Locator) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(412);
  expect(await form.evaluate(element => element.scrollWidth <= element.clientWidth)).toBe(true);
}

function luminance(color: string) {
  const rgb = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(color);
  if (!rgb) throw new Error(`Expected an opaque sRGB color, received ${color}`);
  const [red, green, blue] = rgb.slice(1).map(channel => {
    const value = Number(channel) / 255;
    return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

async function armContrastProbe(save: Locator) {
  return save.evaluateHandle(async button => {
    await Promise.all(button.getAnimations().map(animation => animation.finished));
    const frames: {
      elapsedMs: number; enabled: boolean; focused: boolean; color: string; backgroundColor: string;
    }[] = [];
    // Keep the promise in the page so the test can release the pending PATCH.
    const result = new Promise<typeof frames>(resolve => {
      let firstActive = 0;
      let request = requestAnimationFrame(sample);
      const deadline = window.setTimeout(() => {
        cancelAnimationFrame(request);
        resolve(frames);
      }, 5000);

      function sample(time: number) {
        const enabled = button.matches(':enabled');
        if (enabled && button.isConnected) {
          if (!frames.length) firstActive = time;
          const { color, backgroundColor } = getComputedStyle(button);
          frames.push({
            elapsedMs: time - firstActive, enabled, focused: document.activeElement === button,
            color, backgroundColor,
          });
        }
        if (frames.length === 9 || !button.isConnected || (!enabled && frames.length)) {
          clearTimeout(deadline);
          resolve(frames);
        } else {
          request = requestAnimationFrame(sample);
        }
      }
    });
    return { result };
  });
}

for (const scenario of [
  { title: 'first save refused', status: 503, reload: null, alert: 'Could not save this project.' },
  { title: 'conflict with current values', status: 412, reload: 200,
    alert: 'Project changed. Current values: Remote Atlas, PAUSED, Remote description.' },
  { title: 'conflict with unavailable values', status: 412, reload: 503,
    alert: 'Project changed. Could not load current values. Keep a copy of your draft before reloading.' },
]) {
  test(`project keyboard recovery at 412px: ${scenario.title}`, async ({ page, baseURL }) => {
    const origin = new URL(baseURL!).origin;
    const patches: Request[] = [];
    const unexpected: string[] = [];
    let reads = 0;
    let release!: () => void;
    const pending = new Promise<void>(resolve => { release = resolve; });
    await page.route('**/*', async route => {
      const request = route.request();
      const url = new URL(request.url());
      const method = request.method();
      if (url.origin === origin && method === 'GET') {
        if (url.pathname === projects + '/profiles') return route.fulfill({ json: { profiles: [], rejected: false } });
        if (url.pathname === projects) return route.fulfill({ json: [original] });
        if (url.pathname === detail + '/actions') return route.fulfill({ json: [] });
        if (url.pathname === detail) {
          reads++;
          if (reads === 1) return route.fulfill({ json: original });
          if (scenario.reload === 200) return route.fulfill({ json: remote });
          if (scenario.reload === 503) return route.fulfill({ status: 503 });
        }
        if (!url.pathname.startsWith('/api/') && ['document', 'script', 'stylesheet', 'image', 'font']
          .includes(request.resourceType())) return route.continue();
      }
      if (url.origin === origin && method === 'PATCH' && url.pathname === detail) {
        patches.push(request);
        await pending;
        return route.fulfill({ status: scenario.status });
      }
      unexpected.push(`${method} ${url.pathname}`);
      return route.abort();
    });

    await page.goto('/');
    const project = page.getByRole('button', { name: original.name });
    await expect(project).toBeVisible();
    await page.keyboard.press('Tab');
    await expect(project).toBeFocused();
    await page.keyboard.press('Enter');
    const edit = page.getByRole('button', { name: 'Edit Project' });
    await expect(edit).toBeVisible();
    await page.keyboard.press('Tab');
    await expect(page.getByLabel('Project Name', { exact: true })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(edit).toBeFocused();
    await page.keyboard.press('Enter');

    const form = page.getByRole('form', { name: 'Edit project' });
    const name = form.getByLabel('Name', { exact: true });
    const description = form.getByLabel('Project description');
    const status = form.getByLabel('Project status');
    const save = form.getByRole('button', { name: 'Save Project' });
    const cancel = form.getByRole('button', { name: 'Cancel Project Edit' });
    const saving = page.getByRole('status').filter({ hasText: 'Saving project...' });
    await expect(name).toBeFocused();
    await page.keyboard.press('ControlOrMeta+a');
    await page.keyboard.type(draft.name);
    await page.keyboard.press('Tab');
    await expect(description).toBeFocused();
    await page.keyboard.press('ControlOrMeta+a');
    await page.keyboard.type(draft.description);
    await page.keyboard.press('Tab');
    await expect(status).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(save).toBeFocused();
    await checkLayout(page, form);

    let probe;
    try {
      await page.keyboard.press('Enter');
      await expect.poll(() => patches.length).toBe(1);
      expect(patches[0].headers()['if-match']).toBe('"7"');
      expect(patches[0].postDataJSON()).toEqual(draft);
      await expect(saving).toBeVisible();
      await expect(form.getByRole('alert')).toHaveCount(0);
      for (const control of [name, description, status, save, cancel]) await expect(control).toBeDisabled();
      await expect(description).toHaveValue(draft.description);
      await checkLayout(page, form);
      probe = await armContrastProbe(save);
    } finally {
      release();
    }

    const frames = await probe.evaluate(({ result }) => result);
    await probe.dispose();
    const measurements = frames.map(frame => {
      const text = luminance(frame.color);
      const background = luminance(frame.backgroundColor);
      const ratio = (Math.max(text, background) + 0.05) / (Math.min(text, background) + 0.05);
      return { ...frame, ratio };
    });
    await test.info().attach('save-project-contrast.json', {
      body: JSON.stringify({ scenario: scenario.title, measurements }), contentType: 'application/json',
    });
    expect.soft(measurements).toHaveLength(9);
    expect.soft(measurements.filter(frame => !(frame.ratio >= 4.5)), 'Low-contrast active frames').toEqual([]);

    const alert = form.getByRole('alert');
    await expect(alert).toContainText(scenario.alert);
    await expect(alert).toBeVisible();
    await expect(saving).toHaveCount(0);
    await expect(save).toBeEnabled();
    await expect(save).toBeFocused();
    expect(await save.evaluate(button => {
      const style = getComputedStyle(button);
      return button.matches(':focus-visible') && style.outlineStyle !== 'none' && parseFloat(style.outlineWidth) > 0;
    })).toBe(true);
    await expect(save).toBeInViewport({ ratio: 1 });
    expect(await save.evaluate(button => {
      const { x, y, width, height } = button.getBoundingClientRect();
      return document.elementFromPoint(x + width / 2, y + height / 2) === button;
    })).toBe(true);
    await expect(name).toHaveValue(draft.name);
    await expect(description).toHaveValue(draft.description);
    await expect(status).toHaveValue(original.status);
    await checkLayout(page, form);

    await page.keyboard.press('Tab');
    await expect(cancel).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(edit).toBeFocused();
    await page.keyboard.press('Enter');
    const current = scenario.reload === 200 ? remote : original;
    await expect(name).toBeFocused();
    await expect(name).toHaveValue(current.name);
    await expect(description).toHaveValue(current.description);
    await expect(status).toHaveValue(current.status);
    await expect(alert).toHaveCount(0);
    await expect(save).toBeDisabled();
    expect(reads).toBe(scenario.reload === null ? 1 : 2);
    expect(patches).toHaveLength(1);
    expect(unexpected).toEqual([]);
  });
}
