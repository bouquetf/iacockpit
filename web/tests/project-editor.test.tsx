import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { beforeEach, expect, it, vi } from 'vitest'
import { projectApi } from '@/api'
import { ProjectEditor } from '@/components/ProjectEditor'
import type { ProjectDTO } from '@/generated'

vi.mock('@/api', async () => ({
  ...await vi.importActual('@/api'),
  projectApi: { apiV1ProjectsIdPatch: vi.fn() },
}))

const patch = vi.mocked(projectApi.apiV1ProjectsIdPatch)
const rocket = '\u{1F680}'
const project: ProjectDTO = { id: 'project-1', name: rocket.repeat(128), status: 'ACTIVE', revision: 7 }

beforeEach(() => {
  patch.mockReset()
})

async function openEditor(current = project) {
  const user = userEvent.setup()
  render(
    <QueryClientProvider client={new QueryClient()}>
      <ProjectEditor project={current} onDraftChange={vi.fn()} />
      <button>Other task</button>
    </QueryClientProvider>,
  )
  await act(() => user.click(screen.getByRole('button', { name: 'Edit Project' })))
  return {
    user,
    name: screen.getByLabelText('Name'),
    save: screen.getByRole('button', { name: 'Save Project' }),
  }
}

it('returns to Edit Project on cancel and keeps the original values on reopen', async () => {
  const { user, name } = await openEditor()
  await act(() => user.type(name, 'Temporary'))
  await act(() => user.click(screen.getByRole('button', { name: 'Cancel Project Edit' })))
  expect(screen.getByRole('button', { name: 'Edit Project' })).toHaveFocus()
  await act(() => user.keyboard('{Enter}'))
  expect(screen.getByLabelText('Name')).toHaveValue(project.name)
  expect(patch).not.toHaveBeenCalled()
})

it('offers a keyboard retry as soon as the refusal appears and restores Edit Project on success', async () => {
  let refuse!: (reason: Error) => void
  patch.mockReturnValueOnce(new Promise<ProjectDTO>((_, reject) => { refuse = reject }))
  const { user, name, save } = await openEditor()
  await act(() => user.clear(name))
  await act(() => user.type(name, 'Retry{Enter}'))
  expect(await screen.findByText('Saving project...')).toBeVisible()
  expect(save).toBeDisabled()
  await act(async () => refuse(new Error('Unavailable')))
  expect(await screen.findByRole('alert')).toHaveTextContent('Could not save this project')
  expect(save).toBeEnabled()
  expect(save).toHaveFocus()
  expect(name).toHaveValue('Retry')
  patch.mockResolvedValueOnce({ ...project, name: 'Retry', revision: 8 })
  await act(() => user.keyboard('{Enter}'))
  expect(await screen.findByText('Project saved.')).toBeVisible()
  expect(screen.getByRole('button', { name: 'Edit Project' })).toHaveFocus()
  expect(patch).toHaveBeenCalledTimes(2)
  expect(patch.mock.calls[1][0]).toEqual(patch.mock.calls[0][0])
})

it.each(['refusal', 'success'])('respects focus moved outside the pending form before %s', async outcome => {
  let finish!: () => void
  patch.mockReturnValueOnce(new Promise<ProjectDTO>((resolve, reject) => {
    finish = () => outcome === 'success'
      ? resolve({ ...project, name: 'Updated', revision: 8 })
      : reject(new Error('Unavailable'))
  }))
  const { user, name, save } = await openEditor()
  await act(() => user.clear(name))
  await act(() => user.type(name, 'Updated'))
  await act(() => user.click(save))
  expect(await screen.findByText('Saving project...')).toBeVisible()
  const other = screen.getByRole('button', { name: 'Other task' })
  await act(() => user.click(other))
  await act(async () => finish())
  if (outcome === 'success') await screen.findByText('Project saved.')
  else await screen.findByRole('alert')
  await new Promise(requestAnimationFrame)
  expect(other).toHaveFocus()
})

it.each(['\u00A0', ' '])('requires a rename and keeps the description draft for blank name %j', async value => {
  const current = { ...project, name: value }
  const { user, name, save } = await openEditor(current)
  const description = screen.getByLabelText('Project description')
  await act(() => user.type(description, 'Updated'))
  expect(name).toHaveValue(value)
  expect(save).toBeDisabled()
  expect(name).toHaveAttribute('aria-invalid', 'true')
  expect(name).toHaveAccessibleDescription(/Rename this project before saving changes/)
  await user.click(name)
  await user.keyboard('{Enter}')
  fireEvent.submit(screen.getByRole('form', { name: 'Edit project' }))
  await user.tab()
  expect(patch).not.toHaveBeenCalled()
  expect(screen.queryByText('Project saved.')).toBeNull()

  await act(async () => {
    await user.clear(name)
    await user.type(name, 'Recovered')
  })
  expect(description).toHaveValue('Updated')
  expect(save).toBeEnabled()
  patch.mockResolvedValueOnce({ ...current, name: 'Recovered', description: 'Updated', revision: 8 })
  await act(() => user.click(save))
  expect(await screen.findByText('Project saved.')).toBeVisible()
  expect(patch).toHaveBeenCalledOnce()
  expect(patch.mock.calls[0][0]).toEqual({
    id: current.id, ifMatch: '"7"', idempotencyKey: expect.any(String),
    projectPatchRequest: { name: 'Recovered', description: 'Updated' },
  })
})

