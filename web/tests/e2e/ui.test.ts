import { expect, test, type Locator, type Page, type Request, type TestInfo } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import { randomUUID } from 'node:crypto';

test('packaged icons load on first visit and reload', async ({ page }) => {
  const failedIcons: number[] = [];
  page.on('response', response => {
    if (new URL(response.url()).pathname === '/vite.svg' && response.status() >= 400) {
      failedIcons.push(response.status());
    }
  });

  for (const visit of ['first visit', 'reload']) {
    const document = visit === 'reload' ? await page.reload() : await page.goto('/');
    expect(document?.ok(), visit).toBe(true);
    // Headless Chromium may skip favicon requests. Check every declared icon directly.
    const icons = await page.locator('link[rel~="icon"]').evaluateAll(
      links => links.map(link => (link as HTMLLinkElement).href),
    );
    expect(icons.length, visit).toBeGreaterThan(0);
    for (const url of icons) {
      const icon = await page.request.get(url);
      expect.soft(icon.status(), visit + ' ' + url).toBe(200);
      expect.soft(icon.headers()['content-type'], url).toMatch(/^image\//);
    }
    expect.soft(failedIcons, visit).toEqual([]);
  }
});

async function audit(page: Page, info: TestInfo, state: string) {
  const { violations, incomplete } = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])
    .analyze();
  await info.attach(state + '-axe', {
    body: JSON.stringify({ violations, incomplete }, null, 2),
    contentType: 'application/json',
  });
  expect.soft(violations.map(v => [v.id, v.nodes.map(n => n.target)])).toEqual([]);
  expect.soft(incomplete.filter(v => v.id === 'aria-prohibited-attr')).toEqual([]);
}

