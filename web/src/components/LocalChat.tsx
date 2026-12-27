import { useState, type FormEvent } from 'react'
import { chatApi } from '../api'
import { ResponseError, type LocalChatReply } from '../generated'

export function LocalChat() {
  const [message, setMessage] = useState('')
  const [pending, setPending] = useState(false)
  const [reply, setReply] = useState<LocalChatReply>()
  const [error, setError] = useState('')
  const blocked = pending || !message.trim()

  async function send(event: FormEvent) {
    event.preventDefault()
    if (blocked) return
    setPending(true)
    setError('')
    setReply(undefined)
    try {
      const result = await chatApi.sendLocalChat({ localChatRequest: { message } },
        { redirect: 'error', signal: AbortSignal.timeout(125000) })
      setReply(result)
      setMessage('')
    } catch (failure) {
      setError(failure instanceof ResponseError && failure.response.status === 403
        ? 'You do not have permission to use local chat.'
        : 'Local chat is unavailable. Check Docker Model Runner and try again.')
    } finally {
      setPending(false)
    }
  }

  return (
    <details className="card local-chat">
      <summary>Local chat</summary>
      <form onSubmit={send} autoComplete="off">
        <label htmlFor="chat-message">Message to the local model (up to 4096 characters)</label>
        <textarea id="chat-message" maxLength={4096} value={message} readOnly={pending}
          spellCheck={false} aria-describedby={error ? 'chat-error' : undefined}
          onChange={event => setMessage(event.target.value)} />
        <button type="submit" aria-disabled={blocked}>Send message</button>
        {error && <p role="alert" id="chat-error">{error}</p>}
        <div role="status">
          {pending && 'Waiting for the local model…'}
          {reply && <p><strong>{reply.model}</strong>{'\n'}{reply.answer}</p>}
        </div>
      </form>
    </details>
  )
}
