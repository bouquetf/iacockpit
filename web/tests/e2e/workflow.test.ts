import { test, expect, type Page, type Request } from '@playwright/test';
import { randomUUID } from 'node:crypto';
import type { ProjectDTO } from '@/generated';

const projectsPath = '/api/v1/projects';

async function readProjects(page: Page): Promise<ProjectDTO[]> {
  const result = await page.request.get(projectsPath);
  expect(result.status()).toBe(200);
  return result.json();
}

async function saveProject(page: Page, project: ProjectDTO, patches: Request[], changes: { name?: string, description: string }) {
  const saved = page.getByText('Project saved.');
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  await page.route('**' + projectsPath + '/' + project.id, async route => {
    if (route.request().method() === 'PATCH') await gate;
    await route.continue();
  });
  try {
    await page.getByRole('button', { name: 'Save Project' }).press('Enter');
    await expect.poll(() => patches.length).toBe(1);
    await expect(saved).toHaveCount(0);
    expect(new URL(patches[0].url()).pathname).toBe(projectsPath + '/' + project.id);
    expect(patches[0].postDataJSON()).toEqual(changes);
    expect(patches[0].headers()['if-match']).toBe('"' + project.revision + '"');
    expect(patches[0].headers()['idempotency-key']).toBeTruthy();
  } finally {
    release();
  }
  const status = (await patches[0].response())?.status();
  expect(status).toBe(200);
  await expect(saved).toBeVisible();
  return status;
}

for (const [label, raw] of [['NBSP', '\u00A0'], ['ASCII space', ' ']]) {
  test('rejects project creation locally with ' + label, async ({ page }) => {
    const mutations: Request[] = [];
    page.on('request', request => {
      if (['POST', 'PATCH'].includes(request.method())) mutations.push(request);
    });
    await page.goto('/');
    const before = await readProjects(page);
    const input = page.getByLabel('Project Name');
    await input.fill(raw);
    await expect(input).toHaveAttribute('aria-invalid', 'true');
    await expect(input).toHaveAccessibleDescription('Enter a non-blank project name.');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Create Project' })).toBeDisabled();
    await input.press('Enter');
    await expect(input).toHaveValue(raw);
    expect(await readProjects(page)).toEqual(before);
    await expect(page.getByRole('navigation', { name: 'Project list' }).getByRole('button')).toHaveCount(before.length);
    expect(mutations).toHaveLength(0);
    await test.info().attach('project-name-' + label, {
      body: JSON.stringify({ raw, input: await input.inputValue(), localRefusal: true, mutations }),
      contentType: 'application/json',
    });
  });
}

test('identifies a blank project by UUID and requires a rename before saving its draft', async ({ page }) => {
  expect(process.env.UI_CONTAINER, 'Seed projects only in the isolated UI stack').toBe('1');
  const response = await page.request.post(projectsPath, {
    headers: { 'Idempotency-Key': randomUUID() }, data: { name: '\u00A0' },
  });
  expect(response.status()).toBe(201);
  const created: ProjectDTO = await response.json();
  expect(created.name).toBe('\u00A0');
  expect(created.id).toMatch(/^[a-f0-9-]{36}$/);
  const patches: Request[] = [];
  page.on('request', request => {
    if (request.method() === 'PATCH') patches.push(request);
  });
  await page.goto('/');
  const list = page.getByRole('navigation', { name: 'Project list' });
  const item = list.getByRole('button', { name: created.id, exact: true });
  await expect(item).toBeVisible();
  await expect(item).toHaveText(created.id!);
  await item.press('Enter');
  const id = page.getByTestId('project-id');
  await expect(id).toHaveText('ID: ' + created.id);
  await page.getByRole('button', { name: 'Edit Project' }).press('Enter');
  const name = page.getByLabel('Name', { exact: true });
  const description = page.getByLabel('Project description');
  const save = page.getByRole('button', { name: 'Save Project' });
  const changes = { name: 'Recovered ' + created.id, description: 'Preserved draft' };
  await description.fill(changes.description);
  await expect(name).toHaveValue('\u00A0');
  await expect(name).toHaveAttribute('aria-invalid', 'true');
  await expect(name).toHaveAccessibleDescription(/Rename this project before saving changes/);
  await expect(page.getByRole('alert')).toBeVisible();
  await expect(save).toBeDisabled();
  await name.press('Enter');
  await expect(page.getByText('Project saved.')).toHaveCount(0);
  expect((await readProjects(page)).find(p => p.id === created.id)).toMatchObject({
    name: created.name, revision: created.revision, description: created.description,
  });
  expect(patches).toHaveLength(0);

  await name.fill(changes.name);
  await expect(description).toHaveValue(changes.description);
  await expect(page.getByRole('alert')).toHaveCount(0);
  await expect(save).toBeEnabled();
  await saveProject(page, created, patches, changes);
  await page.reload();
  await expect(item).toHaveCount(0);
  await list.getByRole('button', { name: changes.name, exact: true }).press('Enter');
  await expect(id).toHaveText('ID: ' + created.id);
  expect((await readProjects(page)).filter(p => p.id === created.id)).toMatchObject([{
    ...changes, revision: created.revision! + 1, status: created.status,
  }]);
  expect(patches).toHaveLength(1);
});