for (const [width, height] of [[1280, 800], [1440, 900], [412, 915]]) {
  test('project list at ' + width + 'px', async ({ page }, info) => {
    await page.setViewportSize({ width, height });
    // Keep visual fixtures independent of the database and parallel tests.
    await page.route('**/api/v1/projects*', route => route.fulfill({ json: [] }));
    await page.route('**/api/v1/projects/profiles', route => route.fulfill({ json: { profiles: [], rejected: false } }));
    await page.goto('/');
    await expect(page.getByText('No projects found.')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Create Project' })).toBeDisabled();
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
    if (width === 412 || width === 1440) await audit(page, info, 'empty');
    if (process.env.UI_CONTAINER === '1') {
      await expect(page).toHaveScreenshot('projects-' + width + '.png', { fullPage: true });
    }
  });
}

test('two sessions resolve an action conflict explicitly', async ({ page, browser, baseURL }) => {
  const project = 'Conflict ' + Date.now();
  const other = await browser.newPage({ baseURL });
  const button = (session: Page, name: string) => session.getByRole('button', { name, exact: true });
  await page.goto('/');
  await page.getByLabel('Project Name').fill(project);
  await button(page, 'Create Project').click();
  await button(page, project).click();
  await page.getByLabel('Action Title').fill('Initial');
  const creation = page.waitForResponse(r => r.request().method() === 'POST' && r.url().endsWith('/actions'));
  await button(page, 'Save Action').click();
  const initial = await (await creation).json();
  const initialTag = '"' + initial.revision + '"';
  await button(page, 'Edit Initial').click();
  await other.goto('/');
  await button(other, project).click();
  await button(other, 'Edit Initial').click();
  const draft = other.getByLabel('Action Title');
  await draft.fill('My draft');
  await button(other, 'Edit Initial').click();
  await expect(draft).toHaveValue('My draft');
  await page.getByLabel('Action Title').fill('Remote');
  const remotePatch = page.waitForResponse(r => r.request().method() === 'PATCH');
  await button(page, 'Save Action').click();
  const remote = await remotePatch;
  expect(remote.status()).toBe(200);
  expect(remote.request().headers()['if-match']).toBe(initialTag);
  await expect(button(page, 'Edit Remote')).toBeVisible();
  // Trigger React Query's tab-return refresh without remounting the form.
  await other.evaluate(() => window.dispatchEvent(new Event('visibilitychange')));
  await button(other, 'Edit Remote').click();
  await expect(draft).toHaveValue('My draft');

  const patch = () => other.waitForResponse(r => r.request().method() === 'PATCH');
  const rejected = patch();
  await button(other, 'Save Action').click();
  const stale = await rejected;
  expect.soft(stale.request().headers()['if-match']).toBe(initialTag);
  expect.soft(stale.status()).toBe(412);
  const read = async () => {
    const response = await page.request.get(stale.url());
    expect(response.status()).toBe(200);
    const action = await response.json();
    expect(response.headers().etag).toBe('"' + action.revision + '"');
    return action;
  };
  const confirmed = await read();
  expect(confirmed.title).toBe('Remote');
  expect(confirmed.id).toBe(initial.id);
  expect(remote.headers().etag).toBe('"' + confirmed.revision + '"');
  expect(await stale.text()).toBe('');
  await expect(other.getByRole('alert')).toContainText('Title: Remote');
  await expect(draft).toHaveValue('My draft');

  const accepted = patch();
  await button(other, 'Save draft over current version').click();
  const saved = await accepted;
  expect(saved.status()).toBe(200);
  const updated = await saved.json();
  expect(updated).toMatchObject({ id: confirmed.id, title: 'My draft' });
  expect(saved.headers().etag).toBe('"' + updated.revision + '"');
  expect(saved.request().headers()['if-match']).toBe('"' + confirmed.revision + '"');
  expect(saved.request().headers()['idempotency-key']).not.toBe(stale.request().headers()['idempotency-key']);
  await expect(button(other, 'Edit My draft')).toBeVisible();
  expect((await read()).title).toBe('My draft');
  await other.close();
});

test('create and select a project with the keyboard', async ({ page }, info) => {
  const name = 'Keyboard ' + Date.now();
  await page.goto('/');
  const input = page.getByLabel('Project Name');
  await expect(input).toBeVisible();
  const count = await page.getByRole('navigation').getByRole('button').count();
  for (let i = 0; i <= count; i++) await page.keyboard.press('Tab');
  await expect(input).toBeFocused();
  await page.keyboard.type(name);
  await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Create Project' })).toBeFocused();
  await page.keyboard.press('Enter');
  const project = page.getByRole('button', { name });
  await expect(project).toBeVisible();
  await page.reload();
  await expect(project).toBeVisible();
  for (let i = 0; i <= count; i++) {
    await page.keyboard.press('Tab');
    if (await project.evaluate(el => el === document.activeElement)) break;
  }
  await expect(project).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(project).toHaveAttribute('aria-current', 'page');
  await expect(page.getByLabel('Action Title')).toBeVisible();
  await audit(page, info, 'details');
  await page.setViewportSize({ width: 412, height: 800 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(412);
});

function contrastRatio(text: string, background: string) {
  function luminance(rgb: string) {
    const match = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(rgb);
    if (!match) throw new Error('Expected opaque sRGB, received ' + rgb);
    const [r, g, b] = match.slice(1).map(channel => {
      const value = Number(channel) / 255;
      return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  }
  const first = luminance(text);
  const second = luminance(background);
  return (Math.max(first, second) + 0.05) / (Math.min(first, second) + 0.05);
}

test('Edit Project stays readable on hover and restores keyboard focus at 412px', async ({ page }) => {
  const blue = 'rgb(15, 98, 254)';
  expect(contrastRatio(blue, 'rgb(229, 237, 255)')).toBeCloseTo(4.26);
  expect(contrastRatio(blue, 'rgb(255, 255, 255)')).toBeCloseTo(5.00);
  const project = { id: randomUUID(), name: 'Contrast', status: 'ACTIVE', revision: 1 };
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [project] }));
  await page.route('**/api/v1/projects/profiles?projectId=' + project.id,
    route => route.fulfill({ json: { profiles: [], rejected: false } }));
  await page.route('**/projects/' + project.id, route => route.fulfill({ json: project }));
  await page.route('**/projects/' + project.id + '/actions*', route => route.fulfill({ json: [] }));
  await page.setViewportSize({ width: 412, height: 800 });
  await page.goto('/');
  const source = page.getByRole('button', { name: project.name });
  await expect(source).toBeVisible();
  await page.keyboard.press('Tab');
  await expect(source).toBeFocused();
  await page.keyboard.press('Enter');
  const edit = page.getByRole('button', { name: 'Edit Project', exact: true });
  await expect(edit).toBeEnabled();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Tab');
  await expect(edit).toBeFocused();
  await expect(edit).toBeInViewport({ ratio: 1 });
  await expect(edit).toHaveCSS('outline-style', 'solid');
  await expect(edit).toHaveCSS('outline-width', '2px');
  await page.keyboard.press('Enter');
  await expect(page.locator('#edit-name')).toBeFocused();
  for (let i = 0; i < 3; i++) await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Cancel Project Edit' })).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(edit).toBeFocused();

  for (const state of ['rest', 'hover']) {
    if (state === 'hover') await edit.hover();
    const colors = await edit.evaluate(async button => {
      await Promise.all(button.getAnimations().map(animation => animation.finished));
      let surface = button;
      while (getComputedStyle(surface).backgroundColor === 'rgba(0, 0, 0, 0)' && surface.parentElement) {
        surface = surface.parentElement;
      }
      return {
        text: getComputedStyle(button).color,
        background: getComputedStyle(surface).backgroundColor,
        hovered: button.matches(':hover'),
        clipped: button.scrollWidth > button.clientWidth || button.scrollHeight > button.clientHeight,
        width: document.documentElement.scrollWidth,
      };
    });
    expect(colors).toMatchObject({ hovered: state === 'hover', clipped: false, width: 412 });
    expect(contrastRatio(colors.text, colors.background), state + ' ' + JSON.stringify(colors)).toBeGreaterThanOrEqual(4.5);
  }
});

async function create(page: Page, path: string, data: object) {
  const response = await page.request.post('/api/v1/' + path, {
    headers: { 'Idempotency-Key': randomUUID() }, data,
  });
  expect(response.status()).toBe(201);
  return response.json();
}

test('one shared action keeps its revision and schedule after a keyboard edit and replay', async ({ page }, info) => {
  const primary = await create(page, 'projects', { name: 'Primary ' + randomUUID() });
  const linked = await create(page, 'projects', { name: 'Linked ' + randomUUID() });
  const schedule = { localDate: '2026-03-29', timeZone: 'Europe/Paris', precision: 'DAY', state: 'PLANNED' };
  const action = await create(page, 'actions', { title: 'Initial', primaryProjectId: primary.id, schedule });
  const path = '/api/v1/actions/' + action.id;
  const link = await page.request.post(path + '/project-links', {
    headers: { 'Idempotency-Key': randomUUID(), 'If-Match': '"' + action.revision + '"' },
    data: { projectId: linked.id },
  });
  expect(link.status()).toBe(204);

  const button = (name: string) => page.getByRole('button', { name, exact: true });
  await page.goto('/');
  await button(linked.name).press('Enter');
  await button('Edit Initial').press('Enter');
  await expect(page.getByRole('heading', { name: 'Edit Action' })).toBeFocused();
  await page.getByLabel('Action Title').fill('Revised');
  const pending = page.waitForResponse(r => r.request().method() === 'PATCH' && r.url().endsWith(path));
  await button('Save Action').press('Enter');
  const saved = await pending;
  expect(saved.status()).toBe(200);
  const updated = await saved.json();
  expect(updated).toMatchObject({
    id: action.id, title: 'Revised', primaryProjectId: primary.id, revision: action.revision + 2, schedule,
  });
  const headers = saved.request().headers();
  expect(headers['if-match']).toBe(link.headers().etag);
  const replay = await page.request.patch(path, {
    headers: { 'Idempotency-Key': headers['idempotency-key'], 'If-Match': headers['if-match'] },
    data: saved.request().postDataJSON(),
  });
  expect(replay.status()).toBe(200);
  expect(replay.headers().etag).toBe(saved.headers().etag);
  expect(await replay.json()).toEqual(updated);
  const persisted = await (await page.request.get(path)).json();
  expect(Math.abs(Date.parse(updated.updatedAt) - Date.parse(persisted.updatedAt))).toBeLessThanOrEqual(1);
  expect(persisted).toEqual({ ...updated, updatedAt: persisted.updatedAt });

  await page.reload();
  for (const project of [primary, linked]) {
    await button(project.name).press('Enter');
    await expect(page.getByRole('heading', { name: project.name, exact: true })).toBeVisible();
    await expect(page.getByTestId('action-' + action.id)).toHaveCount(1);
    await expect(button('Edit Revised')).toBeVisible();
    const list = await page.request.get('/api/v1/projects/' + project.id + '/actions?includeLinked=true');
    expect(await list.json()).toEqual([persisted]);
  }
  await audit(page, info, 'shared-action');
});

for (const state of ['COMPLETED', 'CANCELLED']) {
  for (const path of ['direct', 'Tab']) {
    test(`rename a ${state} action with the keyboard without reopening it via ${path}`, async ({ page }) => {
      const project = await create(page, 'projects', { name: `Rename ${state} ${path}` });
      const action = await create(page, 'actions', { title: 'Initial', primaryProjectId: project.id });
      const patches: Request[] = [];
      page.on('request', request => {
        if (request.method() === 'PATCH' && request.url().endsWith('/api/v1/actions/' + action.id)) {
          patches.push(request);
        }
      });
      const button = (name: string) => page.getByRole('button', { name, exact: true });
      const status = page.getByLabel('Status', { exact: true });
      await page.goto('/');
      await button(project.name).press('Enter');
      await button('Edit Initial').press('Enter');
      await status.selectOption(state);
      await button('Save Action').press('Enter');
      const row = page.getByTestId('action-' + action.id);
      await expect(row).toContainText('Status: ' + state);
      await button('Edit Initial').press('Enter');
      const title = page.getByLabel('Action Title');
      if (path === 'Tab') {
        await expect(page.getByRole('heading', { name: 'Edit Action' })).toBeFocused();
        await page.keyboard.press('Tab');
        await expect(title).toBeFocused();
        await page.keyboard.press('Control+a');
      } else {
        await title.press('Control+a');
      }
      await page.keyboard.type('Renamed');
      await expect(status.getByRole('option')).toHaveText([state]);
      await expect(title).toHaveValue('Renamed');
      await expect(title).toBeFocused();
      expect(patches).toHaveLength(1);
      await page.keyboard.press('Enter');
      await expect(button('Edit Renamed')).toBeVisible();
      await page.reload();
      await button(project.name).press('Enter');
      await expect(row).toContainText('Status: ' + state);
      await row.getByRole('button', { name: 'Edit Renamed' }).press('Enter');
      await expect(title).toHaveValue('Renamed');
      await expect(status).toHaveValue(state);
      const saved = await page.request.get('/api/v1/actions/' + action.id);
      expect(await saved.json()).toMatchObject({ id: action.id, title: 'Renamed', state });
      expect(patches.map(request => request.postDataJSON())).toEqual([
        { title: 'Initial', state },
        { title: 'Renamed', state },
      ]);
      expect((await patches[1].response())?.status()).toBe(200);
    });
  }
}

test('retrying project reads with Tab and Enter preserves drafts without writes', async ({ page }) => {
  const project = await create(page, 'projects', { name: 'Recover project' });
  const writes: string[] = [];
  page.on('request', request => {
    if (!['GET', 'HEAD', 'OPTIONS'].includes(request.method())) writes.push(request.method());
  });
  let listDown = true;
  let detailDown = false;
  const unavailable = { status: 503, body: 'confidential details' };
  await page.route('**/api/v1/projects', route =>
    listDown ? route.fulfill(unavailable) : route.fulfill({ json: [project] }));
  await page.route(`**/projects/${project.id}`, route =>
    detailDown ? route.fulfill(unavailable) : route.continue());

  const retry = async (resource: string) => {
    await expect(page.getByRole('alert')).toHaveText(`Unable to load ${resource}.`);
    await expect(page.getByText(/confidential|No projects found|Project not found/)).toHaveCount(0);
    if (resource === 'project details') await page.getByLabel('Project Name').focus();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: `Retry loading ${resource}` })).toBeFocused();
    listDown = detailDown = false;
    await page.keyboard.press('Enter');
  };
  const checkProject = async () => {
    await expect(page.getByTestId('project-id')).toContainText(project.id);
    await expect(page.getByRole('alert')).toHaveCount(0);
  };
  await page.goto('/');
  await retry('projects');
  const source = page.getByRole('button', { name: project.name });
  await expect(source).toBeVisible();
  await expect(page.getByRole('alert')).toHaveCount(0);
  detailDown = true;
  await source.press('Enter');
  await retry('project details');
  await checkProject();

  await page.getByRole('button', { name: 'Edit Project' }).press('Enter');
  const name = page.getByLabel('Name', { exact: true });
  const title = page.getByLabel('Action Title');
  await name.fill('Project draft');
  await title.fill('Action draft');
  detailDown = true;
  await page.evaluate(() => window.dispatchEvent(new Event('visibilitychange')));
  await retry('project details');
  await checkProject();
  await expect(name).toHaveValue('Project draft');
  await expect(title).toHaveValue('Action draft');
  expect(writes).toEqual([]);
});

