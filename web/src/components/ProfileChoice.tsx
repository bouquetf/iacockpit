import { useId } from 'react'
import { useQuery } from '@tanstack/react-query'
import { projectApi } from '../api'
import type { ProjectProfile } from '@/generated'

export function ProfileDetails({ profile }: { profile: ProjectProfile }) {
  const definition = profile.manifest
  return <div style={{ overflowWrap: 'anywhere' }}>
    <strong>{definition?.name}</strong> &middot; <code>{profile.revision}</code>
    <p>Steps: {definition?.steps?.join(' > ')}. Review: {definition?.review}. Publication requires human approval.</p>
    <ul>
      {[definition?.proposer, definition?.verifier].map(agent => agent && <li key={agent.id}>
        {agent.capability}: <strong>{agent.id}</strong> ({agent.input} &rarr; {agent.output}).
        {' '}Skill: {agent.skill}. Resource: {agent.resource}. Model: {agent.model}. Harness: {agent.harness}.
      </li>)}
    </ul>
  </div>
}

interface Props {
  projectId?: string
  current?: ProjectProfile
  revision?: string
  disabled: boolean
  onChange: (revision?: string) => void
}

export function ProfileChoice({ projectId, current, revision, disabled, onChange }: Props) {
  const id = useId()
  const { data, isError } = useQuery({
    queryKey: ['profiles', projectId],
    queryFn: () => projectApi.apiV1ProjectsProfilesGet({ projectId }),
    retry: false,
  })
  const choices = data?.profiles?.filter(profile => profile.revision !== current?.revision) ?? []
  const selected = choices.find(profile => profile.revision === revision)
  if (!choices.length && !revision && !data?.rejected && !isError) return null
  return <div style={{ minWidth: 0, overflowWrap: 'anywhere' }}>
    <label htmlFor={id}>Workflow profile</label>
    <select id={id} style={{ maxWidth: '100%' }} disabled={disabled}
      value={revision ?? ''} onChange={event => onChange(event.target.value || undefined)}>
      <option value="">{current ? 'Keep current revision' : 'No profile'}</option>
      {revision && !selected && <option value={revision}>Unavailable revision</option>}
      {choices.map(profile => <option key={profile.revision} value={profile.revision}>
        {profile.manifest?.name} &middot; {profile.revision?.slice(0, 12)}
      </option>)}
    </select>
    {(data?.rejected || isError) && <p role="status">Some profiles are invalid or unavailable.</p>}
    <div aria-live="polite">
      {selected && <ProfileDetails profile={selected} />}
      {revision && !selected && <p>Choose an available profile before saving.</p>}
    </div>
  </div>
}
