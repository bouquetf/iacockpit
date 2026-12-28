import { ProfileChoice } from './ProfileChoice'
import React, { useRef, useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { projectApi, generateIdempotencyKey } from '../api'
import { ProjectDTO } from '@/generated'

interface ProjectListProps {
  onSelectProject: (id: string) => void
  selectedProjectId: string | null
}

export const ProjectList: React.FC<ProjectListProps> = ({ onSelectProject, selectedProjectId }) => {
  const queryClient = useQueryClient()
  const [newProjectName, setNewProjectName] = useState('')
  const [profileRevision, setProfileRevision] = useState<string>()
  const hasName = newProjectName.trim().length > 0
  const showNameError = newProjectName.length > 0 && !hasName
  const nameInput = useRef<HTMLInputElement>(null)
  const submit = useRef<HTMLButtonElement>(null)
  const restoreFocus = useRef(false)
  const lastCreation = useRef<{ command: string, key: string }>()
  const [error, setError] = useState<string | null>(null)

  const { data: projects, isLoading, isError, refetch } = useQuery({
    queryKey: ['projects'],
    queryFn: () => projectApi.apiV1ProjectsGet(),
  })

  const createProjectMutation = useMutation({
    mutationFn: (name: string) => {
      const projectCreateRequest = profileRevision ? { name, profileRevision } : { name }
      const command = JSON.stringify(projectCreateRequest)
      if (lastCreation.current?.command !== command) {
        lastCreation.current = { command, key: generateIdempotencyKey() }
      }
      return projectApi.apiV1ProjectsPost({
        idempotencyKey: lastCreation.current.key,
        projectCreateRequest,
      })
    },
    onSuccess: () => {
      lastCreation.current = undefined
      setNewProjectName('')
      setProfileRevision(undefined)
      setError(null)
      return queryClient.invalidateQueries({ queryKey: ['projects'] })
    },
    onError: (err) => {
      if (profileRevision) {
        setError('Could not create project. Check the name and choose an available profile.')
        return
      }
      setError('Failed to create project. Please check if the name is unique and try again. ' + (err.message || ''))
    },
    onSettled: () => {
      restoreFocus.current = true
    },
  })

  React.useLayoutEffect(() => {
    if (!restoreFocus.current || createProjectMutation.isPending) return
    restoreFocus.current = false
    const target = createProjectMutation.isSuccess ? nameInput.current : submit.current
    if (document.activeElement === document.body) target?.focus()
  })

  if (isLoading) return <div aria-live="polite">Loading projects...</div>

  return (
    <div className="card">
      <h2>Projects</h2>
      {error && (
        <div role="alert" className="error-message">
          {error}
        </div>
      )}
      <nav aria-label="Project list">
        {isError ? (
          <div>
            <p role="alert" className="error-message">Unable to load projects.</p>
            <button type="button" onClick={() => refetch()}>Retry loading projects</button>
          </div>
        ) : <ul>
          {projects?.map((project: ProjectDTO) => (
            <li key={project.id}>
              <button
                className={`project-item ${selectedProjectId === project.id ? 'active' : ''}`}
                onClick={() => project.id && onSelectProject(project.id)}
                aria-current={selectedProjectId === project.id ? 'page' : undefined}
              >
                {project.name?.trim() ? project.name : project.id}
              </button>
            </li>
          ))}
          {projects?.length === 0 && <li>No projects found.</li>}
        </ul>}
      </nav>
      <div style={{ marginTop: '2rem' }}>
        <h3>Create New Project</h3>
        <form
          onSubmit={(e) => {
            e.preventDefault()
            if (hasName && !createProjectMutation.isPending) createProjectMutation.mutate(newProjectName)
          }}
        >
          <div style={{ marginBottom: '1rem' }}>
            <label htmlFor="new-project-name">Project Name</label>
            <input
              ref={nameInput}
              id="new-project-name"
              disabled={createProjectMutation.isPending}
              value={newProjectName}
              onChange={(e) => setNewProjectName(e.target.value)}
              placeholder="e.g. My New Initiative"
              required
              aria-required="true"
              aria-invalid={showNameError}
              aria-describedby={showNameError ? 'new-project-name-error' : undefined}
            />
            {showNameError && <div id="new-project-name-error" role="alert">Enter a non-blank project name.</div>}
          </div>
          <ProfileChoice revision={profileRevision} onChange={setProfileRevision} disabled={createProjectMutation.isPending} />
          <button
            ref={submit}
            type="submit"
            disabled={createProjectMutation.isPending || !hasName}
            style={{ width: '100%' }}
          >
            {createProjectMutation.isPending ? 'Creating...' : 'Create Project'}
          </button>
        </form>
      </div>
    </div>
  )
}