test('retrying an action read with the keyboard preserves the draft without writes', async ({ page }) => {
  const project = await create(page, 'projects', { name: 'Retry source' });
  const action = await create(page, 'actions', { title: 'Confirmed', primaryProjectId: project.id });
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [project] }));
  const writes: string[] = [];
  page.on('request', request => {
    if (['POST', 'PATCH', 'DELETE'].includes(request.method())) writes.push(request.method());
  });
  let reads = 0;
  let resume!: () => void;
  const recovery = new Promise<void>(resolve => { resume = resolve; });
  await page.route(`**/projects/${project.id}/actions?includeLinked=true`, async route => {
    if (++reads === 1) return route.fulfill({ status: 503, body: 'confidential details' });
    await recovery;
    await route.continue();
  });
  await page.goto('/');
  await page.getByRole('button', { name: project.name }).press('Enter');
  const title = page.getByLabel('Action Title');
  await title.fill('Draft');
  await expect(page.getByRole('alert')).toHaveText('Unable to load actions.');
  await expect(page.getByText(/confidential|No actions yet/)).toHaveCount(0);
  await page.getByRole('button', { name: 'Retry loading actions' }).press('Enter');
  await expect(page.getByText('Loading actions...')).toBeVisible();
  await expect(title).toHaveValue('Draft');
  resume();
  await expect(page.getByTestId(`action-${action.id}`)).toHaveCount(1);
  await expect(page.getByRole('alert')).toHaveCount(0);
  await expect(title).toHaveValue('Draft');
  expect(reads).toBe(2);
  expect(writes).toEqual([]);
});

