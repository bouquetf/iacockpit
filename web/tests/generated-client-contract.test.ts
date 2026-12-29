import { expect, expectTypeOf, it } from 'vitest'
import {
  ActionCreateRequestFromJSON, ActionCreateRequestToJSON,
  ActionDTOFromJSON, ActionDTOToJSON,
  ActionPatchRequestFromJSON, ActionPatchRequestToJSON,
  ActionProjectLinkRequestFromJSON, ActionProjectLinkRequestToJSON,
  ActionState, ActionStateToJSONTyped,
  anyToJSON, BlobApiResponse, canConsumeForm, COLLECTION_FORMATS, Configuration,
  InputProblemFromJSON, InputProblemToJSON,
  instanceOfActionCreateRequest, instanceOfActionDTO, instanceOfActionPatchRequest,
  instanceOfActionPlanningDTO, instanceOfActionProjectLinkRequest, instanceOfInputProblem,
  instanceOfProjectCreateRequest, instanceOfProjectDTO, instanceOfProjectPatchRequest,
  instanceOfProjectStatus, mapValues, type ModelPropertyNaming,
  ProjectCreateRequestFromJSON, ProjectCreateRequestToJSON,
  ProjectDTOFromJSON, ProjectDTOToJSON,
  ProjectPatchRequestFromJSON, ProjectPatchRequestToJSON,
  ProjectResourceApi, ProjectStatus, ProjectStatusToJSONTyped, TextApiResponse,
} from '@/generated'

const schedule = { localDate: '2028-02-29', timeZone: 'Europe/Paris' }
const timestamp = '2026-12-21T17:00:00.000Z'

it('preserves local calendar days separately from action timestamps', () => {
  const wire = { title: 'Review', state: 'IN_PROGRESS', schedule, createdAt: timestamp, revision: 3 }
  const action = ActionDTOFromJSON(wire)
  expect(instanceOfActionDTO(action)).toBe(true)
  expect(instanceOfActionPlanningDTO(action.schedule!)).toBe(true)
  expect(action.schedule?.localDate).toEqual(new Date(2028, 1, 29))
  expect(action.createdAt).toEqual(new Date(timestamp))
  expect(action.state).toBe(ActionState.InProgress)
  expect(ActionDTOToJSON(action)).toEqual(wire)
})

it('round-trips project revisions and rejects missing names and unknown statuses', () => {
  const wire = { name: 'Release', status: 'PAUSED', updatedAt: timestamp, revision: 7 }
  const project = ProjectDTOFromJSON(wire)
  expect(instanceOfProjectDTO(project)).toBe(true)
  expect(instanceOfProjectDTO({ revision: 7 })).toBe(false)
  expect(instanceOfProjectStatus('ARCHIVED')).toBe(false)
  expect(instanceOfProjectStatus(project.status)).toBe(true)
  expect(project.updatedAt).toEqual(new Date(timestamp))
  expect(ProjectDTOToJSON(project)).toEqual(wire)
})

it('distinguishes required creation fields from partial project updates', () => {
  const wire = { name: 'Launch', description: 'First release' }
  expect(instanceOfProjectCreateRequest({ description: wire.description })).toBe(false)
  const create = ProjectCreateRequestFromJSON(wire)
  expect(instanceOfProjectCreateRequest(create)).toBe(true)
  expect(ProjectCreateRequestToJSON(create)).toEqual(wire)

  const patch = ProjectPatchRequestFromJSON({ status: 'ACTIVE' })
  expect(instanceOfProjectPatchRequest(patch)).toBe(true)
  expect(patch.status).toBe(ProjectStatus.Active)
  expect(ProjectPatchRequestToJSON(patch)).toEqual({ status: 'ACTIVE' })
})

it('round-trips scheduled actions, state changes and project links independently', () => {
  const wire = { title: 'Publish', schedule }
  expect(instanceOfActionCreateRequest({ schedule })).toBe(false)
  const create = ActionCreateRequestFromJSON(wire)
  expect(instanceOfActionCreateRequest(create)).toBe(true)
  expect(create.schedule?.localDate).toEqual(new Date(2028, 1, 29))
  expect(ActionCreateRequestToJSON(create)).toEqual(wire)

  const patch = ActionPatchRequestFromJSON({ state: 'COMPLETED' })
  expect(instanceOfActionPatchRequest(patch)).toBe(true)
  expect(patch.state).toBe(ActionState.Completed)
  expect(ActionPatchRequestToJSON(patch)).toEqual({ state: 'COMPLETED' })

  expect(instanceOfActionProjectLinkRequest({ primaryProjectId: 'p1' })).toBe(false)
  const link = ActionProjectLinkRequestFromJSON({ projectId: 'p1' })
  expect(instanceOfActionProjectLinkRequest(link)).toBe(true)
  expect(ActionProjectLinkRequestToJSON(link)).toEqual({ projectId: 'p1' })
})

