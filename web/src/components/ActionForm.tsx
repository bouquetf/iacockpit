import React, { useState, useLayoutEffect, useRef } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { actionApi, projectApi, generateIdempotencyKey } from '../api'
import { ActionDTO, ActionState, ProjectDTO, instanceOfActionState } from '@/generated'

type MutationError = Error & { response?: Response }

function isConfirmed(value: unknown, id: string): value is ActionDTO {
  const dto = value as ActionDTO | null
  return dto?.id === id && typeof dto.title === 'string' && instanceOfActionState(dto.state)
    && Number.isSafeInteger(dto.revision)
}

interface ActionFormProps {
  projectId: string
  action?: ActionDTO | null
  onDraftChange?: (dirty: boolean) => void
  onPendingChange?: (pending: boolean) => void
  targetAvailable?: boolean
  onSuccess: (operation?: 'link') => void | Promise<void>
  onCancel: () => void
}

export const ActionForm: React.FC<ActionFormProps> = ({
  projectId, action, onSuccess, onCancel, onDraftChange, onPendingChange, targetAvailable = true,
}) => {
  // The form is keyed by action ID. Reselecting that ID keeps the draft's original base.
  const [target] = useState(() => ({
    projectId, actionId: action?.id, revision: action?.revision,
    title: action?.title ?? '', state: action?.state ?? ActionState.Open,
  }))
  const [title, setTitle] = useState(target.title)
  const lastCreation = useRef<{ title: string, projectId: string, key: string }>()
  const lastPatch = useRef<{ command: string, key: string }>()
  const lastLink = useRef<{ id: string, ifMatch: string, projectId: string, key: string }>()
  const [state, setState] = useState<ActionState>(target.state)
  const [error, setError] = useState<string | null>(null)
  const [conflict, setConflict] = useState<ActionDTO | 'loading' | 'failed' | null>(null)
  const conflictData = typeof conflict === 'object' ? conflict : null
  const revision = conflictData?.revision ?? target.revision
  const confirmedState = conflictData?.state ?? target.state
  const terminal = confirmedState === ActionState.Completed || confirmedState === ActionState.Cancelled
  const availableStates = terminal ? [confirmedState] : Object.values(ActionState)
  const saveState = terminal ? confirmedState : state
  const [showLinkSelection, setShowLinkSelection] = useState(false)
  const [selectedProjectId, setSelectedProjectId] = useState('')
  const linkHeadingRef = useRef<HTMLHeadingElement>(null)
  const linkButtonRef = useRef<HTMLButtonElement>(null)
  const alertRef = useRef<HTMLDivElement>(null)
  const restoreLinkFocus = useRef(false)

  useLayoutEffect(() => {
    if (showLinkSelection) linkHeadingRef.current?.focus()
    else if (restoreLinkFocus.current) {
      restoreLinkFocus.current = false
      linkButtonRef.current?.focus()
    }
  }, [showLinkSelection])

  const { data: allProjects, isError: projectsUnavailable } = useQuery({
    queryKey: ['projects'],
    queryFn: () => projectApi.apiV1ProjectsGet(),
    enabled: !!action?.id,
  })

  const primaryProjectId = conflictData?.primaryProjectId ?? action?.primaryProjectId
  const otherProjects = projectsUnavailable ? [] :
    allProjects?.filter(p => p.id && p.id !== projectId && p.id !== primaryProjectId) ?? []
  const linkTargetId = otherProjects.find(p => p.id === selectedProjectId)?.id ?? ''
  const fieldsDirty = title !== target.title || state !== target.state
  const linkDirty = showLinkSelection && !!(projectsUnavailable ? selectedProjectId : linkTargetId)
  const dirty = fieldsDirty || linkDirty
  useLayoutEffect(() => {
    onDraftChange?.(dirty)
  }, [dirty, onDraftChange])

  const checkTarget = () => {
    if (!targetAvailable || projectId !== target.projectId || action?.id !== target.actionId || (action && !action.id)) {
      throw new Error('This action is no longer available in the selected project.')
    }
  }

  const loadCurrent = async (response?: Response) => {
    const id = target.actionId
    if (!id) return
    setConflict('loading')
    setError('Conflict (412). Loading current action…')
    const fail = () => {
      setConflict('failed')
      setError('Conflict (412). Could not load the current action. Your draft is still here.')
    }
    try {
      checkTarget()
      const body: unknown = await response?.json().catch(() => null)
      const current: unknown = isConfirmed(body, id) ? body : await actionApi.apiV1ActionsIdGet({ id })
      if (!isConfirmed(current, id)) return fail()
      setConflict(current)
      setSelectedProjectId(selected => selected === current.primaryProjectId ? '' : selected)
      setError('Save failed because the data was updated by another user in the meantime (412).')
    } catch {
      fail()
    }
  }

  const handleMutationError = async (err: MutationError) => {
    if (err.response?.status === 412 && target.actionId) {
      await loadCurrent(err.response)
    } else {
      setError('An unexpected error occurred: ' + (err.message || 'Please try again.'))
    }
  }

  const mutation = useMutation({
    mutationFn: async () => {
      checkTarget()
      if (action && action.id) {
        const request = {
          id: action.id,
          ifMatch: revision == null ? '' : `"${revision}"`,
          actionPatchRequest: { title, state: saveState },
        }
        const command = JSON.stringify(request)
        if (lastPatch.current?.command !== command) lastPatch.current = { command, key: generateIdempotencyKey() }
        return actionApi.apiV1ActionsIdPatch({ ...request, idempotencyKey: lastPatch.current.key })
      } else {
        if (lastCreation.current?.title !== title || lastCreation.current.projectId !== projectId) {
          lastCreation.current = { title, projectId, key: generateIdempotencyKey() }
        }
        return actionApi.apiV1ActionsPost({
          idempotencyKey: lastCreation.current.key,
          actionCreateRequest: { title, primaryProjectId: projectId },
        })
      }
    },
    onSuccess: () => {
      lastPatch.current = undefined
      setError(null)
      if (!action) {
        lastCreation.current = undefined
        setTitle('')
      }
      return onSuccess()
    },
    onError: handleMutationError,
  })

  const linkMutation = useMutation({
    mutationFn: (targetProjectId: string) => {
      checkTarget()
      if (!action?.id) throw new Error('An existing action is required to add a project link.')
      const ifMatch = revision == null ? '' : `"${revision}"`
      if (lastLink.current?.id !== action.id || lastLink.current.ifMatch !== ifMatch || lastLink.current.projectId !== targetProjectId) {
        lastLink.current = { id: action.id, ifMatch, projectId: targetProjectId, key: generateIdempotencyKey() }
      }
      return actionApi.apiV1ActionsIdProjectLinksPost({
        id: action.id,
        ifMatch,
        idempotencyKey: lastLink.current.key,
        actionProjectLinkRequest: { projectId: targetProjectId },
      })
    },
    onSuccess: () => {
      lastLink.current = undefined
      setError(null)
      setShowLinkSelection(false)
      return onSuccess('link')
    },
    onError: (err: MutationError) => {
      if (err.response?.status === 403) setError('You do not have permission to link this action to the selected project.')
      else return handleMutationError(err)
    },
  })

  // The mutation observer can report failure before React mounts the alert.
  const hasAlert = !!error
  useLayoutEffect(() => {
    if (hasAlert && (mutation.isError || linkMutation.isError)) alertRef.current?.focus()
  }, [hasAlert, mutation.isError, linkMutation.isError])
  const pending = mutation.isPending || linkMutation.isPending
  useLayoutEffect(() => onPendingChange?.(pending), [pending, onPendingChange])
  const blocked = pending || conflict === 'loading' || conflict === 'failed'

  return (
    <div style={{ position: 'relative' }}>
      {error && (
        <div role="alert" className="error-message" ref={alertRef} tabIndex={-1}>
          <p><strong>{error}</strong></p>
          {conflict === 'failed' && (
            <button type="button" onClick={() => loadCurrent()}>Retry loading current action</button>
          )}
          {conflictData && (
            <div style={{ marginTop: '0.5rem', fontSize: '0.875rem' }}>
              <p>Current server values:</p>
              <ul>
                <li>Title: {conflictData.title}</li>
                <li>State: {conflictData.state}</li>
              </ul>
              {state !== saveState && (
                <p>{state} is no longer available. Saving will update only the title and keep {saveState}.</p>
              )}
              <p>Review your draft before replacing revision {conflictData.revision}, or cancel to discard it.</p>
            </div>
          )}
        </div>
      )}

      <form
        onSubmit={(e) => {
          e.preventDefault()
          if (blocked) return
          if (linkDirty && !window.confirm('Discard the selected project link if the action is saved?')) return
          mutation.mutate()
        }}
      >
        <div style={{ marginBottom: '1.5rem' }}>
          <label htmlFor="action-title">Action Title</label>
          <input
            id="action-title"
            disabled={pending}
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            aria-required="true"
            placeholder="What needs to be done?"
          />
        </div>

        {action && (
          <div style={{ marginBottom: '1.5rem' }}>
            <label htmlFor="action-state">Status</label>
            <select
              id="action-state"
              disabled={pending || terminal}
              value={saveState}
              onChange={(e) => setState(e.target.value as ActionState)}
            >
              {availableStates.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
        )}

        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          <button type="submit" disabled={blocked}>
            {mutation.isPending ? 'Saving...' : conflictData ? 'Save draft over current version' : 'Save Action'}
          </button>

          {action && action.id && !showLinkSelection && (
            <button
              type="button"
              className="secondary"
              ref={linkButtonRef}
              onClick={() => setShowLinkSelection(true)}
              disabled={pending}
            >
              Link to another project
            </button>
          )}

          <button type="button" className="ghost" onClick={() => {
            lastCreation.current = undefined
            setTitle('')
            setError(null)
            onCancel()
          }} disabled={pending}>
            Cancel
          </button>
        </div>
      </form>

      {showLinkSelection && (
        <section className="card" style={{ marginTop: '1.5rem', backgroundColor: '#e5edff', border: '1px solid #0f62fe' }} aria-labelledby="link-heading">
          <h4 id="link-heading" ref={linkHeadingRef} tabIndex={-1}>Link to Another Project</h4>
          {projectsUnavailable ? (
            <p>Project choices unavailable. Retry loading projects in the project list.</p>
          ) : otherProjects.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label htmlFor="link-project-select">Select Target Project</label>
                <select
                  id="link-project-select"
                  disabled={pending}
                  value={linkTargetId}
                  onChange={(e) => setSelectedProjectId(e.target.value)}
                >
                  <option value="">-- Choose a project --</option>
                  {otherProjects.map((p: ProjectDTO) => (
                    <option key={p.id} value={p.id}>
                      {p.name} ({p.id})
                    </option>
                  ))}
                </select>
              </div>
              <div style={{ display: 'flex', gap: '1rem' }}>
                <button
                  type="button"
                  onClick={() => {
                    if (blocked || !linkTargetId) return
                    if (fieldsDirty && !window.confirm('Discard unsaved title or status changes if the link succeeds?')) return
                    linkMutation.mutate(linkTargetId)
                  }}
                  disabled={!linkTargetId || blocked}
                >
                  {linkMutation.isPending ? 'Linking...' : 'Confirm Link'}
                </button>
              </div>
            </div>
          ) : (
            <p>No other projects available to link.</p>
          )}
          <button type="button" className="secondary" style={{ marginTop: '1rem' }} disabled={pending} onClick={() => {
            restoreLinkFocus.current = true
            setShowLinkSelection(false)
          }}>
            Cancel
          </button>
        </section>
      )}
    </div>
  )
}