test('protect a link-only draft while project choices are unavailable', async ({ page }) => {
  const alpha = await create(page, 'projects', { name: 'Link source' });
  const beta = await create(page, 'projects', { name: 'Link target' });
  await create(page, 'actions', { title: 'First', primaryProjectId: alpha.id });
  await create(page, 'actions', { title: 'Second', primaryProjectId: alpha.id });
  let status = 200;
  await page.route('**/api/v1/projects', route => {
    if (route.request().method() !== 'GET') return route.continue();
    return status === 200 ? route.fulfill({ json: [alpha, beta] }) : route.fulfill({ status });
  });
  const writes: string[] = [];
  page.on('request', request => {
    if (['POST', 'PATCH'].includes(request.method())) writes.push(request.url());
  });
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  const target = page.getByLabel('Select Target Project');
  await page.goto('/');
  await button(alpha.name).click();
  await button('Edit First').click();
  await button('Link to another project').click();
  await target.selectOption(beta.id);

  const failList = async (code: number) => {
    status = code;
    await page.evaluate(() => window.dispatchEvent(new Event('visibilitychange')));
    await expect(page.getByText(/Project choices unavailable/)).toBeVisible();
    await expect(page.getByText(beta.name)).toHaveCount(0);
    await expect(button('Confirm Link')).toHaveCount(0);
  };
  await failList(503);
  page.once('dialog', dialog => dialog.dismiss());
  await button('Edit Second').click();
  await expect(page.getByLabel('Action Title')).toHaveValue('First');
  status = 200;
  await button('Retry loading projects').click();
  await expect(target).toHaveValue(beta.id);

  await failList(403);
  const dialog = page.waitForEvent('dialog');
  page.once('dialog', prompt => prompt.accept());
  await button('Edit Second').click();
  expect((await dialog).message()).toContain('Discard the unsaved action draft');
  await expect(page.getByLabel('Action Title')).toHaveValue('Second');
  status = 200;
  await button('Retry loading projects').click();
  await button('Link to another project').click();
  await expect(target).toHaveValue('');
  expect(writes).toEqual([]);
});

test('cancel or discard an action draft with the keyboard without saving it', async ({ page }) => {
  const alpha = await create(page, 'projects', { name: 'Draft source' });
  const beta = await create(page, 'projects', { name: 'Draft target' });
  const first = await create(page, 'actions', { title: 'First', primaryProjectId: alpha.id });
  await create(page, 'actions', { title: 'Second', primaryProjectId: alpha.id });
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [alpha, beta] }));
  const writes: string[] = [];
  page.on('request', request => {
    if (request.method() === 'PATCH' || request.url().endsWith('/project-links')) writes.push(request.method());
  });
  await page.goto('/');
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  await button(alpha.name).press('Enter');
  await button('Edit First').press('Enter');
  const title = page.getByLabel('Action Title');
  await title.fill('Draft');
  const edit = button('Edit Second');
  page.once('dialog', dialog => dialog.dismiss());
  await edit.press('Enter');
  await expect(edit).toBeFocused();
  await expect(title).toHaveValue('Draft');
  page.once('dialog', dialog => dialog.accept());
  await edit.press('Enter');
  await expect(title).toHaveValue('Second');
  await expect(page.getByRole('heading', { name: 'Edit Action' })).toBeFocused();
  await button('Edit First').press('Enter');
  await title.fill('Another draft');
  await button('Link to another project').press('Enter');
  const target = page.getByLabel('Select Target Project');
  await target.selectOption(beta.id);
  const link = button('Confirm Link');
  page.once('dialog', dialog => dialog.dismiss());
  await link.press('Enter');
  await expect(link).toBeFocused();
  await expect(title).toHaveValue('Another draft');
  await expect(target).toHaveValue(beta.id);
  expect(writes).toEqual([]);
  page.once('dialog', dialog => dialog.accept());
  const linked = page.waitForResponse(r => r.url().endsWith('/project-links'));
  await link.press('Enter');
  expect((await linked).status()).toBe(204);
  await expect(page.getByRole('heading', { name: 'Create New Action' })).toBeFocused();
  await button(beta.name).press('Enter');
  await expect(page.getByTestId('action-' + first.id)).toContainText('First');
  expect(writes).toEqual(['POST']);
});

function actionKeyboard(page: Page) {
  const keys = async (...sequence: string[]) => {
    for (const key of sequence) await page.keyboard.press(key);
  };
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  const visibleFocus = async (target: Locator) => {
    await expect(target).toBeFocused();
    await expect(target).toBeInViewport();
    await expect(target).not.toHaveCSS('outline-style', 'none');
  };
  const navigateToReview = async () => {
    const tracking = button('Story tracking');
    const edit = button('Edit Review');
    await expect(edit).toBeVisible();
    await keys('Tab', 'Tab', 'Tab', 'Tab');
    await visibleFocus(tracking);
    await expect(tracking).toHaveAttribute('aria-expanded', 'false');
    await keys('Tab');
    await visibleFocus(edit);
    await keys('Shift+Tab');
    await visibleFocus(tracking);
    await keys('Tab');
    await visibleFocus(edit);
  };
  return { keys, button, visibleFocus, navigateToReview };
}