for (const [label, raw] of [['ordinary', 'Alpha'], ['internal NBSP', 'Alpha\u00A0Beta']]) {
  test('project creation and description edit with ' + label, async ({ page }) => {
    const button = (name: string) => page.getByRole('button', { name, exact: true });
    const items = page.getByRole('navigation', { name: 'Project list' }).getByRole('button');
    const input = page.getByLabel('Project Name');
    const alert = page.getByRole('alert');
    const posts: Request[] = [];
    const patches: Request[] = [];
    const evidence: Record<string, unknown> = { raw };
    page.on('request', request => {
      if (request.method() === 'POST' && request.url().endsWith(projectsPath)) posts.push(request);
      if (request.method() === 'PATCH') patches.push(request);
    });
    try {
      await page.goto('/');
      const before = await readProjects(page);
      await input.fill(raw);
      evidence.input = await input.inputValue();
      expect(evidence.input).toBe(raw);
      const create = button('Create Project');
      await expect(create).toBeEnabled();
      await create.press('Enter');
      await expect.poll(() => posts.length).toBe(1);
      const response = await posts[0].response();
      evidence.postStatus = response?.status();
      expect(evidence.postStatus).toBe(201);
      expect(posts[0].postDataJSON()).toEqual({ name: raw });
      const projects = await readProjects(page);
      evidence.added = projects.filter(p => !before.some(old => old.id === p.id));
      const created: ProjectDTO = await response!.json();
      expect(created.id).toMatch(/^[a-f0-9-]{36}$/);
      expect(created.name).toBe(raw);
      expect(evidence.added).toMatchObject([{
        id: created.id, name: created.name, status: created.status, ownerId: created.ownerId,
        revision: created.revision, description: created.description,
      }]);
      const index = projects.findIndex(p => p.id === created.id);
      await expect(items).toHaveCount(projects.length);
      const item = items.nth(index);
      expect(await item.textContent()).toBe(raw);
      const cdp = await page.context().newCDPSession(page);
      const { root } = await cdp.send('DOM.getDocument');
      const { nodeIds } = await cdp.send('DOM.querySelectorAll', {
        nodeId: root.nodeId, selector: 'nav[aria-label="Project list"] button',
      });
      const { nodes } = await cdp.send('Accessibility.getPartialAXTree', {
        nodeId: nodeIds[index], fetchRelatives: false,
      });
      await cdp.detach();
      expect(nodes[0].role?.value).toBe('button');
      const accessibleName = nodes[0].name?.value;
      evidence.accessibleName = accessibleName;
      expect(accessibleName).toBe(raw);
      await input.press('Shift+Tab');
      for (let i = projects.length - 1; i > index; i--) await page.keyboard.press('Shift+Tab');
      await expect(item).toBeFocused();
      await page.keyboard.press('Enter');
      const id = page.getByTestId('project-id');
      await expect(id).toHaveText('ID: ' + created.id);
      await button('Edit Project').press('Enter');
      const name = page.getByLabel('Name', { exact: true });
      const description = page.getByLabel('Project description');
      const save = button('Save Project');
      await expect(name).toHaveValue(raw);
      await description.fill('Description only');
      await expect(save).toBeEnabled();
      await expect(name).toHaveAttribute('aria-invalid', 'false');
      await expect(alert).toHaveCount(0);
      evidence.patchStatus = await saveProject(page, created, patches, { description: 'Description only' });
      await page.reload();
      const after = await readProjects(page);
      const position = after.findIndex(p => p.id === created.id);
      evidence.reloaded = after[position];
      expect(after[position]).toMatchObject({
        id: created.id, name: raw, revision: created.revision! + 1,
      });
      expect(after[position].description).toBe('Description only');
      await items.nth(position).press('Enter');
      await expect(id).toHaveText('ID: ' + created.id);
      expect(posts).toHaveLength(1);
      expect(patches).toHaveLength(1);
    } finally {
      evidence.posts = posts.map(request => request.postDataJSON());
      evidence.patches = patches.map(request => request.postDataJSON());
      await test.info().attach('project-name-' + label, {
        body: JSON.stringify(evidence, null, 2), contentType: 'application/json',
      });
    }
  });
}

