import { verifyCreationRetry } from './creation-retry'
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { startTransition } from 'react'
import userEvent from '@testing-library/user-event'
import { flushSync } from 'react-dom'
import { defaultScheduler, notifyManager, QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { ActionForm } from '@/components/ActionForm'
import { ProjectDetail } from '@/components/ProjectDetail'
import { actionApi } from '@/api'
import { ActionDTO, ActionState } from '@/generated'

vi.mock('@/api', async () => {
  const actual = await vi.importActual('@/api')
  return {
    ...actual,
    actionApi: {
      apiV1ActionsIdGet: vi.fn(),
      apiV1ActionsIdPatch: vi.fn(),
      apiV1ActionsIdProjectLinksPost: vi.fn(),
      apiV1ActionsPost: vi.fn(),
    },
    projectApi: {
      apiV1ProjectsIdGet: vi.fn().mockResolvedValue({ id: 'project-1', name: 'Project 1' }),
      apiV1ProjectsProjectIdActionsGet: vi.fn().mockResolvedValue([{ id: 'action-1', title: 'Review', revision: 1 }]),
      apiV1ProjectsGet: vi.fn().mockResolvedValue([{ id: 'project-1', name: 'Project 1' }, { id: 'project-2', name: 'Project 2' }]),
    }
  }
})

const renderForm = (onSuccess = vi.fn(), action?: ActionDTO) =>
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { mutations: { retry: false }, queries: { retry: false } } })}>
      <ActionForm projectId="project-1" action={action} onSuccess={onSuccess} onCancel={() => {}} />
    </QueryClientProvider>,
  )