it.each(['Alpha', 'Alpha\u00A0Beta'])('checks description-only edits for existing name %j', async value => {
  const current = { ...project, name: value }
  const { user, name, save } = await openEditor(current)
  const description = screen.getByLabelText('Project description')
  await act(() => user.type(description, 'Updated'))
  expect(name).toHaveValue(value)
  expect(save).toBeEnabled()
  expect(name).toHaveAttribute('aria-invalid', 'false')
  expect(screen.queryByRole('alert')).toBeNull()
  patch.mockResolvedValueOnce({ ...current, description: 'Updated', revision: 8 })
  await act(() => user.click(save))
  expect(await screen.findByText('Project saved.')).toBeVisible()
  expect(patch).toHaveBeenCalledOnce()
  expect(patch.mock.calls[0][0]).toEqual({
    id: current.id, ifMatch: '"7"', idempotencyKey: expect.any(String),
    projectPatchRequest: { description: 'Updated' },
  })
})

it('saves only the description of a project with a 256-unit name and waits for confirmation', async () => {
  let confirm!: (updated: ProjectDTO) => void
  patch.mockReturnValueOnce(new Promise<ProjectDTO>(resolve => { confirm = resolve }))
  const { user, name, save } = await openEditor()
  expect(project.name).toHaveLength(256)
  expect(name).toHaveValue(project.name)
  const description = 'New description'
  await act(() => user.type(screen.getByLabelText('Project description'), description))
  expect(save).toBeEnabled()
  await act(() => user.click(save))
  expect(await screen.findByText('Saving project...')).toBeVisible()
  expect(screen.queryByText('Project saved.')).not.toBeInTheDocument()
  expect(save).toBeDisabled()
  expect(patch).toHaveBeenCalledWith({
    id: project.id,
    ifMatch: '"7"',
    idempotencyKey: expect.stringMatching(/^[\da-f]{8}-[\da-f]{4}-4[\da-f]{3}-[89ab][\da-f]{3}-[\da-f]{12}$/i),
    projectPatchRequest: { description },
  })
  await act(async () => confirm({ ...project, description, revision: 8 }))
  expect(await screen.findByText('Project saved.')).toBeVisible()
  await waitFor(() => expect(screen.getByRole('button', { name: 'Edit Project' })).toHaveFocus())
  expect(patch).toHaveBeenCalledTimes(1)
})

it.each([
  ['supplementary', rocket.repeat(255)],
  ['mixed', 'A' + rocket.repeat(254)],
])('keeps the complete %s draft and submits only a valid name', async (_, validName) => {
  const { user, name, save } = await openEditor()
  patch.mockResolvedValueOnce({ ...project, name: validName, revision: 8 })
  for (const invalid of ['', '   ', validName + ' ', validName + rocket]) {
    await act(async () => {
      await user.clear(name)
      if (invalid) await user.paste(invalid)
    })
    expect(name).toHaveValue(invalid)
    expect(name).toHaveAttribute('aria-invalid', 'true')
    expect(screen.getByRole('alert')).toHaveTextContent('Enter a non-blank name up to 255 characters.')
    expect(save).toBeDisabled()
    await user.keyboard('{Enter}')
    fireEvent.submit(screen.getByRole('form', { name: 'Edit project' }))
    await user.tab()
    expect(patch).not.toHaveBeenCalled()
  }
  await act(async () => {
    await user.clear(name)
    await user.paste(validName)
  })
  expect(name).toHaveValue(validName)
  expect(name).toHaveAttribute('aria-invalid', 'false')
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  expect(save).toBeEnabled()
  await act(() => user.type(name, 'x'))
  expect(name).toHaveValue(validName + 'x')
  expect(save).toBeDisabled()
  await act(() => user.keyboard('{Backspace}{Enter}'))
  expect(await screen.findByText('Project saved.')).toBeVisible()
  expect(patch).toHaveBeenCalledTimes(1)
  expect(patch.mock.calls[0][0].projectPatchRequest).toStrictEqual({ name: validName })
})