it('preserves problem details and distinguishes incomplete errors', () => {
  const wire = { type: 'about:blank', title: 'Conflict', status: 409, detail: 'Duplicate key' }
  expect(instanceOfInputProblem({ type: wire.type, title: wire.title, status: 409 })).toBe(false)
  const problem = InputProblemFromJSON(wire)
  expect(instanceOfInputProblem(problem)).toBe(true)
  const payload = InputProblemToJSON(problem)
  expect(payload).toStrictEqual({ ...wire, errors: undefined })
  expect(JSON.parse(JSON.stringify(payload))).toStrictEqual(wire)
})

it('round-trips field errors with indexed property paths', () => {
  const wire = {
    type: 'https://iacockpit.jaalon.org/errors/invalid-request',
    title: 'Invalid request',
    status: 400,
    detail: 'Check the request fields, headers and state transition.',
    errors: [{ path: 'types[0].properties[1].name', message: 'Duplicate label.' }],
  }
  const problem = InputProblemFromJSON(wire)
  expect(problem.errors).toStrictEqual(wire.errors)
  expect(InputProblemToJSON(problem)).toStrictEqual(wire)
})

it('keeps request and response middleware local to the derived client', async () => {
  const requests: (string | null)[] = []
  const base = new ProjectResourceApi(new Configuration({
    fetchApi: async (_, init) => {
      requests.push(new Headers(init?.headers).get('X-Trace'))
      return Response.json([{ name: 'Original' }])
    },
  }))
  const client = base
    .withPreMiddleware(async ({ url, init }) => ({ url, init: { ...init, headers: { 'X-Trace': 'test' } } }))
    .withPostMiddleware(async ({ response }) => {
      const projects: { name: string }[] = await response.json()
      return Response.json(projects.map(({ name }) => ({ name: name.toUpperCase() })))
    })

  expect(await client.apiV1ProjectsGet()).toEqual([{ name: 'ORIGINAL' }])
  expect(await base.apiV1ProjectsGet()).toEqual([{ name: 'Original' }])
  expect(requests).toEqual(['test', null])
})

it('resolves static and scoped credentials through the configuration providers', async () => {
  const config = new Configuration({
    username: 'reader',
    apiKey: Promise.resolve('sample'),
    accessToken: (name, scopes) => [name, ...scopes ?? []].join('/'),
  })
  expect(config.username).toBe('reader')
  expect(await config.apiKey?.('header')).toBe('sample')
  expect(await config.accessToken?.('client', ['read'])).toBe('client/read')
  expect(new Configuration().accessToken).toBeUndefined()
})

it('serializes state collections without losing the lookup keys or wire spelling', () => {
  const states = mapValues({ a: ActionState.InProgress, b: ActionState.Open },
    state => ActionStateToJSONTyped(state, false))
  expect(states).toStrictEqual({ a: 'IN_PROGRESS', b: 'OPEN' })
  const statuses = [ProjectStatus.Active, ProjectStatus.Paused]
    .map(status => ProjectStatusToJSONTyped(status, false))
  expect(statuses.join(COLLECTION_FORMATS.pipes)).toBe('ACTIVE|PAUSED')
})

it('accepts multipart boundaries and preserves untyped form values', () => {
  expect(canConsumeForm([{ contentType: 'application/json' }])).toBe(false)
  expect(canConsumeForm([{ contentType: 'multipart/form-data; boundary=example' }])).toBe(true)
  const form = new FormData()
  form.append('metadata', JSON.stringify(anyToJSON({ revision: 0, archived: false })))
  expect(form.get('metadata')).toBe('{"revision":0,"archived":false}')
})

it('decodes text and keeps the safe download name and byte length for files', async () => {
  const response = new Response('hello', {
    headers: { 'Content-Disposition': 'attachment; filename="../notes.txt"' },
  })
  expect(await new TextApiResponse(response.clone()).value()).toBe('hello')
  const file = await new BlobApiResponse(response).value()
  expect(file.name).toBe('notes.txt')
  expect(file.size).toBe(5)
})

it('supports the public model naming strategies at compile time', () => {
  expectTypeOf<'camelCase' | 'snake_case' | 'PascalCase' | 'original'>().toExtend<ModelPropertyNaming>()
})