describe('ActionForm write confirmation', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost).mockReset()
  })

  it.each(Object.values(ActionState))('offers only transitions from confirmed %s', state => {
    renderForm(vi.fn(), { id: '1', title: 'Initial', state, revision: 1 })
    const status = screen.getByLabelText('Status') as HTMLSelectElement
    const active = state === 'OPEN' || state === 'IN_PROGRESS'
    expect(Array.from(status.options, option => option.value)).toEqual(
      active ? ['OPEN', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED'] : [state],
    )
    if (active) {
      fireEvent.change(status, { target: { value: 'COMPLETED' } })
      fireEvent.change(status, { target: { value: 'OPEN' } })
      expect(status).toHaveValue('OPEN')
    }
  })

  it('reuses an uncertain patch key only until the payload, revision or outcome changes', async () => {
    const action = { id: '1', title: 'Initial', state: ActionState.Open, revision: 1 }
    const current = { ...action, revision: 2 }
    const patch = vi.mocked(actionApi.apiV1ActionsIdPatch).mockReset()
      .mockRejectedValueOnce(new Error('Lost'))
      .mockRejectedValueOnce(new Error('Lost again'))
      .mockRejectedValueOnce(new Error('Lost title change'))
      .mockRejectedValueOnce({ response: Response.json(current, { status: 412 }) })
      .mockResolvedValue(current)
    const success = vi.fn()
    renderForm(success, action)
    const save = () => fireEvent.click(screen.getByText('Save Action'))
    save()
    await screen.findByText(/Lost$/)
    await waitFor(() => expect(screen.getByRole('alert')).toHaveFocus())
    save()
    await screen.findByText(/Lost again/)
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'Draft' } })
    save()
    await screen.findByText(/Lost title change/)
    fireEvent.change(screen.getByLabelText('Status'), { target: { value: 'IN_PROGRESS' } })
    save()
    const overwrite = await screen.findByText('Save draft over current version')
    expect(success).not.toHaveBeenCalled()
    fireEvent.click(overwrite)
    await waitFor(() => expect(success).toHaveBeenCalledOnce())
    await waitFor(() => expect(overwrite).toBeEnabled())
    fireEvent.click(overwrite)
    await waitFor(() => expect(success).toHaveBeenCalledTimes(2))
    const keys = patch.mock.calls.map(([request]) => request.idempotencyKey)
    expect(keys[1]).toBe(keys[0])
    expect(new Set(keys.slice(1)).size).toBe(5)
    expect(patch.mock.calls.map(([request]) => request.ifMatch)).toEqual(['"1"', '"1"', '"1"', '"1"', '"2"', '"2"'])
  })

  it('asks before a save discards a selected link and preserves both drafts on refusal or failure', async () => {
    using confirm = vi.spyOn(window, 'confirm').mockReturnValueOnce(false).mockReturnValue(true)
    const patch = vi.mocked(actionApi.apiV1ActionsIdPatch).mockReset()
      .mockRejectedValueOnce(new Error('Unavailable')).mockResolvedValueOnce({ id: '1' })
    const success = vi.fn()
    renderForm(success, { id: '1', title: 'Initial', state: ActionState.Open, revision: 1 })
    const title = screen.getByLabelText('Action Title')
    fireEvent.change(title, { target: { value: 'Draft' } })
    fireEvent.click(screen.getByText('Link to another project'))
    await screen.findByRole('option', { name: /Project 2/ })
    const select = screen.getByLabelText('Select Target Project')
    fireEvent.change(select, { target: { value: 'project-2' } })
    const save = screen.getByText('Save Action')
    fireEvent.click(save)
    expect(confirm).toHaveBeenCalledWith(expect.stringMatching(/discard.*link/i))
    expect(patch).not.toHaveBeenCalled()
    expect(title).toHaveValue('Draft')
    expect(select).toHaveValue('project-2')
    fireEvent.click(save)
    await screen.findByText(/Unavailable/)
    expect(success).not.toHaveBeenCalled()
    expect(title).toHaveValue('Draft')
    expect(select).toHaveValue('project-2')
    fireEvent.click(save)
    await waitFor(() => expect(success).toHaveBeenCalledOnce())
    expect(confirm).toHaveBeenCalledTimes(3)
    expect(patch).toHaveBeenCalledTimes(2)
    expect(actionApi.apiV1ActionsIdProjectLinksPost).not.toHaveBeenCalled()
  })

  it('reuses the key only for an unchanged uncertain action creation', async () => {
    let rejectFirst!: (error: Error) => void
    const pending = new Promise<never>((_, reject) => { rejectFirst = reject })
    const post = vi.mocked(actionApi.apiV1ActionsPost).mockReset()
      .mockReturnValueOnce(pending)
      .mockRejectedValueOnce(new Error('Lost again'))
      .mockResolvedValue({ id: 'created' })
    const onSuccess = vi.fn()
    renderForm(onSuccess)
    const input = await screen.findByLabelText('Action Title')
    const submit = () => fireEvent.click(screen.getByRole('button', { name: 'Save Action' }))
    await verifyCreationRetry(input, submit, rejectFirst,
      () => expect(onSuccess).not.toHaveBeenCalled(),
      () => post.mock.calls.map(([request]) => request.idempotencyKey),
    )
  })

  it('shows a pending state and confirms creation only after the API responds', async () => {
    let resolveRequest!: (action: { id: string }) => void
    vi.mocked(actionApi.apiV1ActionsPost).mockReturnValue(
      new Promise<{ id: string }>((resolve) => {
        resolveRequest = resolve
      }),
    )
    const onSuccess = vi.fn()

    renderForm(onSuccess)
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'Saved action' } })
    fireEvent.click(screen.getByRole('button', { name: 'Save Action' }))

    expect(await screen.findByRole('button', { name: 'Saving...' })).toBeDisabled()
    expect(onSuccess).not.toHaveBeenCalled()
    expect(actionApi.apiV1ActionsPost).toHaveBeenCalledWith(
      expect.objectContaining({ actionCreateRequest: { title: 'Saved action', primaryProjectId: 'project-1' } }),
    )

    await act(async () => resolveRequest({ id: 'action-1' }))
    await waitFor(() => expect(onSuccess).toHaveBeenCalledOnce())
  })

  it('keeps the original revision and draft state when the same action is refreshed', async () => {
    const client = new QueryClient()
    const onDraftChange = vi.fn()
    const form = (title: string, revision: number) => (
      <QueryClientProvider client={client}>
        <ActionForm projectId="project-1" action={{ id: 'action-1', title, revision }}
          onDraftChange={onDraftChange} onSuccess={vi.fn()} onCancel={vi.fn()} />
      </QueryClientProvider>
    )
    const { rerender } = render(form('Initial', 7))
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'Draft' } })
    rerender(form('Draft', 8))
    expect.soft(onDraftChange).toHaveBeenLastCalledWith(true)
    fireEvent.change(screen.getByLabelText('Status'), { target: { value: 'IN_PROGRESS' } })
    rerender(form('Remote', 9))
    fireEvent.click(screen.getByRole('button', { name: 'Save Action' }))
    await waitFor(() => expect(actionApi.apiV1ActionsIdPatch).toHaveBeenCalledWith(
      expect.objectContaining({ id: 'action-1', ifMatch: '"7"', actionPatchRequest: { title: 'Draft', state: 'IN_PROGRESS' } }),
    ))
  })

  it('recomputes link choices from the action read after a concurrent transfer', async () => {
    const client = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } })
    client.setQueryData(['projects'], ['A', 'B', 'C'].map(id => ({ id, name: id })))
    const action = { id: 'action-1', title: 'Initial', primaryProjectId: 'A', revision: 7, state: ActionState.Open }
    const link = vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost)
    link.mockRejectedValueOnce({ response: new Response(null, { status: 412 }) }).mockResolvedValueOnce(undefined)
    vi.mocked(actionApi.apiV1ActionsIdGet).mockResolvedValueOnce({ ...action, primaryProjectId: 'C', revision: 8 })
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(true)
    const success = vi.fn()
    render(
      <QueryClientProvider client={client}>
        <ActionForm projectId="B" action={action} onCancel={vi.fn()} onSuccess={success} />
      </QueryClientProvider>,
    )
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'Draft' } })
    fireEvent.click(screen.getByText('Link to another project'))
    const select = screen.getByLabelText('Select Target Project') as HTMLSelectElement
    fireEvent.change(select, { target: { value: 'C' } })
    fireEvent.click(screen.getByText('Confirm Link'))
    await waitFor(() => expect(screen.getByRole('alert')).toHaveFocus())
    expect(actionApi.apiV1ActionsIdGet).toHaveBeenCalledWith({ id: action.id })
    expect(Array.from(select.options, option => option.value)).toEqual(['', 'A'])
    expect(select).toHaveValue('')
    expect(screen.getByLabelText('Action Title')).toHaveValue('Draft')
    const submit = screen.getByText('Confirm Link')
    expect(submit).toBeDisabled()
    fireEvent.click(submit)
    expect(link).toHaveBeenCalledOnce()
    fireEvent.change(select, { target: { value: 'A' } })
    fireEvent.click(submit)
    await waitFor(() => expect(success).toHaveBeenCalledOnce())
    expect(link.mock.calls.map(([r]) => [r.actionProjectLinkRequest.projectId, r.ifMatch]))
      .toEqual([['C', '"7"'], ['A', '"8"']])
    confirm.mockRestore()
  })

  it('excludes both contexts and blocks a selection removed by a project refresh', async () => {
    const client = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } })
    const projects = ['A', 'B', 'C', 'D'].map(id => ({ id, name: id }))
    client.setQueryData(['projects'], projects)
    render(
      <QueryClientProvider client={client}>
        <ActionForm projectId="B" action={{ id: 'action-1', title: 'Initial', primaryProjectId: 'A', revision: 7 }}
          onCancel={vi.fn()} onSuccess={vi.fn()} />
      </QueryClientProvider>,
    )
    fireEvent.click(screen.getByText('Link to another project'))
    const select = screen.getByLabelText('Select Target Project') as HTMLSelectElement
    expect.soft(Array.from(select.options, option => option.value)).toEqual(['', 'C', 'D'])
    fireEvent.change(select, { target: { value: 'D' } })
    const submit = screen.getByText('Confirm Link')
    expect(submit).toBeEnabled()
    client.setQueryData(['projects'], projects.slice(0, 3))
    await waitFor(() => expect(select).toHaveValue(''))
    expect(submit).toBeDisabled()
    await act(async () => { fireEvent.click(submit) })
    expect(actionApi.apiV1ActionsIdProjectLinksPost).not.toHaveBeenCalled()
  })

  it('preserves edits on link cancellation and network failure without saving them', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValueOnce(false).mockReturnValue(true)
    const link = vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost)
    link.mockRejectedValueOnce(new Error('Offline')).mockResolvedValueOnce(undefined)
    const success = vi.fn()
    renderForm(success, { id: 'action-1', title: 'Initial', revision: 7 })
    const title = screen.getByLabelText('Action Title')
    fireEvent.change(title, { target: { value: 'Draft' } })
    fireEvent.click(screen.getByText('Link to another project'))
    const select = await screen.findByLabelText('Select Target Project')
    fireEvent.change(select, { target: { value: 'project-2' } })
    const submit = screen.getByText('Confirm Link')
    await act(async () => { fireEvent.click(submit) })
    expect(link).not.toHaveBeenCalled()
    expect(title).toHaveValue('Draft')
    expect(select).toHaveValue('project-2')
    fireEvent.click(submit)
    expect(await screen.findByRole('alert')).toHaveTextContent('Offline')
    expect(title).toHaveValue('Draft')
    expect(success).not.toHaveBeenCalled()
    fireEvent.click(submit)
    await waitFor(() => expect(success).toHaveBeenCalledOnce())
    expect(confirm).toHaveBeenCalledTimes(3)
    expect(link).toHaveBeenCalledTimes(2)
    expect(link.mock.calls[0][0].idempotencyKey).toBeTruthy()
    expect(link.mock.calls[1][0]).toEqual(link.mock.calls[0][0])
    expect(link).toHaveBeenLastCalledWith(expect.objectContaining({ ifMatch: '"7"' }))
    expect(actionApi.apiV1ActionsIdPatch).not.toHaveBeenCalled()
    confirm.mockRestore()
  })

  it('focuses a late alert when a link response is lost', async () => {
    const user = userEvent.setup()
    let reject!: (error: Error) => void
    vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost)
      .mockReturnValueOnce(new Promise<void>((_, fail) => { reject = fail }))
    const success = vi.fn()
    const client = new QueryClient()
    render(
      <QueryClientProvider client={client}>
        <ActionForm projectId="project-1" action={{ id: 'action-1', title: 'Review', revision: 1 }}
          onSuccess={success} onCancel={vi.fn()} />
      </QueryClientProvider>,
    )
    fireEvent.click(screen.getByText('Link to another project'))
    const select = await screen.findByLabelText('Select Target Project')
    fireEvent.change(select, { target: { value: 'project-2' } })
    const submit = screen.getByText('Confirm Link')
    await user.tab()
    await user.tab()
    expect(submit).toHaveFocus()
    await act(async () => { await user.keyboard('{Enter}') })
    expect(await screen.findByText('Linking...')).toBeDisabled()

    // Let the mutation observer report failure before React commits the alert.
    const [mutation] = client.getMutationCache().getAll()
    const { onError } = mutation.options
    mutation.setOptions({
      ...mutation.options,
      onError: (...args) => startTransition(() => { void onError?.(...args) }),
    })
    const transitions: { pending: boolean, alert: boolean }[] = []
    notifyManager.setScheduler(callback => {
      flushSync(callback)
      transitions.push({ pending: submit.hasAttribute('disabled'), alert: !!screen.queryByRole('alert') })
    })
    try {
      await act(async () => reject(new Error('Offline')))
    } finally {
      notifyManager.setScheduler(defaultScheduler)
    }
    expect(transitions).toEqual([{ pending: false, alert: false }])
    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Offline')
    expect(alert).toHaveFocus()
    expect(select).toHaveValue('project-2')
    expect(success).not.toHaveBeenCalled()
  })

  it('announces a confirmed retry after closing the editor until the next draft', async () => {
    vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost)
      .mockRejectedValueOnce(new Error('Offline')).mockResolvedValueOnce(undefined)
    render(
      <QueryClientProvider client={new QueryClient()}>
        <ProjectDetail projectId="project-1" onDraftChange={vi.fn()} />
      </QueryClientProvider>,
    )
    const edit = await screen.findByRole('button', { name: 'Edit Review' })
    screen.getByText('Create New Action').scrollIntoView = vi.fn()
    fireEvent.click(edit)
    fireEvent.click(screen.getByText('Link to another project'))
    fireEvent.change(await screen.findByLabelText('Select Target Project'), { target: { value: 'project-2' } })
    const submit = screen.getByText('Confirm Link')
    fireEvent.click(submit)
    expect(await screen.findByRole('alert')).toHaveTextContent('Offline')
    expect(screen.queryByText('Create New Action')).toBeNull()
    const message = 'Action linked to the selected project.'
    expect(screen.queryByText(message)).toBeNull()
    fireEvent.click(submit)
    expect(await screen.findByText('Create New Action')).toHaveFocus()
    expect(screen.getByText(message)).toHaveAttribute('role', 'status')
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'Next' } })
    expect(screen.queryByText(message)).toBeNull()
  })

  it('renews the link key when the target or confirmed revision changes', async () => {
    const client = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } })
    client.setQueryData(['projects'], ['A', 'B', 'C'].map(id => ({ id, name: id })))
    const action = { id: 'action-1', title: 'Initial', primaryProjectId: 'A', revision: 7, state: ActionState.Open }
    const link = vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost)
      .mockRejectedValueOnce(new Error('Offline'))
      .mockRejectedValueOnce({ response: new Response(null, { status: 412 }) })
      .mockResolvedValueOnce(undefined)
    vi.mocked(actionApi.apiV1ActionsIdGet).mockResolvedValueOnce({ ...action, revision: 8 })
    const success = vi.fn()
    render(
      <QueryClientProvider client={client}>
        <ActionForm projectId="A" action={action} onCancel={vi.fn()} onSuccess={success} />
      </QueryClientProvider>,
    )
    fireEvent.click(screen.getByText('Link to another project'))
    const select = screen.getByLabelText('Select Target Project')
    fireEvent.change(select, { target: { value: 'B' } })
    fireEvent.click(screen.getByText('Confirm Link'))
    expect(await screen.findByRole('alert')).toHaveTextContent('Offline')
    fireEvent.change(select, { target: { value: 'C' } })
    fireEvent.click(screen.getByText('Confirm Link'))
    await screen.findByText(/updated by another user/)
    expect(success).not.toHaveBeenCalled()
    fireEvent.click(screen.getByText('Confirm Link'))
    await waitFor(() => expect(success).toHaveBeenCalledOnce())
    expect(link.mock.calls.map(([r]) => [r.actionProjectLinkRequest.projectId, r.ifMatch]))
      .toEqual([['B', '"7"'], ['C', '"7"'], ['C', '"8"']])
    expect(new Set(link.mock.calls.map(([r]) => r.idempotencyKey)).size).toBe(3)
  })

  it('sends the current revision when adding a secondary project link', async () => {
    let resolveRequest!: () => void
    vi.mocked(actionApi.apiV1ActionsIdProjectLinksPost).mockReturnValue(
      new Promise<void>((resolve) => {
        resolveRequest = () => resolve()
      }),
    )
    const onSuccess = vi.fn()

    renderForm(onSuccess, { id: 'action-1', title: 'Shared action', revision: 7 })

    // Open linking section
    fireEvent.click(screen.getByRole('button', { name: 'Link to another project' }))

    // Select project from dropdown
    const select = await screen.findByLabelText('Select Target Project')
    fireEvent.change(select, { target: { value: 'project-2' } })

    // Confirm link
    fireEvent.click(screen.getByRole('button', { name: 'Confirm Link' }))

    expect(await screen.findByRole('button', { name: 'Linking...' })).toBeDisabled()
    expect(screen.getByLabelText('Action Title')).toBeDisabled()
    expect(screen.getByLabelText('Status')).toBeDisabled()
    expect(select).toBeDisabled()
    expect(onSuccess).not.toHaveBeenCalled()
    expect(actionApi.apiV1ActionsIdProjectLinksPost).toHaveBeenCalledWith(
      expect.objectContaining({ id: 'action-1', ifMatch: '"7"', actionProjectLinkRequest: { projectId: 'project-2' } }),
    )

    using focus = vi.spyOn(HTMLElement.prototype, 'focus')
    await act(async () => resolveRequest())
    await waitFor(() => expect(onSuccess).toHaveBeenCalledOnce())
    await screen.findByText('Link to another project')
    expect(screen.queryByRole('alert')).toBeNull()
    expect(focus).not.toHaveBeenCalled()
  })
})
