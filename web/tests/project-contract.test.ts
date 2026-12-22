import { afterEach, expect, expectTypeOf, test, vi } from 'vitest'
import { projectApi } from '@/api'
import type { ProjectDTO } from '@/generated'

afterEach(() => vi.unstubAllGlobals())

test('project edits require the current ETag', () => {
  const command = { id: 'project', idempotencyKey: 'edit', projectPatchRequest: { name: 'Beta' } }
  expectTypeOf(projectApi.apiV1ProjectsIdPatch).toBeCallableWith({ ...command, ifMatch: '"0"' })
  // @ts-expect-error A project edit requires the current ETag.
  expectTypeOf(projectApi.apiV1ProjectsIdPatch).toBeCallableWith(command)
})

test('project commands and reads return the generated project type', () => {
  expectTypeOf(projectApi.apiV1ProjectsPost).returns.toEqualTypeOf<Promise<ProjectDTO>>()
  expectTypeOf(projectApi.apiV1ProjectsIdGet).returns.toEqualTypeOf<Promise<ProjectDTO>>()
  expectTypeOf(projectApi.apiV1ProjectsIdPatch).returns.toEqualTypeOf<Promise<ProjectDTO>>()
})

test('project methods use same-origin URLs, decode dates and expose raw headers', async () => {
  const id = 'ab984647-d018-44fe-9d6f-6a83ea12c188'
  const path = '/api/v1/projects'
  const item = `${path}/${id}`
  const createdAt = '2026-12-20T14:30:00Z'
  const project = { id, name: 'Alpha', status: 'INCUBATION', revision: 0, ownerId: 'owner', createdAt, updatedAt: createdAt }
  const fetchApi = vi.fn(async (_url: string, init: RequestInit) => {
    const created = init.method === 'POST'
    const body = init.method === 'PATCH' ? { ...project, revision: 1, name: 'Beta' } : project
    const headers = new Headers({ 'Content-Type': 'application/json', ETag: `"${body.revision}"` })
    if (created) headers.set('Location', item)
    return new Response(JSON.stringify(body), { status: created ? 201 : 200, headers })
  })
  vi.stubGlobal('fetch', fetchApi)
  const create = { idempotencyKey: 'create', projectCreateRequest: { name: 'Alpha' } }
  const update = { id, idempotencyKey: 'edit', ifMatch: '"0"', projectPatchRequest: { name: 'Beta' } }
  const decoded = { ...project, createdAt: new Date(createdAt), updatedAt: new Date(createdAt) }
  expect(await projectApi.apiV1ProjectsPost(create)).toMatchObject(decoded)
  expect(await projectApi.apiV1ProjectsIdGet({ id })).toMatchObject(decoded)
  expect(await projectApi.apiV1ProjectsIdPatch(update)).toMatchObject({ ...decoded, name: 'Beta', revision: 1 })
  expect(fetchApi.mock.calls.map(([url, init]) => [url, init.method])).toEqual([
    [path, 'POST'], [item, 'GET'], [item, 'PATCH'],
  ])
  const raw = await projectApi.apiV1ProjectsPostRaw(create)
  expect(raw.raw.headers.get('Location')).toBe(item)
  expect(raw.raw.headers.get('ETag')).toBe('"0"')
  expect((await projectApi.apiV1ProjectsIdGetRaw({ id })).raw.headers.get('ETag')).toBe('"0"')
  expect((await projectApi.apiV1ProjectsIdPatchRaw(update)).raw.headers.get('ETag')).toBe('"1"')
})