test('keyboard project edits persist under the original UUID', async ({ page }) => {
  const historical = `Historical ${randomUUID()}`;
  const original = `Original ${Date.now()}`;
  const renamed = `Renamed ${Date.now()}`;
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  await page.goto('/');
  await page.getByLabel('Project Name').fill(historical);
  await button('Create Project').press('Enter');
  await button(historical).press('Enter');
  const id = page.getByTestId('project-id');
  await expect(id).toHaveText(/^ID: [a-f0-9-]{36}$/);
  const historicalId = await id.innerText();
  await page.getByLabel('Project Name').fill(original);
  await button('Create Project').press('Enter');
  await button(original).press('Enter');
  await expect(page.getByRole('heading', { name: original })).toBeVisible();
  await expect(page.getByText('No actions yet for this project.')).toBeVisible();
  await expect(id).not.toHaveText(historicalId);
  const before = await id.innerText();
  await button('Edit Project').press('Enter');
  await expect(page.getByLabel('Name', { exact: true })).toBeFocused();
  await page.keyboard.press('Control+a');
  await page.keyboard.type(renamed);
  await page.keyboard.press('Tab');
  await page.keyboard.type('New description');
  await page.keyboard.press('Tab');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Tab');
  await expect(button('Save Project')).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.getByText('Project saved.')).toBeVisible();
  await expect(button(renamed)).toHaveAttribute('aria-current', 'page');
  await expect(button(original)).toHaveCount(0);
  await page.reload();
  await button(renamed).press('Enter');
  await expect(id).toHaveText(before);
  await expect(page.getByRole('heading', { name: renamed })).toBeVisible();
  await expect(page.getByText('New description')).toBeVisible();
  await expect(page.getByText('Status: ACTIVE')).toBeVisible();
  await expect(page.getByText('No actions yet for this project.')).toBeVisible();
  await button(historical).press('Enter');
  await expect(id).toHaveText(historicalId);
  await expect(page.getByText('Status: INCUBATION')).toBeVisible();
});

test('Unicode project names survive description edits and use code point limits', async ({ page }) => {
  const rocket = '\u{1F680}';
  const original = rocket.repeat(128);
  const description = 'Updated without renaming';
  const button = (name: string) => page.getByRole('button', { name, exact: true });
  const id = page.getByTestId('project-id');
  const name = page.getByLabel('Name', { exact: true });
  const save = button('Save Project');
  await page.goto('/');
  await page.getByLabel('Project Name').fill(original);
  await button('Create Project').click();
  await button(original).click();
  await expect(id).toHaveText(/^ID: [a-f0-9-]{36}$/);
  const before = await id.innerText();
  await button('Edit Project').click();
  await page.getByLabel('Project description').fill(description);
  await expect(save).toBeEnabled();
  await save.click();
  await expect(page.getByText('Project saved.')).toBeVisible();
  await page.reload();
  await button(original).click();
  await expect(id).toHaveText(before);
  await expect(page.getByRole('heading', { name: original, exact: true })).toBeVisible();
  await expect(page.getByText(description, { exact: true })).toBeVisible();

  await button('Edit Project').click();
  await name.selectText();
  const limit = rocket.repeat(254) + 'A';
  await page.keyboard.insertText(limit);
  await expect(name).toHaveValue(limit);
  await expect(save).toBeEnabled();
  await page.keyboard.type('B');
  await expect(name).toHaveValue(limit + 'B');
  await expect(name).toHaveAttribute('aria-invalid', 'true');
  await expect(save).toBeDisabled();
  await name.press('Backspace');
  await expect(save).toBeEnabled();
  await save.click();
  await expect(button(limit)).toHaveAttribute('aria-current', 'page');
  await expect(id).toHaveText(before);
});