test('link an action at 412px with the keyboard', async ({ page }, info) => {
  const alpha = await create(page, 'projects', { name: 'Alpha' });
  const beta = await create(page, 'projects', { name: 'Beta' });
  await create(page, 'actions', { title: 'Review', primaryProjectId: alpha.id });
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [alpha, beta] }));
  await page.setViewportSize({ width: 412, height: 800 });
  await page.goto('/');
  const { keys, button, visibleFocus, navigateToReview } = actionKeyboard(page);
  await expect(button('Alpha')).toBeVisible();
  await keys('Tab');
  await expect(button('Alpha')).toBeFocused();
  await keys('Enter');
  await navigateToReview();
  await keys('Enter');
  await expect(page.getByRole('heading', { name: 'Edit Action' })).toBeFocused();
  await keys('Tab', 'Tab', 'Tab', 'Tab');
  const trigger = button('Link to another project');
  await expect(page.getByRole('region', { name: 'Edit Action' })).toBeVisible();
  await expect(trigger).toBeFocused();
  await keys('Enter');
  const panel = page.getByRole('region', { name: 'Link to Another Project' });
  await visibleFocus(panel.getByRole('heading'));
  await keys('Tab', 'Tab');
  await visibleFocus(panel.getByRole('button', { name: 'Cancel' }));
  await keys('Enter');
  await visibleFocus(trigger);
  await keys('Shift+Tab');
  await expect(button('Save Action')).toBeFocused();
  await keys('Tab', 'Enter');
  await visibleFocus(panel.getByRole('heading'));
  await keys('Tab', 'ArrowDown');
  const select = page.getByRole('combobox', { name: 'Select Target Project' });
  await expect(select).toBeFocused();
  await expect(select).toHaveValue(beta.id);
  await audit(page, info, 'link');
  await keys('Tab');
  await expect(button('Confirm Link')).toBeFocused();
  await page.route('**/project-links', route => route.fulfill({ status: 403 }), { times: 1 });
  await keys('Enter');
  const alert = page.getByRole('alert');
  await expect(alert).toContainText('You do not have permission');
  await visibleFocus(alert);
  await expect(select).toHaveValue(beta.id);
  await audit(page, info, 'refused');
  await keys('Tab', 'Tab', 'Tab', 'Tab', 'Tab');
  await expect(select).toBeFocused();
  await keys('Tab');
  await expect(button('Confirm Link')).toBeFocused();
  const linked = page.waitForResponse(r => r.url().endsWith('/project-links'));
  await keys('Enter');
  expect((await linked).status()).toBe(204);
  const heading = page.getByRole('heading', { name: 'Create New Action' });
  await visibleFocus(heading);
  await expect(alert).toHaveCount(0);
  await keys('Tab');
  await expect(page.getByLabel('Action Title')).toBeFocused();
  await keys('Shift+Tab');
  await expect(button('Edit Review')).toBeFocused();
  await audit(page, info, 'linked');
});

test('retry a lost action patch response without overwriting a newer revision', async ({ page }) => {
  const project = await create(page, 'projects', { name: 'Action patch replay' });
  const action = await create(page, 'actions', { title: 'Review', primaryProjectId: project.id });
  const path = `/api/v1/actions/${action.id}`;
  const attempts: { key: string, revision: string, body: unknown, status: number }[] = [];
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [project] }));
  await page.route('**' + path, async route => {
    const request = route.request();
    if (request.method() !== 'PATCH') return route.continue();
    const headers = request.headers();
    const response = await route.fetch();
    attempts.push({
      key: headers['idempotency-key'], revision: headers['if-match'],
      body: request.postDataJSON(), status: response.status(),
    });
    if (attempts.length === 1) return route.abort('failed');
    await route.fulfill({ response });
  });
  await page.goto('/');
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  await button(project.name).click();
  await button('Edit Review').click();
  const title = page.getByLabel('Action Title');
  await title.fill('Reviewed');
  await button('Save Action').click();
  await expect(page.getByRole('alert')).toBeFocused();
  await expect(title).toHaveValue('Reviewed');
  expect(attempts[0].key).toBeTruthy();
  expect(attempts[0]).toMatchObject({
    revision: `"${action.revision}"`, body: { title: 'Reviewed', state: 'OPEN' }, status: 200,
  });
  const saved = { id: action.id, title: 'Reviewed', revision: action.revision + 1 };
  expect(await (await page.request.get(path)).json()).toMatchObject(saved);
  await button('Save Action').click();
  await expect(page.getByRole('heading', { name: 'Create New Action' })).toBeVisible();
  await expect(button('Save draft over current version')).toHaveCount(0);
  await expect(page.getByRole('alert')).toHaveCount(0);
  expect(attempts).toEqual([attempts[0], attempts[0]]);
  expect(await (await page.request.get(path)).json()).toMatchObject(saved);
});

test('save an action only after confirming the selected link can be discarded', async ({ page }) => {
  const source = await create(page, 'projects', { name: 'Draft source' });
  const target = await create(page, 'projects', { name: 'Draft target' });
  const action = await create(page, 'actions', { title: 'Review', primaryProjectId: source.id });
  const path = `/api/v1/actions/${action.id}`;
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [source, target] }));
  await page.goto('/');
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  await button(source.name).click();
  await button('Edit Review').click();
  const title = page.getByLabel('Action Title');
  await title.fill('Edited');
  await button('Link to another project').click();
  const select = page.getByLabel('Select Target Project');
  await select.selectOption(target.id);
  const writes: Request[] = [];
  page.on('request', request => {
    if (request.method() !== 'GET' && request.url().includes(path)) writes.push(request);
  });
  const prompts: string[] = [];
  page.on('dialog', dialog => {
    prompts.push(dialog.message());
    return prompts.length === 1 ? dialog.dismiss() : dialog.accept();
  });
  await button('Save Action').click();
  expect(prompts[0]).toMatch(/discard.*link/i);
  await expect(title).toHaveValue('Edited');
  await expect(select).toHaveValue(target.id);
  expect(writes).toHaveLength(0);
  await button('Save Action').click();
  await expect(button('Edit Edited')).toBeVisible();
  await expect(select).toHaveCount(0);
  expect(prompts).toEqual([prompts[0], prompts[0]]);
  expect(writes.map(request => request.method())).toEqual(['PATCH']);
  expect(await (await page.request.get(path)).json()).toMatchObject({ title: 'Edited', revision: action.revision + 1 });
  await button(target.name).click();
  await expect(page.getByRole('heading', { name: target.name, exact: true })).toBeVisible();
  await expect(page.getByText('No actions yet for this project.', { exact: true })).toBeVisible();
});

