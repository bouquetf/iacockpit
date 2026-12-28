import { ProfileChoice, ProfileDetails } from './ProfileChoice'
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { generateIdempotencyKey, projectApi } from '../api'
import type { ApiV1ProjectsIdPatchRequest, ProjectDTO, ProjectPatchRequest, ProjectStatus } from '@/generated'

const transitions: Record<ProjectStatus, ProjectStatus[]> = {
  INCUBATION: ['ACTIVE', 'CLOSED'],
  ACTIVE: ['PAUSED', 'CLOSED'],
  PAUSED: ['ACTIVE', 'CLOSED'],
  CLOSED: [],
}

interface Props {
  project: ProjectDTO
  onDraftChange: (dirty: boolean) => void
}

export function ProjectEditor({ project, onDraftChange }: Props) {
  const client = useQueryClient()
  const edit = useRef<HTMLButtonElement>(null)
  const submit = useRef<HTMLButtonElement>(null)
  const returnFocus = useRef<'edit' | 'submit'>()
  const [base, setBase] = useState<ProjectDTO>()
  const [draft, setDraft] = useState<ProjectPatchRequest>({})
  const [confirmed, setConfirmed] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(false)
  const last = useRef<{ command: string, key: string }>()
  const patch: ProjectPatchRequest = {}
  if (draft.name !== base?.name) patch.name = draft.name
  if (draft.description !== (base?.description ?? '') && draft.description !== undefined) patch.description = draft.description
  if (draft.status !== base?.status) patch.status = draft.status
  if (draft.profileRevision) patch.profileRevision = draft.profileRevision
  const dirty = !!base && Object.keys(patch).length > 0
  useEffect(() => onDraftChange(dirty), [dirty, onDraftChange])

  const close = (success: boolean) => {
    returnFocus.current = 'edit'
    setBase(undefined)
    setSaved(success)
  }
  const save = useMutation({
    mutationFn: (request: ApiV1ProjectsIdPatchRequest) => projectApi.apiV1ProjectsIdPatch(request),
    onSuccess: async (_, { id }) => {
      await Promise.all([
        client.invalidateQueries({ queryKey: ['projects'] }),
        client.invalidateQueries({ queryKey: ['project', id] }),
      ])
      close(true)
    },
    onError: async (failure: Error & { response?: Response }, { id }) => {
      if (failure.response?.status === 412) {
        try {
          const current = await projectApi.apiV1ProjectsIdGet({ id })
          setError(`Project changed. Current values: ${current.name}, ${current.status}, ${current.description ?? ''}. Cancel and reopen to edit the latest version.`)
          client.setQueryData(['project', id], current)
        } catch {
          setError('Project changed. Could not load current values. Keep a copy of your draft before reloading.')
        }
      } else if (patch.profileRevision) {
        setError('Could not save this project. Check the profile revision and try again.')
      } else {
        setError('Could not save this project. Check the name and status and try again.')
      }
      returnFocus.current = 'submit'
    },
  })

  // Wait for React to mount Edit or re-enable Save, even after a fast response.
  useLayoutEffect(() => {
    if (!returnFocus.current) return
    const target = returnFocus.current === 'edit' ? edit.current : submit.current
    if (!target || target.disabled) return
    returnFocus.current = undefined
    const active = document.activeElement
    if (active !== document.body && !target.form?.contains(active)) return
    target.focus({ preventScroll: true })
    target.scrollIntoView?.({ block: 'center', inline: 'nearest' })
  })

  const validName = !!draft.name?.trim() && Array.from(draft.name).length <= 255
  const options = base?.status ? [base.status, ...transitions[base.status]] : []
  const changingRevision = !!base?.profile && !!patch.profileRevision
  const valid = (!changingRevision || confirmed) && dirty && validName && draft.status && options.includes(draft.status)
  return <>
    {project.profile && <ProfileDetails profile={project.profile} />}
    {!base && <button ref={edit} className="ghost"
      disabled={!project.status || project.revision == null}
      onClick={() => {
        setError('')
        setSaved(false)
        setConfirmed(false)
        setBase(project)
        setDraft({ name: project.name, description: project.description ?? '', status: project.status })
      }}>Edit Project</button>}
    <div role="status">{saved ? 'Project saved.' : save.isPending ? 'Saving project...' : ''}</div>
    {base && <form aria-label="Edit project" onSubmit={event => {
      event.preventDefault()
      if (!valid || save.isPending || !base.id || base.id !== project.id || base.revision == null) return
      const request = { id: base.id, ifMatch: `"${base.revision}"`, projectPatchRequest: patch }
      const command = JSON.stringify(request)
      if (last.current?.command !== command) last.current = { command, key: generateIdempotencyKey() }
      setError('')
      save.mutate({ ...request, idempotencyKey: last.current.key })
    }}>
      <label htmlFor="edit-name">Name</label>
      <input id="edit-name" required autoFocus aria-invalid={!validName}
        aria-describedby={validName ? undefined : 'edit-name-error'}
        disabled={save.isPending} value={draft.name} onChange={e => setDraft({ ...draft, name: e.target.value })} />
      {!validName && <div id="edit-name-error" role="alert">
        {!base.name?.trim() && 'Rename this project before saving changes. '}
        Enter a non-blank name up to 255 characters.
      </div>}
      <label htmlFor="edit-description">Project description</label>
      <textarea id="edit-description" value={draft.description} disabled={save.isPending}
        onChange={e => setDraft({ ...draft, description: e.target.value })} />
      <label htmlFor="edit-status">Project status</label>
      <select id="edit-status" value={draft.status} disabled={save.isPending || options.length === 1}
        onChange={e => setDraft({ ...draft, status: e.target.value as ProjectStatus })}>
        {options.map(status => <option key={status}>{status}</option>)}
      </select>
      <ProfileChoice projectId={base.id} current={base.profile} revision={draft.profileRevision}
        disabled={save.isPending} onChange={profileRevision => {
          setConfirmed(false)
          setDraft({ ...draft, profileRevision })
        }} />
      {changingRevision && <label>
        <input type="checkbox" style={{ width: 20, height: 20, verticalAlign: 'middle' }} checked={confirmed} disabled={save.isPending}
          onChange={event => setConfirmed(event.target.checked)} />
        Confirm profile revision change
      </label>}
      {error && !save.isPending && <div role="alert" className="error-message">{error}</div>}
      <button ref={submit} className="save-project" disabled={save.isPending || !valid}>Save Project</button>
      <button type="button" className="secondary" disabled={save.isPending} onClick={() => close(false)}>Cancel Project Edit</button>
    </form>}
  </>
}
