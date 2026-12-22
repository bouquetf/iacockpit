import { afterEach, describe, it, expect, vi } from 'vitest'
import { cleanup, render, screen, fireEvent, waitFor } from '@testing-library/react'
import { ActionForm } from '@/components/ActionForm'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { actionApi } from '@/api'

vi.mock('@/api', async () => {
  const actual = await vi.importActual('@/api')
  return {
    ...actual,
    actionApi: {
      apiV1ActionsIdPatch: vi.fn(),
      apiV1ActionsIdGet: vi.fn(),
    },
    projectApi: {
      apiV1ProjectsGet: vi.fn().mockResolvedValue([]),
    }
  }
})

const createTestQueryClient = () =>
  new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  })

describe('ActionForm Conflict', () => {
  afterEach(cleanup)
  it.each(['COMPLETED', 'CANCELLED'])('requires an explicit rename after a 412 to %s', async state => {
    const action = { id: '1', title: 'Initial', state: 'OPEN', revision: 1 } as const
    const current = { ...action, title: 'Remote', state, revision: 2 }
    const patch = vi.mocked(actionApi.apiV1ActionsIdPatch).mockReset()
      .mockRejectedValueOnce({ response: new Response(JSON.stringify(current), { status: 412 }) })
      .mockResolvedValueOnce({})
    const success = vi.fn()
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ActionForm projectId="p1" action={action} onSuccess={success} onCancel={vi.fn()} />
      </QueryClientProvider>,
    )
    const title = screen.getByLabelText('Action Title')
    fireEvent.change(title, { target: { value: 'Draft' } })
    fireEvent.change(screen.getByLabelText('Status'), { target: { value: 'IN_PROGRESS' } })
    fireEvent.click(screen.getByText('Save Action'))
    await screen.findByText('Title: Remote')
    expect(title).toHaveValue('Draft')
    expect(screen.getByRole('alert')).toHaveTextContent('IN_PROGRESS is no longer available')
    expect(screen.getByRole('option')).toHaveValue(state)
    expect(patch).toHaveBeenCalledOnce()
    fireEvent.click(screen.getByText('Save draft over current version'))
    await waitFor(() => expect(success).toHaveBeenCalledOnce())
    expect(patch).toHaveBeenCalledTimes(2)
    expect(patch.mock.calls[1][0]).toMatchObject({
      id: '1', ifMatch: '"2"', actionPatchRequest: { title: 'Draft', state },
    })
  })

  it.each([false, true])('recovers from an empty 412 (GET failure: %s)', async (fail) => {
    const action = { id: '1', title: 'Initial', state: 'OPEN', revision: 1 } as const
    const success = vi.fn()
    const patch = vi.mocked(actionApi.apiV1ActionsIdPatch).mockReset()
    const get = vi.mocked(actionApi.apiV1ActionsIdGet).mockReset()
    patch.mockRejectedValueOnce({ response: new Response(null, { status: 412 }) })
    let finish!: () => void
    patch.mockImplementationOnce(() => new Promise(resolve => { finish = () => resolve({}) }))
    if (fail) get.mockRejectedValueOnce(new Error('offline'))
    get.mockResolvedValueOnce({ ...action, title: 'Remote', state: 'IN_PROGRESS', revision: 2 })
    render(
      <QueryClientProvider client={createTestQueryClient()}>
        <ActionForm projectId="p1" action={action} onSuccess={success} onCancel={() => {}} />
      </QueryClientProvider>,
    )
    fireEvent.change(screen.getByLabelText('Action Title'), { target: { value: 'My draft' } })
    fireEvent.click(screen.getByText('Save Action'))
    if (fail) {
      fireEvent.click(await screen.findByText('Retry loading current action'))
    }
    await screen.findByText('Title: Remote')
    expect(screen.getByRole('alert')).toHaveTextContent('State: IN_PROGRESS')
    expect(get).toHaveBeenCalledWith({ id: '1' })
    expect(screen.getByDisplayValue('My draft')).toBeInTheDocument()
    expect(patch).toHaveBeenCalledTimes(1)
    fireEvent.click(screen.getByText('Save draft over current version'))
    await waitFor(() => expect(patch).toHaveBeenCalledTimes(2))
    const [[first], [second]] = patch.mock.calls
    expect(second).toMatchObject({ id: '1', ifMatch: '"2"', actionPatchRequest: { title: 'My draft', state: 'OPEN' } })
    expect(second.idempotencyKey).not.toEqual(first.idempotencyKey)
    expect(success).not.toHaveBeenCalled()
    finish()
    await waitFor(() => expect(success).toHaveBeenCalledTimes(1))
  })

  it('handles 412 conflict error', async () => {
    const action = { id: '1', title: 'Old Title', state: 'OPEN', revision: 1 } as const
    const conflictError = {
      response: {
        status: 412,
        json: () => Promise.resolve({ id: '1', title: 'Conflict Title', state: 'IN_PROGRESS', revision: 2 }),
      },
      message: 'Precondition Failed',
    }

    vi.mocked(actionApi.apiV1ActionsIdPatch).mockRejectedValue(conflictError)

    const queryClient = createTestQueryClient()
    render(
      <QueryClientProvider client={queryClient}>
        <ActionForm projectId="p1" action={action} onSuccess={() => {}} onCancel={() => {}} />
      </QueryClientProvider>,
    )

    const input = screen.getByDisplayValue('Old Title')
    fireEvent.change(input, { target: { value: 'New Title' } })

    const saveButton = screen.getByText('Save Action')
    fireEvent.click(saveButton)

    await waitFor(() => expect(screen.getByText(/Save failed because the data was updated by another user/)).toBeInTheDocument())
    expect(screen.getByText(/Title: Conflict Title/)).toBeInTheDocument()

    // Check that input still has "New Title" (unsaved data preserved)
    expect(screen.getByDisplayValue('New Title')).toBeInTheDocument()
  })
})