test('retry a lost project link response by keyboard at 412px', async ({ page }, info) => {
  const source = await create(page, 'projects', { name: 'Link replay source' });
  const target = await create(page, 'projects', { name: 'Replay target' });
  const action = await create(page, 'actions', { title: 'Review', primaryProjectId: source.id });
  const path = `/api/v1/actions/${action.id}/project-links`;
  const attempts: { key: string, revision: string, projectId: string, status: number }[] = [];
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [source, target] }));
  await page.route('**' + path, async route => {
    const headers = route.request().headers();
    const response = await route.fetch();
    attempts.push({
      key: headers['idempotency-key'], revision: headers['if-match'],
      projectId: route.request().postDataJSON().projectId, status: response.status(),
    });
    if (attempts.length === 1) return route.abort('failed');
    await route.fulfill({ response });
  });

  await page.setViewportSize({ width: 412, height: 800 });
  await page.goto('/');
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  await button(source.name).press('Enter');
  await button('Edit Review').press('Enter');
  await button('Link to another project').press('Enter');
  await page.keyboard.press('Tab');
  await page.keyboard.press('ArrowDown');
  const select = page.getByRole('combobox', { name: 'Select Target Project' });
  await expect(select).toHaveValue(target.id);
  await page.keyboard.press('Tab');
  const confirm = button('Confirm Link');
  const confirmation = page.getByRole('status').filter({ hasText: 'Action linked to the selected project.' });
  await expect(confirm).toBeFocused();
  const observation = await confirm.evaluateHandle(button => {
    const events: { event: string, pending: boolean, alert: boolean, active: string }[] = [];
    const record = (event: string) => {
      const alert = document.querySelector('[role="alert"]');
      const active = document.activeElement;
      events.push({
        event, pending: button.hasAttribute('disabled'), alert: !!alert,
        active: active === button ? 'confirm' : alert && active === alert ? 'alert' :
          active === document.body ? 'body' : 'other',
      });
    };
    const focus = () => record('focus');
    const observer = new MutationObserver(() => record('render'));
    observer.observe(document.body, { childList: true, subtree: true, attributeFilter: ['disabled'] });
    document.addEventListener('focusin', focus);
    record('before');
    return () => {
      observer.disconnect();
      document.removeEventListener('focusin', focus);
      record('check');
      return events;
    };
  });
  await page.keyboard.press('Enter');
  const alert = page.getByRole('alert');
  try {
    await expect(alert).toBeVisible();
  } finally {
    const events = await observation.evaluate(finish => finish());
    await observation.dispose();
    await info.attach('link-focus', {
      body: JSON.stringify({ retry: info.retry, status: attempts[0]?.status ?? null, events }),
      contentType: 'application/json',
    });
  }
  await expect(alert).toBeFocused();
  await expect(confirmation).toHaveCount(0);
  await expect(select).toHaveValue(target.id);
  await expect(page.getByRole('heading', { name: 'Create New Action' })).toHaveCount(0);
  expect(attempts[0].key).toBeTruthy();
  expect(attempts[0]).toMatchObject({ revision: `"${action.revision}"`, projectId: target.id, status: 204 });

  for (let i = 0; i < 6; i++) await page.keyboard.press('Tab');
  await expect(confirm).toBeFocused();
  const replay = page.waitForResponse(response => response.url().endsWith(path));
  await page.keyboard.press('Enter');
  expect((await replay).status()).toBe(204);
  expect(attempts).toEqual([attempts[0], attempts[0]]);
  await expect(page.getByRole('heading', { name: 'Create New Action' })).toBeFocused();
  await expect(confirmation).toBeVisible();
  await expect(alert).toHaveCount(0);
  await page.reload();
  await button(target.name).press('Enter');
  await expect(button('Edit Review')).toHaveCount(1);
  const current = await page.request.get(`/api/v1/actions/${action.id}`);
  expect(await current.json()).toMatchObject({ id: action.id, revision: action.revision + 1 });
});

