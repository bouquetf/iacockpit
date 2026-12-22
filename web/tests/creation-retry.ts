import { act, fireEvent, screen, waitFor } from '@testing-library/react'
import { expect } from 'vitest'

export async function verifyCreationRetry(
  input: HTMLElement,
  submit: () => void,
  rejectFirst: (error: Error) => void,
  checkUnconfirmed: () => void,
  readKeys: () => string[],
) {
  fireEvent.change(input, { target: { value: 'Draft' } })
  submit()
  await waitFor(() => expect(input).toBeDisabled())
  expect(input).toHaveValue('Draft')
  checkUnconfirmed()
  await act(async () => rejectFirst(new Error('Lost response')))
  expect(await screen.findByRole('alert')).toHaveTextContent('Lost response')
  expect(input).toHaveValue('Draft')
  checkUnconfirmed()
  submit()
  await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('Lost again'))
  expect(input).toHaveValue('Draft')
  checkUnconfirmed()
  for (let i = 0; i < 2; i++) {
    await waitFor(() => expect(input).toBeEnabled())
    fireEvent.change(input, { target: { value: 'Revised' } })
    submit()
    await waitFor(() => expect(input).toHaveValue(''))
  }
  const keys = readKeys()
  expect(keys).toEqual([expect.any(String), keys[0], expect.any(String), expect.any(String)])
  expect(new Set(keys).size).toBe(3)
}
