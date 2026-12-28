import React, { useState, useRef } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { projectApi } from '../api'
import { ActionDTO, ProjectDTO } from '@/generated'
import { ActionForm } from './ActionForm'
import { ProjectTracking } from './ProjectTracking'
import { ProjectEditor } from './ProjectEditor'

interface ProjectDetailProps {
  projectId: string
  onDraftChange: (dirty: boolean) => void
}

function responseStatus(error: unknown) {
  if (!error || typeof error !== 'object' || !('response' in error)) return
  const { response } = error
  if (response && typeof response === 'object' && 'status' in response) return response.status
}

export const ProjectDetail: React.FC<ProjectDetailProps> = ({ projectId, onDraftChange }) => {
  const client = useQueryClient()
  const { data: project, isPending, isError, error, refetch } = useQuery({
    queryKey: ['project', projectId],
    queryFn: async ({ queryKey }) => {
      try {
        return await projectApi.apiV1ProjectsIdGet({ id: projectId })
      } catch (failure) {
        const status = responseStatus(failure)
        // A subsequent outage must never restore a denied or deleted record.
        if (status === 401 || status === 403 || status === 404) client.setQueryData(queryKey, null)
        throw failure
      }
    },
  })

  const available = project?.id === projectId
  React.useLayoutEffect(() => {
    if (!available) onDraftChange(false)
  }, [available, onDraftChange])

  if (isPending) return <div aria-live="polite">Loading project details...</div>
  if (responseStatus(error) === 404 || (!isError && !available)) {
    return <div role="alert" className="error-message">Project not found</div>
  }
  return <>
    {isError && <div>
      <p role="alert" className="error-message">Unable to load project details.</p>
      <button type="button" onClick={() => refetch()}>Retry loading project details</button>
    </div>}
    {available && <ProjectContent project={project} projectId={projectId} onDraftChange={onDraftChange} />}
  </>
}

const ProjectContent: React.FC<ProjectDetailProps & { project: ProjectDTO }> = ({ project, projectId, onDraftChange }) => {
  const queryClient = useQueryClient()
  const [editingAction, setEditingAction] = useState<ActionDTO | null>(null)
  const formHeadingRef = useRef<HTMLHeadingElement>(null)
  const wasEditing = useRef(false)
  function focusEditHeading() {
    formHeadingRef.current?.focus()
    formHeadingRef.current?.scrollIntoView({ behavior: 'smooth' })
  }
  React.useLayoutEffect(() => {
    if (editingAction) focusEditHeading()
    else if (wasEditing.current) formHeadingRef.current?.focus()
    wasEditing.current = !!editingAction
  }, [editingAction])
  const [actionDirty, setActionDirty] = useState(false)
  const [linkConfirmed, setLinkConfirmed] = useState(false)
  const handleActionDraft = React.useCallback((dirty: boolean) => {
    setActionDirty(dirty)
    if (dirty) setLinkConfirmed(false)
  }, [])
  const [actionPending, setActionPending] = useState(false)
  const [projectDirty, setProjectDirty] = useState(false)
  // Protect the draft even when the next keystroke immediately switches projects.
  React.useLayoutEffect(() => onDraftChange(actionDirty || projectDirty), [actionDirty, projectDirty, onDraftChange])

  const { data: actions, isPending, isError, refetch } = useQuery({
    queryKey: ['projectActions', projectId],
    queryFn: () => projectApi.apiV1ProjectsProjectIdActionsGet({ projectId, includeLinked: true }),
  })

  return (
    <div>
      <div className="card">
        <header>
          <span style={{ fontSize: '0.875rem', color: '#525252' }}>Project Details</span>
          <h2 style={{ margin: '0.5rem 0' }}>{project.name}</h2>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', fontSize: '0.875rem' }}>
            <span data-testid="project-id"><strong>ID:</strong> {project.id}</span>
            <span><strong>Status:</strong> {project.status}</span>
          </div>
        </header>
        {project.description && <p style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{project.description}</p>}
        <ProjectEditor project={project} onDraftChange={setProjectDirty} />
      </div>

      <ProjectTracking key={projectId} projectId={projectId} />

      <div style={{ margin: '2rem 0' }}>
        <h3>Actions</h3>
        {isPending ? (
          <p role="status">Loading actions...</p>
        ) : isError ? (
          <div>
            <p role="alert" className="error-message">Unable to load actions.</p>
            <button type="button" onClick={() => refetch()}>Retry loading actions</button>
          </div>
        ) : actions.length > 0 ? (
          <ul aria-label="Actions list">
            {actions.map((action: ActionDTO) => (
              <li key={action.id} data-testid={`action-${action.id}`} className="card" style={{ borderLeft: '4px solid #0f62fe' }}>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', alignItems: 'flex-start' }}>
                  <div style={{ flex: '1 1 14rem' }}>
                    <h4 style={{ margin: 0 }}>{action.title}</h4>
                    <p style={{ margin: '0.5rem 0', fontSize: '0.875rem', color: '#525252' }}>
                      Status: <strong>{action.state}</strong> | ID: {action.id}
                    </p>
                  </div>
                  <button
                    className="ghost"
                    aria-label={`Edit ${action.title}`}
                    disabled={actionPending}
                    onClick={() => {
                      if (actionDirty && editingAction?.id !== action.id &&
                        !window.confirm('Discard the unsaved action draft and edit another action?')) return
                      setLinkConfirmed(false)
                      if (editingAction === action) focusEditHeading()
                      else setEditingAction(action)
                    }}
                  >
                    Edit
                  </button>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <p>No actions yet for this project.</p>
        )}
      </div>

      <section className="card" id="action-form-section" aria-labelledby="form-heading">
        <h3 id="form-heading" ref={formHeadingRef} tabIndex={-1}>
          {editingAction ? 'Edit Action' : 'Create New Action'}
        </h3>
        <div role="status">{linkConfirmed ? 'Action linked to the selected project.' : ''}</div>
        <ActionForm
          key={editingAction?.id ?? 'create'}
          projectId={projectId}
          action={editingAction}
          onDraftChange={handleActionDraft}
          onPendingChange={setActionPending}
          targetAvailable={!editingAction || !!actions?.some(item => item.id === editingAction.id)}
          onSuccess={operation => {
            setLinkConfirmed(operation === 'link')
            setEditingAction(null)
            return queryClient.invalidateQueries({ queryKey: ['projectActions'] })
          }}
          onCancel={() => setEditingAction(null)}
        />
      </section>
    </div>
  )
}
