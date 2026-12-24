import { verifyCreationRetry } from './creation-retry'
import { afterEach, describe, it, expect, vi } from 'vitest'
import { act, render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ProjectList } from '@/components/ProjectList'
import { ProjectDetail } from '@/components/ProjectDetail'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { actionApi, projectApi } from '@/api'
import App from '@/App'
import type { ActionDTO, ProjectDTO } from '@/generated'

vi.mock('@/api', async () => {
  const actual = await vi.importActual('@/api')
  return {
    ...actual,
    actionApi: {
      apiV1ActionsIdPatch: vi.fn(),
      apiV1ActionsPost: vi.fn(),
      apiV1ActionsIdProjectLinksPost: vi.fn(),
    },
    projectApi: {
      apiV1ProjectsIdGet: vi.fn(),
      apiV1ProjectsIdPatch: vi.fn(),
      apiV1ProjectsProjectIdActionsGet: vi.fn(),
      apiV1ProjectsGet: vi.fn(),
      apiV1ProjectsPost: vi.fn(),
    },
  }
})

const createTestQueryClient = () =>
  new QueryClient({
    defaultOptions: {
      queries: { retry: false },
    },
  })

describe('Project reads', () => {
  const failure = (status: number) => ({ response: { status }, message: 'confidential details' })
  const alpha = { id: 'a', name: 'Alpha' }
  afterEach(() => vi.clearAllMocks())

  it('only announces an empty project list after a successful read', async () => {
    const list = vi.mocked(projectApi.apiV1ProjectsGet).mockRejectedValue(failure(503))
    render(<QueryClientProvider client={createTestQueryClient()}><App /></QueryClientProvider>)
    expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load projects.')
    expect(screen.queryByText(/No projects found|confidential/)).not.toBeInTheDocument()
    list.mockResolvedValue([])
    fireEvent.click(screen.getByRole('button', { name: 'Retry loading projects' }))
    await screen.findByText('No projects found.')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it.each([503, 403, 404])('handles project detail status %i', async status => {
    const client = createTestQueryClient()
    if (status !== 503) client.setQueryData(['project', 'a'], alpha)
    vi.mocked(projectApi.apiV1ProjectsIdGet).mockRejectedValue(failure(status))
    vi.mocked(projectApi.apiV1ProjectsProjectIdActionsGet).mockResolvedValue([{ id: '1', title: 'Secret' }])
    render(<QueryClientProvider client={client}>
      <ProjectDetail projectId="a" onDraftChange={vi.fn()} />
    </QueryClientProvider>)
    expect(await screen.findByRole('alert')).toHaveTextContent(
      status === 404 ? 'Project not found' : 'Unable to load project details.')
    expect(screen.queryByText(/Alpha|Secret|confidential/)).not.toBeInTheDocument()
    if (status !== 404) expect(screen.queryByText('Project not found')).not.toBeInTheDocument()
    if (status === 403) {
      vi.mocked(projectApi.apiV1ProjectsIdGet).mockRejectedValue(failure(503))
      await act(() => client.invalidateQueries({ queryKey: ['project', 'a'] }))
      expect(screen.queryByText(/Alpha|Secret/)).not.toBeInTheDocument()
    }
  })
})

describe('Action drafts', () => {
  afterEach(() => {
    vi.restoreAllMocks()
    vi.clearAllMocks()
  })

  const click = (name: string) => fireEvent.click(screen.getByRole('button', { name }))
  const title = () => screen.getByLabelText('Action Title')
  const typeTitle = (value: string) => fireEvent.change(title(), { target: { value } })
  const openAlpha = async (beforeEdit?: () => void) => {
    const client = createTestQueryClient()
    const projects = [{ id: 'a', name: 'Alpha' }, { id: 'b', name: 'Beta' }]
    vi.mocked(projectApi.apiV1ProjectsGet).mockResolvedValue(projects)
    vi.mocked(projectApi.apiV1ProjectsIdGet).mockImplementation(async ({ id }) => projects.find(p => p.id === id)!)
    vi.mocked(projectApi.apiV1ProjectsProjectIdActionsGet).mockImplementation(async ({ projectId }) =>
      projectId === 'a' ? [{ id: 'initial', title: 'Initial', primaryProjectId: 'a', revision: 1 }] : [])
    render(<QueryClientProvider client={client}><App /></QueryClientProvider>)
    fireEvent.click(await screen.findByRole('button', { name: 'Beta' }))
    await screen.findByText('No actions yet for this project.')
    click('Alpha')
    const edit = await screen.findByRole('button', { name: 'Edit Initial' })
    screen.getByText('Create New Action').scrollIntoView = vi.fn()
    beforeEdit?.()
    fireEvent.click(edit)
    typeTitle('Draft')
    return client
  }

  it('does not steal focus from immediate typing after opening or reselecting an action', async () => {
    try {
      await openAlpha(() => vi.useFakeTimers())
      title().focus()
      typeTitle('Renamed')
      act(() => { vi.advanceTimersByTime(0) })
      expect(title()).toHaveFocus()
      click('Edit Initial')
      expect(screen.getByText('Edit Action')).toHaveFocus()
      title().focus()
      act(() => { vi.advanceTimersByTime(0) })
      expect(title()).toHaveFocus()
      expect(title()).toHaveValue('Renamed')
    } finally {
      vi.useRealTimers()
    }
  })

  it.each([503, 403])('protects a link-only draft while the project list returns %i', async status => {
    const client = createTestQueryClient()
    const alpha = { id: 'a', name: 'Alpha' }
    const beta = { id: 'b', name: 'Beta' }
    const gamma = { id: 'c', name: 'Gamma' }
    const list = vi.mocked(projectApi.apiV1ProjectsGet).mockResolvedValue([alpha, beta, gamma])
    vi.mocked(projectApi.apiV1ProjectsIdGet).mockResolvedValue(alpha)
    vi.mocked(projectApi.apiV1ProjectsProjectIdActionsGet).mockResolvedValue([
      { id: '1', title: 'First', primaryProjectId: 'a' },
      { id: '2', title: 'Second', primaryProjectId: 'a' },
    ])
    render(<QueryClientProvider client={client}><App /></QueryClientProvider>)
    fireEvent.click(await screen.findByRole('button', { name: 'Alpha' }))
    const first = await screen.findByRole('button', { name: 'Edit First' })
    screen.getByText('Create New Action').scrollIntoView = vi.fn()
    fireEvent.click(first)
    click('Link to another project')
    const target = 'Select Target Project'
    fireEvent.change(await screen.findByLabelText(target), { target: { value: 'b' } })
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(false)
    const failList = async () => {
      list.mockRejectedValueOnce({ response: { status } })
      await act(() => client.invalidateQueries({ queryKey: ['projects'] }))
      await screen.findByText(/Project choices unavailable/)
      expect(screen.queryAllByText(/Beta/)).toHaveLength(0)
      expect(screen.queryByRole('button', { name: 'Confirm Link' })).toBeNull()
    }
    await failList()
    click('Edit Second')
    expect(confirm).toHaveBeenCalledTimes(1)
    expect(title()).toHaveValue('First')
    if (status === 403) list.mockResolvedValue([alpha, gamma])
    click('Retry loading projects')
    expect(await screen.findByLabelText(target)).toHaveValue(status === 403 ? '' : 'b')
    if (status === 403) {
      expect(screen.queryAllByText(/Beta/)).toHaveLength(0)
      expect(screen.getByRole('button', { name: 'Confirm Link' })).toBeDisabled()
      fireEvent.change(screen.getByLabelText(target), { target: { value: 'c' } })
    }
    await failList()
    confirm.mockReturnValue(true)
    click('Edit Second')
    expect(confirm).toHaveBeenCalledTimes(2)
    expect(title()).toHaveValue('Second')
    click('Retry loading projects')
    click('Link to another project')
    expect(await screen.findByLabelText(target)).toHaveValue('')
    expect(actionApi.apiV1ActionsIdProjectLinksPost).not.toHaveBeenCalled()
    expect(actionApi.apiV1ActionsIdPatch).not.toHaveBeenCalled()
    expect(actionApi.apiV1ActionsPost).not.toHaveBeenCalled()
  })

  it('hides denied cached projects in both navigation and link choices', async () => {
    const client = await openAlpha()
    click('Link to another project')
    await screen.findByRole('option', { name: /Beta/ })
    fireEvent.change(screen.getByLabelText('Select Target Project'), { target: { value: 'b' } })
    vi.mocked(projectApi.apiV1ProjectsGet).mockRejectedValueOnce({ response: { status: 403 } })
    await act(() => client.invalidateQueries({ queryKey: ['projects'] }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load projects.')
    expect(screen.queryAllByText(/Beta/)).toHaveLength(0)
    expect(title()).toHaveValue('Draft')
    click('Retry loading projects')
    expect(await screen.findByLabelText('Select Target Project')).toHaveValue('b')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('only announces an empty list after a successful action read', async () => {
    vi.mocked(projectApi.apiV1ProjectsIdGet).mockResolvedValue({ id: 'a', name: 'Alpha' })
    vi.mocked(projectApi.apiV1ProjectsProjectIdActionsGet)
      .mockRejectedValueOnce({ status: 403, message: 'confidential details' })
      .mockResolvedValueOnce([])
    render(<QueryClientProvider client={createTestQueryClient()}>
      <ProjectDetail projectId="a" onDraftChange={vi.fn()} />
    </QueryClientProvider>)
    await screen.findByText('Alpha')
    const empty = 'No actions yet for this project.'
    expect(screen.queryByText(empty)).not.toBeInTheDocument()
    expect(await screen.findByRole('alert')).toHaveTextContent('Unable to load actions.')
    expect(screen.queryByText(/confidential/)).not.toBeInTheDocument()
    click('Retry loading actions')
    expect(await screen.findByText(empty)).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(projectApi.apiV1ProjectsIdGet).toHaveBeenCalledTimes(1)
  })

  it('keeps the draft on reselection and asks before switching actions', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValueOnce(false).mockReturnValue(true)
    const client = await openAlpha()
    await act(() => client.setQueryData(['projectActions', 'a'], [
      { id: 'initial', title: 'Initial', revision: 1 }, { id: 'next', title: 'Next', revision: 1 },
    ]))
    await screen.findByText('Next')
    click('Edit Initial')
    expect(confirm).not.toHaveBeenCalled()
    click('Edit Next')
    expect(title()).toHaveValue('Draft')
    click('Edit Next')
    expect(title()).toHaveValue('Next')
    expect(confirm).toHaveBeenCalledTimes(2)
    expect(actionApi.apiV1ActionsIdPatch).not.toHaveBeenCalled()
  })

  it('can cancel navigation or discard an edit before creating in cached Beta', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValueOnce(false).mockReturnValue(true)
    await openAlpha()
    click('Beta')
    expect(screen.getByTestId('project-id')).toHaveTextContent('ID: a')
    expect(title()).toHaveValue('Draft')
    click('Beta')
    expect(confirm).toHaveBeenCalledTimes(2)
    expect(title()).toHaveValue('')
    typeTitle('From Beta')
    click('Save Action')
    await waitFor(() => expect(actionApi.apiV1ActionsPost).toHaveBeenCalledWith(
      expect.objectContaining({ actionCreateRequest: { title: 'From Beta', primaryProjectId: 'b' } })))
    expect(actionApi.apiV1ActionsIdPatch).not.toHaveBeenCalled()
    await waitFor(() => expect(title()).toHaveValue(''))
    click('Alpha')
    expect(confirm).toHaveBeenCalledTimes(2)
    expect(title()).toHaveValue('')
    screen.getByText('Create New Action').scrollIntoView = vi.fn()
    click('Edit Initial')
    expect(title()).toHaveValue('Initial')
    click('Cancel')
    expect(title()).toHaveValue('')
  })

  it('starts a new creation for the same title in another project after a lost response', async () => {
    const post = vi.mocked(actionApi.apiV1ActionsPost).mockReset()
      .mockRejectedValueOnce(new Error('Lost response'))
      .mockResolvedValueOnce({ id: 'created' })
    await openAlpha()
    click('Cancel')
    typeTitle('Same title')
    click('Save Action')
    expect(await screen.findByRole('alert')).toHaveTextContent('Lost response')
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    click('Beta')
    await screen.findByRole('heading', { name: 'Beta' })
    typeTitle('Same title')
    click('Save Action')
    await waitFor(() => expect(title()).toHaveValue(''))
    const requests = post.mock.calls.map(([request]) => request)
    expect(requests.map(request => request.actionCreateRequest.primaryProjectId)).toEqual(['a', 'b'])
    expect(requests[1].idempotencyKey).not.toBe(requests[0].idempotencyKey)
  })

  it('keeps a creation draft in Beta when an Alpha write completes late', async () => {
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    let finish!: (action: ActionDTO) => void
    vi.mocked(actionApi.apiV1ActionsIdPatch).mockReturnValueOnce(new Promise(resolve => { finish = resolve }))
    const client = await openAlpha()
    click('Save Action')
    await screen.findByText('Saving...')
    expect(actionApi.apiV1ActionsIdPatch).toHaveBeenCalledWith(expect.objectContaining({ id: 'initial' }))
    click('Beta')
    typeTitle('Keep me')
    await act(async () => finish({ id: 'initial', title: 'Draft' }))
    await waitFor(() => expect(client.isMutating()).toBe(0))
    expect(title()).toHaveValue('Keep me')
    vi.mocked(window.confirm).mockReturnValue(false)
    click('Alpha')
    expect(screen.getByTestId('project-id')).toHaveTextContent('ID: b')
    expect(title()).toHaveValue('Keep me')
  })
})

describe('Project editing', () => {
  const patch = vi.mocked(projectApi.apiV1ProjectsIdPatch)
  const button = (name: string) => screen.getByRole('button', { name })
  const edit = async (status: 'ACTIVE' | 'CLOSED' = 'ACTIVE') => {
    const client = createTestQueryClient()
    const projects = [{ id: 'a', name: 'Alpha', status, revision: 3 }, { id: 'b', name: 'Beta', status, revision: 1 }]
    vi.mocked(projectApi.apiV1ProjectsGet).mockResolvedValue(projects)
    vi.mocked(projectApi.apiV1ProjectsIdGet).mockImplementation(async ({ id }) => projects.find(p => p.id === id)!)
    vi.mocked(projectApi.apiV1ProjectsProjectIdActionsGet).mockResolvedValue([])
    render(<QueryClientProvider client={client}><App /></QueryClientProvider>)
    fireEvent.click(await screen.findByRole('button', { name: 'Alpha' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Edit Project' }))
    return { client, name: screen.getByLabelText('Name') }
  }
  afterEach(() => {
    vi.restoreAllMocks()
    vi.clearAllMocks()
  })

  it('prevents reopening a closed project and cancels without writing', async () => {
    const { name } = await edit('CLOSED')
    expect(screen.getByLabelText('Project status')).toBeDisabled()
    fireEvent.change(name, { target: { value: '  ' } })
    expect(button('Save Project')).toBeDisabled()
    fireEvent.click(button('Cancel Project Edit'))
    await waitFor(() => expect(button('Edit Project')).toHaveFocus())
    expect(patch).not.toHaveBeenCalled()
  })

  it('keeps the original revision, draft and confirmed projections until acceptance', async () => {
    const { client, name } = await edit()
    const invalidate = vi.spyOn(client, 'invalidateQueries')
    fireEvent.change(name, { target: { value: 'Draft' } })
    await act(() => client.setQueryData(['project', 'a'], { id: 'a', name: 'Remote', revision: 4, status: 'ACTIVE' }))
    await screen.findByRole('heading', { name: 'Remote' })
    vi.mocked(projectApi.apiV1ProjectsIdGet).mockResolvedValueOnce({ id: 'a', name: 'Latest', revision: 5, status: 'ACTIVE' })
    patch.mockRejectedValueOnce({ response: { status: 412 } })
    fireEvent.click(button('Save Project'))
    expect(await screen.findByRole('alert')).toHaveTextContent('Latest')
    expect(name).toHaveValue('Draft')
    expect(patch).toHaveBeenCalledWith({
      id: 'a', ifMatch: '"3"', idempotencyKey: expect.any(String), projectPatchRequest: { name: 'Draft' },
    })
    expect(invalidate).not.toHaveBeenCalled()
    fireEvent.click(button('Cancel Project Edit'))
    fireEvent.click(button('Edit Project'))
    const input = screen.getByLabelText('Name')
    expect(input).toHaveValue('Latest')
    fireEvent.change(input, { target: { value: 'Adjusted' } })
    let finish!: (value: ProjectDTO) => void
    patch.mockReturnValueOnce(new Promise(resolve => { finish = resolve }))
    fireEvent.click(button('Save Project'))
    await screen.findByText('Saving project...')
    expect(input).toBeDisabled()
    expect(button('Save Project')).toBeDisabled()
    expect(button('Alpha')).toBeInTheDocument()
    expect(invalidate).not.toHaveBeenCalled()
    expect(patch.mock.calls[1][0].ifMatch).toBe('"5"')
    expect(patch.mock.calls[1][0].idempotencyKey).not.toEqual(patch.mock.calls[0][0].idempotencyKey)
    await act(async () => finish({ id: 'a', name: 'Adjusted', status: 'ACTIVE', revision: 6 }))
    await screen.findByText('Project saved.')
    expect(invalidate).toHaveBeenCalledWith({ queryKey: ['projects'] })
    expect(invalidate).toHaveBeenCalledWith({ queryKey: ['project', 'a'] })
  })

  it('guards project changes and keeps an independent action draft on cancellation', async () => {
    const confirm = vi.spyOn(window, 'confirm').mockReturnValueOnce(false).mockReturnValue(true)
    const { name } = await edit()
    fireEvent.change(name, { target: { value: 'Draft' } })
    fireEvent.click(button('Beta'))
    expect(name).toHaveValue('Draft')
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'Action draft' } })
    fireEvent.click(button('Cancel Project Edit'))
    fireEvent.click(button('Beta'))
    expect(confirm).toHaveBeenCalledTimes(2)
    await screen.findByRole('heading', { name: 'Beta' })
    fireEvent.click(button('Edit Project'))
    expect(screen.getByLabelText('Name')).toHaveValue('Beta')
    expect(patch).not.toHaveBeenCalled()
  })
})

describe('ProjectList', () => {
  it.each(['\u00A0', ' ', ' \u00A0 '])('rejects blank project name %j before submission', async name => {
    const user = userEvent.setup()
    const list = vi.mocked(projectApi.apiV1ProjectsGet).mockReset().mockResolvedValue([])
    const post = vi.mocked(projectApi.apiV1ProjectsPost).mockReset()
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ProjectList onSelectProject={vi.fn()} selectedProjectId={null} />
      </QueryClientProvider>,
    )
    const input = await screen.findByLabelText('Project Name')
    await act(() => user.type(input, name))
    expect(input).toHaveAttribute('aria-invalid', 'true')
    expect(input).toHaveAccessibleDescription('Enter a non-blank project name.')
    expect(screen.getByRole('button', { name: 'Create Project' })).toBeDisabled()
    await act(() => user.keyboard('{Enter}'))
    fireEvent.submit(input.closest('form')!)
    await act(() => user.tab())
    expect(post).not.toHaveBeenCalled()
    expect(input).toHaveValue(name)
    expect(list).toHaveBeenCalledOnce()
    expect(screen.getByText('No projects found.')).toBeVisible()
  })

  it('identifies existing blank projects by UUID', async () => {
    const user = userEvent.setup()
    const select = vi.fn()
    const id = 'a4d77a84-68e9-445d-ad49-f7a9ef225760'
    vi.mocked(projectApi.apiV1ProjectsGet).mockReset().mockResolvedValue([{ id, name: '\u00A0' }])
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ProjectList onSelectProject={select} selectedProjectId={null} />
      </QueryClientProvider>,
    )
    const item = await screen.findByRole('button', { name: id })
    expect(item).toHaveTextContent(id)
    await act(() => user.tab())
    expect(item).toHaveFocus()
    await act(() => user.keyboard('{Enter}'))
    expect(select).toHaveBeenCalledWith(id)
  })

  it.each(['Alpha', 'Alpha\u00A0Beta'])('preserves %j through submission and list selection', async name => {
    const user = userEvent.setup()
    const select = vi.fn()
    const created = { id: 'new-project', name }
    vi.mocked(projectApi.apiV1ProjectsGet).mockReset().mockResolvedValueOnce([]).mockResolvedValue([created])
    const post = vi.mocked(projectApi.apiV1ProjectsPost).mockReset()
    post.mockResolvedValueOnce(created)
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ProjectList onSelectProject={select} selectedProjectId={null} />
      </QueryClientProvider>,
    )
    const input = await screen.findByLabelText('Project Name')
    await act(() => user.type(input, name))
    expect(input).toHaveValue(name)
    const create = screen.getByRole('button', { name: 'Create Project' })
    await act(() => user.click(create))
    expect(post.mock.calls.map(([request]) => request.projectCreateRequest)).toEqual([{ name }])
    const item = await screen.findByRole('button', { name })
    expect(item.textContent).toBe(name)
    expect(item).toHaveAccessibleName(name)
    item.focus()
    await act(() => user.keyboard('{Enter}'))
    expect(select).toHaveBeenCalledWith(created.id)
    expect(input).toHaveValue('')
  })

  it('locks the submitted name and clears it only after confirmation', async () => {
    const user = userEvent.setup()
    const created = { id: 'a', name: 'Alpha' }
    let confirm!: () => void
    const pending = new Promise<void>(resolve => { confirm = resolve })
    const post = vi.mocked(projectApi.apiV1ProjectsPost).mockReset()
      .mockReturnValueOnce(pending.then(() => created))
    const list = vi.mocked(projectApi.apiV1ProjectsGet).mockReset().mockResolvedValue([])
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ProjectList onSelectProject={() => {}} selectedProjectId={null} />
      </QueryClientProvider>,
    )
    const input = await screen.findByLabelText('Project Name')
    await act(() => user.type(input, 'Alpha{Enter}'))
    expect(await screen.findByRole('button', { name: 'Creating...' })).toBeDisabled()
    expect(input).toBeDisabled()
    await act(() => user.type(input, 'Beta{Enter}'))
    fireEvent.submit(input.closest('form')!)
    expect(input).toHaveValue('Alpha')
    expect(screen.getByText('No projects found.')).toBeVisible()
    expect(screen.queryByRole('button', { name: 'Alpha' })).toBeNull()

    expect(list).toHaveBeenCalledOnce()
    list.mockResolvedValue([created])
    confirm()
    expect(await screen.findByRole('button', { name: 'Alpha' })).toBeVisible()
    expect(list).toHaveBeenCalledTimes(2)
    await waitFor(() => expect(input).toBeEnabled())
    expect(input).toHaveValue('')
    expect(post.mock.calls.map(([request]) => request.projectCreateRequest)).toEqual([{ name: 'Alpha' }])
  })

  it('reuses the key only for an unchanged uncertain project creation', async () => {
    let rejectFirst!: (error: Error) => void
    const pending = new Promise<never>((_, reject) => { rejectFirst = reject })
    const post = vi.mocked(projectApi.apiV1ProjectsPost).mockReset()
      .mockReturnValueOnce(pending)
      .mockRejectedValueOnce(new Error('Lost again'))
      .mockResolvedValue({ id: 'created', name: 'Revised' })
    vi.mocked(projectApi.apiV1ProjectsGet).mockResolvedValue([])
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ProjectList onSelectProject={() => {}} selectedProjectId={null} />
      </QueryClientProvider>,
    )
    const input = await screen.findByLabelText('Project Name')
    const submit = () => fireEvent.click(screen.getByRole('button', { name: 'Create Project' }))
    await verifyCreationRetry(input, submit, rejectFirst,
      () => expect(screen.queryByText('Draft')).not.toBeInTheDocument(),
      () => post.mock.calls.map(([request]) => request.idempotencyKey),
    )
  })

  it('renders projects and handles creation', async () => {
    vi.mocked(projectApi.apiV1ProjectsGet).mockResolvedValue([{ id: '1', name: 'Project 1', status: 'ACTIVE' }])

    const queryClient = createTestQueryClient()
    render(
      <QueryClientProvider client={queryClient}>
        <ProjectList onSelectProject={() => {}} selectedProjectId={null} />
      </QueryClientProvider>,
    )

    expect(screen.getByText('Loading projects...')).toBeInTheDocument()

    await waitFor(() => expect(screen.getByText('Project 1')).toBeInTheDocument())

    // Test creation
    vi.mocked(projectApi.apiV1ProjectsPost).mockResolvedValue({ id: '2', name: 'Project 2' })

    const input = screen.getByPlaceholderText('e.g. My New Initiative')
    const button = screen.getByText('Create Project')

    fireEvent.change(input, { target: { value: 'Project 2' } })
    fireEvent.click(button)

    await waitFor(() => expect(projectApi.apiV1ProjectsPost).toHaveBeenCalled())
  })
})
