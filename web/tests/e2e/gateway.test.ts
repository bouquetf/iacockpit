import { expect, test } from '@playwright/test';
import { randomUUID } from 'node:crypto';
import { unlink, writeFile } from 'node:fs/promises';
import type { ProjectDTO } from '@/generated';

for (const width of [1280, 1440, 412]) {
  test('gateway outage protects a project draft at ' + width, async ({ page }) => {
    expect(process.env.UI_CONTAINER).toBe('1');
    await page.setViewportSize({ width, height: 800 });
    const name = 'Gateway ' + randomUUID();
    const response = await page.request.post('/api/v1/projects', {
      headers: { 'Idempotency-Key': randomUUID() }, data: { name },
    });
    expect(response.status()).toBe(201);
    const project: ProjectDTO = await response.json();
    const path = '/api/v1/projects/' + project.id;
    await page.goto('/');
    await page.getByRole('button', { name, exact: true }).press('Enter');
    const edit = page.getByRole('button', { name: 'Edit Project' });
    await edit.press('Enter');
    const field = page.getByLabel('Name', { exact: true });
    await expect(field).toBeFocused();
    const draft = 'Preserved ' + width;
    await field.fill(draft);
    const save = page.getByRole('button', { name: 'Save Project' });
    const fault = '/faults/gateway-down';
    await writeFile(fault, '', { flag: 'wx' });
    try {
      const pending = page.waitForResponse(r => r.request().method() === 'PATCH' && r.url().endsWith(path));
      await save.press('Enter');
      const failed = await pending;
      expect(failed.status()).toBe(503);
      expect(await failed.text()).toBe('');
      await expect(page.getByRole('alert')).toContainText('Could not save this project');
      await expect(field).toHaveValue(draft);
      await expect(page.getByText('Project saved.')).toHaveCount(0);
    } finally {
      await unlink(fault);
    }
    const original = await page.request.get(path);
    expect(original.status()).toBe(200);
    expect(await original.json()).toMatchObject({ name, revision: project.revision });
    await save.press('Enter');
    await expect(page.getByText('Project saved.')).toBeVisible();
    await expect(edit).toBeFocused();
    const updated = await page.request.get(path);
    expect(await updated.json()).toMatchObject({ name: draft, revision: project.revision! + 1 });
  });
}