test('link from a secondary project at 412px without offering either context', async ({ page }) => {
  const primary = await create(page, 'projects', { name: 'Source' });
  const secondary = await create(page, 'projects', { name: 'Secondary' });
  const action = await create(page, 'actions', { title: 'Review', primaryProjectId: primary.id });
  const path = `/api/v1/actions/${action.id}/project-links`;
  const response = await page.request.post(path, {
    headers: { 'Idempotency-Key': randomUUID(), 'If-Match': `"${action.revision}"` },
    data: { projectId: secondary.id },
  });
  expect(response.status()).toBe(204);
  const projects = [primary, secondary];
  await page.route('**/api/v1/projects', route => route.fulfill({ json: projects }));
  const writes: string[] = [];
  page.on('request', request => {
    if (request.method() === 'POST' && request.url().endsWith(path)) writes.push(request.postDataJSON().projectId);
  });
  await page.setViewportSize({ width: 412, height: 800 });
  await page.goto('/');
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  const trigger = button('Link to another project');
  const panel = page.getByRole('region', { name: 'Link to Another Project' });
  const select = panel.getByRole('combobox');
  const edit = async (project: string) => {
    await button(project).press('Enter');
    await expect(page.getByRole('heading', { name: project, exact: true })).toBeVisible();
    await button('Edit Review').press('Enter');
    await expect(page.getByRole('heading', { name: 'Edit Action' })).toBeFocused();
  };
  await edit(secondary.name);
  const title = page.getByLabel('Action Title');
  await title.fill('Draft');
  await trigger.press('Enter');
  await expect(panel).toContainText('No other projects available to link.');
  await expect(select).toHaveCount(0);
  await expect(button('Confirm Link')).toHaveCount(0);
  await page.keyboard.press('Tab');
  await expect(panel.getByRole('button', { name: 'Cancel' })).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(trigger).toBeFocused();
  await expect(title).toHaveValue('Draft');
  expect(writes).toEqual([]);

  const destination = await create(page, 'projects', { name: 'Destination' });
  projects.push(destination);
  await page.reload();
  await edit(primary.name);
  await trigger.press('Enter');
  await expect(select.locator('option')).toHaveText([
    '-- Choose a project --', `Secondary (${secondary.id})`, `Destination (${destination.id})`,
  ]);
  await edit(secondary.name);
  await trigger.press('Enter');
  await expect(select.locator('option')).toHaveText(['-- Choose a project --', `Destination (${destination.id})`]);
  await page.keyboard.press('Tab');
  await expect(select).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await expect(select).toHaveValue(destination.id);
  await page.keyboard.press('Tab');
  await expect(button('Confirm Link')).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(select).toBeFocused();
  await page.keyboard.press('Tab');
  const linked = page.waitForResponse(r => r.url().endsWith(path));
  await page.keyboard.press('Enter');
  expect((await linked).status()).toBe(204);
  expect(writes).toEqual([destination.id]);
  await page.reload();
  await button(destination.name).press('Enter');
  await expect(page.getByTestId('action-' + action.id)).toHaveCount(1);
  await expect(button('Edit Review')).toHaveCount(1);
});

test('choose a new link after a concurrent transfer at 412px by keyboard', async ({ page, request }) => {
  const a = await create(page, 'projects', { name: 'A' });
  const b = await create(page, 'projects', { name: 'B' });
  const c = await create(page, 'projects', { name: 'C' });
  const action = await create(page, 'actions', { title: 'Review', primaryProjectId: a.id });
  const path = `/api/v1/actions/${action.id}`;
  const links = path + '/project-links';
  const initial = await page.request.post(links, {
    headers: { 'Idempotency-Key': randomUUID(), 'If-Match': `"${action.revision}"` },
    data: { projectId: b.id },
  });
  expect(initial.status()).toBe(204);
  const current = await request.get(path);
  const etag = current.headers().etag;
  const writes: unknown[] = [];
  page.on('request', r => {
    if (r.method() !== 'GET') writes.push([r.method(), new URL(r.url()).pathname, r.postDataJSON()?.projectId, r.headers()['if-match']]);
  });
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [a, b, c] }));
  await page.setViewportSize({ width: 412, height: 800 });
  await page.goto('/');
  const { keys, button, navigateToReview } = actionKeyboard(page);
  const title = page.getByLabel('Action Title');
  const trigger = button('Link to another project');
  const panel = page.getByRole('region', { name: 'Link to Another Project' });
  const select = panel.getByRole('combobox');
  const submit = button('Confirm Link');
  await expect(button('B')).toBeVisible();
  await keys('Tab', 'Tab');
  await expect(button('B')).toBeFocused();
  await keys('Enter');
  await navigateToReview();
  await keys('Enter', 'Tab');
  await expect(title).toBeFocused();
  await keys('Control+a');
  await page.keyboard.type('Draft');
  await keys('Tab', 'Tab', 'Tab');
  await expect(trigger).toBeFocused();
  await keys('Enter', 'Tab', 'ArrowDown', 'Tab');
  await expect(select).toHaveValue(c.id);
  await expect(submit).toBeFocused();

  const transfer = await request.patch(path, {
    headers: { 'Idempotency-Key': randomUUID(), 'If-Match': etag },
    data: { primaryProjectId: c.id },
  });
  expect(transfer.status()).toBe(200);
  const stale = page.waitForResponse(r => r.url().endsWith(links));
  const read = page.waitForResponse(r => r.request().method() === 'GET' && r.url().endsWith(path));
  page.once('dialog', dialog => dialog.accept());
  await keys('Enter');
  expect((await stale).status()).toBe(412);
  const refreshed = await read;
  expect(refreshed.status()).toBe(200);
  expect(await refreshed.json()).toMatchObject({ id: action.id, primaryProjectId: c.id });
  const alert = page.getByRole('alert');
  await expect(alert).toContainText('412');
  await expect(alert).toBeFocused();
  await expect(alert).toBeInViewport();
  await expect(select.locator('option')).toHaveText(['-- Choose a project --', `A (${a.id})`]);
  await expect(select).toHaveValue('');
  await expect(submit).toBeDisabled();
  await keys('Enter', 'Tab', 'Tab', 'Tab', 'Tab', 'Tab');
  await expect(select).toBeFocused();
  await keys('Tab');
  await expect(panel.getByRole('button', { name: 'Cancel' })).toBeFocused();
  await keys('Enter');
  await expect(trigger).toBeFocused();
  await expect(title).toHaveValue('Draft');
  expect(writes).toEqual([['POST', links, c.id, etag]]);
  await keys('Enter', 'Tab');
  await expect(select).toHaveValue('');
  await keys('ArrowDown', 'Tab', 'Shift+Tab');
  await expect(select).toBeFocused();
  await expect(select).toHaveValue(a.id);
  await keys('Tab');
  await expect(submit).toBeFocused();
  const linked = page.waitForResponse(r => r.url().endsWith(links));
  page.once('dialog', dialog => dialog.accept());
  await keys('Enter');
  expect((await linked).status()).toBe(204);
  await expect(page.getByRole('heading', { name: 'Create New Action' })).toBeFocused();
  await page.reload();
  await expect(button('A')).toBeVisible();
  for (const project of [a, b, c]) {
    await keys('Tab');
    await expect(button(project.name)).toBeFocused();
    const list = page.waitForResponse(r => r.url().endsWith(`/projects/${project.id}/actions?includeLinked=true`));
    await keys('Enter');
    expect(await (await list).json()).toEqual([
      expect.objectContaining({ id: action.id, title: 'Review', primaryProjectId: c.id }),
    ]);
    await expect(page.getByTestId('action-' + action.id)).toHaveCount(1);
  }
  expect(writes).toEqual([['POST', links, c.id, etag], ['POST', links, a.id, refreshed.headers().etag]]);
});