for (const input of ['keyboard', 'pointer']) {
  test(`switching projects isolates action drafts by ${input}`, async ({ page }) => {
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('/');
    const alpha = `Alpha ${Date.now()}`;
    const beta = `Beta ${Date.now()}`;
    const button = (name: string) => page.getByRole('button', { name, exact: true });
    const activate = (name: string) => input === 'keyboard' ? button(name).press('Enter') : button(name).click();
    for (const name of [alpha, beta]) {
      await page.getByLabel('Project Name').fill(name);
      await activate('Create Project');
      await expect(button(name)).toBeVisible();
    }

    await activate(alpha);
    const title = page.getByLabel('Action Title');
    await title.fill('Initial');
    await activate('Save Action');
    const initial = page.locator('[data-testid^="action-"]').filter({ hasText: 'Initial' });
    await expect(initial).toBeVisible();
    const initialId = await initial.getAttribute('data-testid');
    await activate('Edit Initial');
    await title.fill('Draft');
    page.once('dialog', dialog => dialog.dismiss());
    await activate(beta);
    await expect(button(alpha)).toHaveAttribute('aria-current', 'page');
    await expect(title).toHaveValue('Draft');

    const writes: string[] = [];
    page.on('request', request => {
      if (request.method() !== 'GET') writes.push(`${request.method()} ${new URL(request.url()).pathname}`);
    });
    page.once('dialog', dialog => dialog.accept());
    await activate(beta);
    await expect(button(beta)).toHaveAttribute('aria-current', 'page');
    await expect(page.getByRole('heading', { name: beta })).toBeVisible();
    await expect(page.getByText('Create New Action')).toBeVisible();
    await expect(title).toHaveValue('');
    const betaId = (await page.getByTestId('project-id').innerText()).replace('ID: ', '');
    await title.fill('From Beta');
    const saving = page.waitForRequest(req => req.method() === 'POST' && req.url().endsWith('/api/v1/actions'));
    await activate('Save Action');
    expect((await saving).postDataJSON()).toMatchObject({ title: 'From Beta', primaryProjectId: betaId });
    await expect(page.getByRole('heading', { name: 'From Beta' })).toBeVisible();
    await activate(alpha);
    await expect(title).toHaveValue('');
    await expect(page.getByTestId(initialId!)).toContainText('Initial');
    expect(writes).toEqual(['POST /api/v1/actions']);

    await page.reload();
    await activate(alpha);
    await expect(page.getByTestId(initialId!).getByRole('heading')).toHaveText('Initial');
    await expect(page.getByRole('heading', { name: 'From Beta' })).toHaveCount(0);
    await activate(beta);
    await expect(page.getByRole('heading', { name: 'From Beta' })).toBeVisible();
    await expect(page.getByTestId(initialId!)).toHaveCount(0);
  });
}

