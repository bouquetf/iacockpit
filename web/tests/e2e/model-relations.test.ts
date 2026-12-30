import { expect, test } from '@playwright/test';
import { randomUUID } from 'node:crypto';
import type { ModelDraft, ModelDraftRequest, ProjectDTO } from '@/generated';

test('correct the interview limit and reload both interviews for one application', async ({ request }) => {
  const projectResponse = await request.post('/api/v1/projects', {
    headers: { 'Idempotency-Key': randomUUID() },
    data: { name: 'Recruitment ' + randomUUID() },
  });
  expect(projectResponse.status()).toBe(201);
  const project: ProjectDTO = await projectResponse.json();
  const collection = `/api/v1/projects/${project.id}/model-drafts`;
  const headers = { 'Idempotency-Key': randomUUID() };
  const examples = [{ source: 'A', targets: ['First', 'Second'] }];
  function submit(max: number) {
    const data: ModelDraftRequest = {
      name: 'Recruitment',
      types: [
        { name: 'Application', properties: [{ name: 'Title', kind: 'text', required: true }] },
        { name: 'Interview', properties: [{ name: 'Date', kind: 'date', required: true }] },
      ],
      relations: [{ name: 'Interviews', source: 'Application', target: 'Interview', min: 0, max, examples }],
    };
    return request.post(collection, { headers, data });
  }

  const rejected = await submit(1);
  expect(rejected.status()).toBe(400);
  expect(rejected.headers()['content-type']).toContain('application/problem+json');
  expect(await rejected.json()).toMatchObject({
    errors: [{ path: 'relations[0].examples[0].targets', message: 'Target count must be at most 1.' }],
  });

  const created = await submit(2);
  expect(created.status()).toBe(201);
  const draft: ModelDraft = await created.json();
  expect(draft.relations).toEqual([{
    id: expect.any(String), name: 'Interviews', min: 0, max: 2, examples,
    sourceTypeId: draft.types[0].id, targetTypeId: draft.types[1].id,
  }]);
  const location = created.headers().location;
  expect(new URL(location, created.url()).pathname).toBe(`${collection}/${draft.id}`);
  expect(created.headers().etag).toBe('"0"');
  const read = await request.get(location);
  expect(read.status()).toBe(200);
  expect(read.headers().etag).toBe(created.headers().etag);
  expect(await read.json()).toEqual(draft);
  const replay = await submit(2);
  expect(replay.status()).toBe(201);
  expect(await replay.json()).toEqual(draft);
  expect((await submit(3)).status()).toBe(409);
  expect((await submit(1)).status()).toBe(400);
});