test('linked action and long identifiers reflow without horizontal scrolling', async ({ page }) => {
  const name = 'Project'.repeat(10);
  const title = 'Action'.repeat(12);
  const primary = await create(page, 'projects', { name: 'Primary' });
  const linked = await create(page, 'projects', { name });
  const action = await create(page, 'actions', { title, primaryProjectId: primary.id });
  const response = await page.request.post(`/api/v1/actions/${action.id}/project-links`, {
    headers: { 'Idempotency-Key': randomUUID(), 'If-Match': `"${action.revision}"` },
    data: { projectId: linked.id },
  });
  expect(response.status()).toBe(204);
  await page.route('**/api/v1/projects', route => route.fulfill({ json: [primary, linked] }));
  await page.goto('/');
  await page.getByRole('button', { name, exact: true }).click();
  await expect(page.getByTestId('project-id')).toContainText(linked.id);
  await expect(page.getByTestId('action-' + action.id)).toContainText(action.id);
  const edit = page.getByRole('button', { name: 'Edit ' + title });
  await expect(edit).toBeVisible();

  for (const width of [1280, 1440, 412]) {
    await page.setViewportSize({ width, height: 900 });
    for (const size of ['100%', '200%']) {
      await test.step(`${width}px, CSS text ${size}`, async () => {
        await page.evaluate(async size => {
          document.documentElement.style.fontSize = size;
          await document.fonts.ready;
        }, size);
        await edit.evaluate(button => button.scrollIntoView({ block: 'center' }));
        await expect(edit).toBeInViewport({ ratio: 1 });
        await edit.click({ trial: true });
        const layout = await page.evaluate(() => {
          const { scrollWidth, clientWidth } = document.documentElement;
          const clipped = [...document.querySelectorAll('button, h2, h4, header span, li p')]
            .filter(el => el.scrollWidth > el.clientWidth || el.scrollHeight > el.clientHeight)
            .map(el => el.textContent);
          return { scrollWidth, clientWidth, clipped };
        });
        expect(layout).toEqual({ scrollWidth: width, clientWidth: width, clipped: [] });
      });
    }
  }
});

test('a delayed 403 preserves the project name and blocks repeated Enter', async ({ page }) => {
  const name = 'Denied ' + randomUUID();
  const posts: string[] = [];
  let refuse!: () => void;
  const pending = new Promise<void>(resolve => { refuse = resolve; });
  await page.route('**/api/v1/projects', async route => {
    if (route.request().method() !== 'POST') return route.continue();
    posts.push(route.request().postDataJSON().name);
    await pending;
    await route.fulfill({ status: 403 });
  });
  await page.goto('/');
  const input = page.getByLabel('Project Name');
  const item = page.getByRole('button', { name, exact: true });
  await input.focus();
  await page.keyboard.type(name);
  await page.keyboard.press('Enter');
  await expect.poll(() => posts).toEqual([name]);
  await expect(input).toBeDisabled();
  await expect(page.getByRole('button', { name: 'Creating...' })).toBeDisabled();
  await page.keyboard.type('Beta');
  await page.keyboard.press('Enter');
  await expect(input).toHaveValue(name);
  await expect(item).toHaveCount(0);

  refuse();
  await expect(page.getByRole('alert')).toContainText('Failed to create project');
  await expect(item).toHaveCount(0);
  await expect(input).toHaveValue(name);
  await expect(input).toBeEditable();
  await input.press('End');
  await page.keyboard.type('B');
  await expect(input).toHaveValue(name + 'B');
  await expect(page.getByRole('button', { name: 'Create Project' })).toBeEnabled();
  expect(posts).toEqual([name]);
});

for (const resource of ['projects', 'actions']) {
  test(`retrying a lost POST response creates one record in ${resource}`, async ({ page }) => {
    const project = resource === 'actions' ? await create(page, 'projects', { name: 'Action replay source' }) : null;
    const value = 'Lost response ' + randomUUID();
    const attempts: { key: string, id: string }[] = [];
    await page.route('**/api/v1/' + resource, async route => {
      if (route.request().method() !== 'POST') return route.continue();
      const key = route.request().headers()['idempotency-key'];
      const response = await route.fetch();
      expect(response.status()).toBe(201);
      attempts.push({ key, id: (await response.json()).id });
      if (attempts.length === 1) return route.abort('failed');
      await route.fulfill({ response });
    });
    const selectProject = async () => {
      if (!project) return;
      const button = page.getByRole('button', { name: project.name, exact: true });
      await expect(button).toHaveCount(1);
      await button.click();
    };
    await page.goto('/');
    await selectProject();
    const input = page.getByLabel(project ? 'Action Title' : 'Project Name');
    const submit = page.getByRole('button', { name: project ? 'Save Action' : 'Create Project' });
    const item = page.getByRole(project ? 'heading' : 'button', { name: value, exact: true });
    await input.fill(value);
    await submit.click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(input).toHaveValue(value);
    await expect(item).toHaveCount(0);
    await submit.click();
    await expect(input).toHaveValue('');
    expect(attempts[0].key).toBeTruthy();
    expect(attempts[0].id).toMatch(/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i);
    expect(attempts).toEqual([attempts[0], attempts[0]]);
    await expect(item).toBeVisible();
    await page.reload();
    await selectProject();
    await expect(item).toHaveCount(1);
    await expect(item).toBeVisible();
  });
}
