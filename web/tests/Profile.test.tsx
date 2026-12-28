import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { afterEach, expect, it, vi } from 'vitest'
import { projectApi } from '@/api'
import { ProjectEditor } from '@/components/ProjectEditor'
import { ProjectList } from '@/components/ProjectList'
import type { ProjectDTO } from '@/generated'

const first = { revision: '1'.repeat(40), manifest: { name: 'First' } }
const second = {
  revision: '2'.repeat(40),
  manifest: {
    name: 'Second', steps: ['proposal', 'verification', 'publication'], review: 'required',
    proposer: { id: 'designer', capability: 'propose' }, verifier: { id: 'reader', capability: 'verify' },
  },
}

function show(project?: ProjectDTO) {
  vi.spyOn(projectApi, 'apiV1ProjectsProfilesGet').mockResolvedValue({ profiles: [first, second], rejected: true })
  render(<QueryClientProvider client={new QueryClient()}>
    {project
      ? <ProjectEditor project={project} onDraftChange={vi.fn()} />
      : <ProjectList selectedProjectId={null} onSelectProject={vi.fn()} />}
  </QueryClientProvider>)
  return userEvent.setup()
}

afterEach(() => vi.restoreAllMocks())

it('keeps the selection after a failed creation and changes the key for a new revision', async () => {
  vi.spyOn(projectApi, 'apiV1ProjectsGet').mockResolvedValue([])
  const create = vi.spyOn(projectApi, 'apiV1ProjectsPost').mockRejectedValueOnce(new Error()).mockResolvedValue({ name: 'A' })
  const user = show()
  const select = await screen.findByLabelText('Workflow profile')
  await act(() => user.type(screen.getByLabelText('Project Name'), 'A'))
  await act(() => user.selectOptions(select, first.revision))
  const button = screen.getByRole('button', { name: 'Create Project' })
  await act(() => user.click(button))
  expect(await screen.findByRole('alert')).toHaveTextContent('available profile')
  expect(select).toHaveValue(first.revision)
  await act(() => user.selectOptions(select, second.revision))
  expect(screen.getByText('designer')).toBeVisible()
  expect(screen.getByText('reader')).toBeVisible()
  await act(() => user.click(button))
  await waitFor(() => expect(select).toHaveValue(''))
  expect(create.mock.calls.map(([request]) => request.projectCreateRequest)).toEqual([
    { name: 'A', profileRevision: first.revision }, { name: 'A', profileRevision: second.revision },
  ])
  expect(create.mock.calls[0][0].idempotencyKey).not.toBe(create.mock.calls[1][0].idempotencyKey)
})

it('requires confirmation and keeps the selected revision after a conflict', async () => {
  const project: ProjectDTO = { id: 'item', name: 'A', status: 'ACTIVE', revision: 3, profile: first }
  const save = vi.spyOn(projectApi, 'apiV1ProjectsIdPatch').mockRejectedValue({ response: { status: 412 } })
  vi.spyOn(projectApi, 'apiV1ProjectsIdGet').mockResolvedValue({ ...project, revision: 4 })
  const user = show(project)
  expect(screen.getByText(first.revision)).toBeVisible()
  await act(() => user.click(screen.getByRole('button', { name: 'Edit Project' })))
  const select = await screen.findByLabelText('Workflow profile')
  expect(projectApi.apiV1ProjectsProfilesGet).toHaveBeenCalledWith({ projectId: 'item' })
  expect(screen.getByText(/invalid or unavailable/)).toBeVisible()
  await act(() => user.selectOptions(select, second.revision))
  const submit = screen.getByRole('button', { name: 'Save Project' })
  expect(submit).toBeDisabled()
  await act(() => user.click(screen.getByLabelText('Confirm profile revision change')))
  await act(() => user.click(submit))
  expect(await screen.findByRole('alert')).toHaveTextContent('Project changed')
  expect(select).toHaveValue(second.revision)
  expect(save).toHaveBeenCalledWith({
    id: 'item', ifMatch: '"3"', idempotencyKey: expect.any(String),
    projectPatchRequest: { profileRevision: second.revision },
  })
})