test('projects and actions persist, retain UUIDs, and share secondary links', async ({ page }) => {
  const p1Name = `Project 1 - ${Date.now()}`;
  const p2Name = `Project 2 - ${Date.now()}`;
  const action1Title = `Action 1 - ${Date.now()}`;
  const action2Title = `Action 2 - ${Date.now()}`;
  const uuid = /[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/;
  const projectId = page.getByTestId('project-id');
  const selectProject = async (name: string) => {
    await page.getByRole('button', { name, exact: true }).click();
    await expect(page.getByRole('heading', { name, exact: true })).toBeVisible();
    await expect(projectId).toBeVisible();
    const text = await projectId.innerText();
    expect(text).toMatch(new RegExp(`^ID: ${uuid.source}`));
    return text.slice('ID: '.length);
  };
  const actions = page.getByRole('list', { name: 'Actions list' }).getByRole('listitem');
  const actionByTitle = (name: string) => actions.filter({
    has: page.getByRole('heading', { name, exact: true }),
  });
  const initialId = async (title: string) => {
    const details = actionByTitle(title).getByRole('paragraph');
    await expect(details).toBeVisible();
    const text = await details.innerText();
    expect(text).toMatch(new RegExp(`^Status: OPEN \\| ID: ${uuid.source}`));
    return text.slice('Status: OPEN | ID: '.length);
  };
  const expectAction = async (title: string, id: string, state: string) => {
    await expect(page.getByTestId(`action-${id}`)).toHaveCount(1);
    const action = actionByTitle(title);
    await expect(action).toHaveCount(1);
    const details = action.getByRole('paragraph');
    await expect(details).toBeVisible();
    await expect(details).toHaveText(`Status: ${state} | ID: ${id}`, { useInnerText: true });
  };

  await page.goto('/');

  // Create Project 1
  await page.getByLabel('Project Name').fill(p1Name);
  await page.getByRole('button', { name: 'Create Project' }).click();
  await expect(page.getByRole('button', { name: p1Name })).toBeVisible();

  // Create Project 2
  await page.getByLabel('Project Name').fill(p2Name);
  await page.getByRole('button', { name: 'Create Project' }).click();
  await expect(page.getByRole('button', { name: p2Name })).toBeVisible();

  // Select Project 1 and create Action 1
  const p1Id = await selectProject(p1Name);
  await page.getByLabel('Action Title').fill(action1Title);
  await page.getByRole('button', { name: 'Save Action' }).click();
  const action1 = actionByTitle(action1Title);
  const action1Id = await initialId(action1Title);

  // Select Project 2 and create Action 2
  const p2Id = await selectProject(p2Name);
  expect(p2Id).not.toBe(p1Id);
  await page.getByLabel('Action Title').fill(action2Title);
  await page.getByRole('button', { name: 'Save Action' }).click();
  const action2Id = await initialId(action2Title);
  expect(action2Id).not.toBe(action1Id);

  // Edit Action 1 in Project 1
  await page.getByRole('button', { name: p1Name }).click();
  await action1.getByRole('button', { name: `Edit ${action1Title}` }).click();
  await page.getByLabel('Status').selectOption('IN_PROGRESS');
  await page.getByRole('button', { name: 'Save Action' }).click();
  await expectAction(action1Title, action1Id, 'IN_PROGRESS');

  // Reload and verify persistence
  await page.reload();
  expect(await selectProject(p1Name)).toBe(p1Id);
  await expectAction(action1Title, action1Id, 'IN_PROGRESS');

  // Verify Project 2 doesn't have Action 1 yet
  expect(await selectProject(p2Name)).toBe(p2Id);
  await expectAction(action2Title, action2Id, 'OPEN');
  await expect(page.getByTestId(`action-${action1Id}`)).toHaveCount(0);

  // Link Action 1 to Project 2
  await page.getByRole('button', { name: p1Name }).click();
  await page.getByTestId(`action-${action1Id}`).getByRole('button', { name: `Edit ${action1Title}` }).click();

  await page.getByRole('button', { name: 'Link to another project' }).click();
  await page.getByLabel('Select Target Project').selectOption({ label: `${p2Name} (${p2Id})` });
  await page.getByRole('button', { name: 'Confirm Link' }).click();
  await expect(page.getByText('Action linked to the selected project.')).toBeVisible();

  // Verify Action 1 is now in Project 2
  expect(await selectProject(p2Name)).toBe(p2Id);
  await expectAction(action1Title, action1Id, 'IN_PROGRESS');
  await expectAction(action2Title, action2Id, 'OPEN');

  // Reload and verify persistence of link
  await page.reload();
  expect(await selectProject(p2Name)).toBe(p2Id);
  await expectAction(action1Title, action1Id, 'IN_PROGRESS');
  await expectAction(action2Title, action2Id, 'OPEN');
});
