import { useLayoutEffect, useRef, useState } from 'react'
import type { TrackingPlan, TrackingSnapshot, TrackingStory } from '../generated'
import { useTracking } from './useTracking'
import './tracking.css'

const list = (items?: string[]) => items?.join(', ') || 'None recorded'
const validated = (story: TrackingStory) => ['GO', 'GO_WITH_RESERVATIONS'].includes(story.verdict ?? '')
const finished = (story: TrackingStory) => !!story.plan.tasks?.length &&
  story.plan.tasks.length === story.completed.length

function verdictLabel(verdict?: string) {
  if (verdict === 'GO_WITH_RESERVATIONS') return 'GO with reservations'
  if (verdict === 'NO_GO') return 'NO GO'
  return verdict ?? 'Unknown'
}

function verdictSummary(story: TrackingStory) {
  return story.cycleVerdict
    ? 'Cycle verdict · ' + verdictLabel(story.cycleVerdict) + ' (revision unconfirmed)'
    : 'Candidate verdict · ' + verdictLabel(story.verdict)
}

function blocked(story: TrackingStory, stories: TrackingStory[]) {
  return story.plan.dependencies.filter(id => !stories.some(s => s.plan.id === id && s.integrated))
}

function decision(story: TrackingStory, dependencies: string[]) {
  if (story.integrated) return 'Integrated'
  if (story.plan.deferred) return 'Review deferral'
  if (dependencies.length) return 'Resolve dependencies'
  if (story.checks === 'FAILED' || story.verdict === 'NO_GO') return 'Review failed checks'
  if (story.checks === 'PENDING') return 'Await checks'
  if (story.cycleVerdict) return 'Verify candidate revision'
  if (story.integrated == null && validated(story)) return 'Verify integration'
  if (validated(story)) return 'Review integration'
  if (finished(story)) return 'Await validation'
  return story.plan.tasks?.length ? 'Complete tasks' : 'Plan tasks'
}

function change(plan: TrackingPlan, original?: TrackingPlan) {
  if (!original) return 'Added'
  if (plan.deferred && !original.deferred) return 'Deferred'
  const wave = (p: TrackingPlan) => Number(p.milestones.find(m => m.startsWith('Wave '))?.slice(5))
  const target = (p: TrackingPlan) => p.milestones.find(m => /^\d{4}-/.test(m))
  if (wave(plan) > wave(original) || (target(original) && (target(plan) ?? '') > target(original)!)) return 'Deferred'
  return JSON.stringify(plan) === JSON.stringify(original) ? 'Unchanged' : 'Changed'
}

function Plan({ plan, label }: { plan: TrackingPlan, label: string }) {
  return <p><strong>{label}</strong> · {plan.criteria.length || 'Unknown'} criteria
    <br />Milestones · {list(plan.milestones)}
    <br />Dependencies · {list(plan.dependencies)}
    <br />Tasks · {plan.tasks ? list(plan.tasks) : 'Unknown'}</p>
}

function criteriaDelta(from: TrackingPlan, to: TrackingPlan) {
  const available = [...from.criteria]
  const positions: string[] = []
  to.criteria.forEach((fingerprint, index) => {
    const found = available.indexOf(fingerprint)
    if (found < 0) positions.push('C' + (index + 1))
    else available.splice(found, 1)
  })
  return positions.join(', ') || 'None'
}

function Details({ story, baseline, dependencies, now, offline }: {
  story: TrackingStory, baseline?: TrackingPlan, dependencies: string[], now: number, offline: boolean
}) {
  const { plan, revision, attempt, cycle, expiresAt, preview, receipts, audit } = story
  const expired = expiresAt !== undefined && expiresAt <= now
  const evidence = 'evidence-' + plan.id
  return <div className="tracking-details">
    <h4>Story #{plan.id}</h4>
    <p>Cycle {cycle ?? 'unknown'} · Attempt {attempt ?? 'unknown'}
      <br />Plan base · {story.baseRevision ?? 'Unknown'}
      <br />Candidate revision · {revision ?? 'Unknown'}
      <br />Integration evidence revision · {story.integrationRevision ?? 'Unknown'}</p>
    {preview && expiresAt && !expired && !offline
      ? <a href={preview} rel="noreferrer" onClick={event => {
        if (Date.now() >= expiresAt) event.preventDefault()
      }}>Open test for attempt {attempt}</a>
      : <p>{expired ? 'Test expired' : 'Test unavailable'}</p>}
    <p>Completed tasks · {story.completed.length}/{plan.tasks?.length ?? '?'} · {list(story.completed)}
      <br />Checks · {story.checks ?? 'Unknown'}
      <br />{verdictSummary(story)}
      {story.cycleVerdict && <><br />Candidate verdict · Unknown</>}
      <br />Delivery · {story.integrated == null ? 'Unknown' : story.integrated ? 'Integrated' : 'No integration recorded'}
      <br />Blocking or unverified dependencies · {list(dependencies)}
      <br /><strong>Next · {decision(story, dependencies)}</strong></p>
    <a href={'#' + evidence}>View evidence for #{plan.id}</a>
    {baseline && <Plan label="Baseline" plan={baseline} />}
    <Plan label="Current plan" plan={plan} />
    {baseline && <p>Added in current plan · {criteriaDelta(baseline, plan)}
      <br />Removed from baseline · {criteriaDelta(plan, baseline)}
      <br />Criteria are numbered in each plan. An edit counts as a removal and an addition.</p>}
    <div id={evidence} tabIndex={-1}>
      <strong>Evidence</strong>
      <p>Cycle receipts · {list(receipts)}<br />Audit · {audit ?? 'Unavailable'}</p>
      {story.evidence.length > 0 ? story.evidence.map(proof => <details key={proof.name}>
        <summary>View {proof.name} evidence</summary>
        {proof.name === 'plan' && <p>Planned tasks · {list(plan.tasks)}</p>}
        {proof.name === 'result' && <p>{verdictSummary(story)}</p>}
        {proof.name === 'audit' && <p>Audit reference · {audit ?? 'Unavailable'}</p>}
        {proof.mentions?.length ? <p>Tools mentioned · {list(proof.mentions)}</p> : null}
        <p>SHA-256 · <code>{proof.digest}</code></p>
      </details>) : <p>No evidence recorded.</p>}
    </div>
  </div>
}

function Dashboard({ snapshot, offline, now }: { snapshot: TrackingSnapshot, offline: boolean, now: number }) {
  const [selected, select] = useState('')
  const { stories, baseline } = snapshot
  const removed = baseline.filter(plan => !stories.some(s => s.plan.id === plan.id))
  const count = (test: (story: TrackingStory) => boolean) => stories.filter(test).length + '/' + stories.length
  const active = stories.find(s => s.plan.id === selected)
  const progress = 'Finished ' + count(finished) + ' · Validated ' + count(validated) +
    ' · Integrated ' + count(s => !!s.integrated) + ' · Blocked ' + count(s => !s.integrated && (s.verdict === 'NO_GO' || s.checks === 'FAILED' || !!blocked(s, stories).length))
    + ' · Integration unknown ' + count(s => s.integrated == null)
  return <>
    <p>Baseline · {new Date(snapshot.baselineAt!).toLocaleString()} · {baseline.length} stories</p>
    <p aria-live="polite" aria-atomic="true">{progress}
      {active && <span> · #{selected} · Attempt {active.attempt ?? 'unknown'} · {verdictSummary(active)} · {decision(active, blocked(active, stories))}</span>}
    </p>
    {stories.length === 0 && <p>No current stories.</p>}
    {stories.map(story => {
      const { id } = story.plan
      const original = baseline.find(p => p.id === id)
      const dependencies = blocked(story, stories)
      return <div key={id}>
        <button type="button" className="tracking-row" aria-expanded={selected === id}
          onClick={() => select(selected === id ? '' : id)}>
          <strong>#{id} · {change(story.plan, original)}</strong>
          <span>{story.completed.length}/{story.plan.tasks?.length ?? '?'} tasks · {decision(story, dependencies)}</span>
        </button>
        {selected === id && <Details story={story} baseline={original} dependencies={dependencies}
          now={now} offline={offline} />}
      </div>
    })}
    {removed.map(plan => <Plan key={plan.id} label={'Removed #' + plan.id} plan={plan} />)}
  </>
}

function LiveTracking({ projectId }: { projectId: string }) {
  const { snapshot, message, now } = useTracking(projectId)
  const stale = !!snapshot?.collectedAt && now - snapshot.collectedAt >= 15000
  const lastFocus = useRef<HTMLElement | null>(null)
  const title = useRef<HTMLParagraphElement>(null)
  useLayoutEffect(() => {
    if (lastFocus.current && !lastFocus.current.isConnected && document.activeElement === document.body) {
      title.current?.focus()
    }
  })
  return <div onFocus={event => { lastFocus.current = event.target }}>
    <p ref={title} tabIndex={-1} aria-live="polite" aria-atomic="true">
      {message ?? (snapshot ? 'Connected.' : 'Loading tracking…')} {stale && 'Stale data.'}
    </p>
    {snapshot && <>
      <p>Local plans, receipts, audits and Git/CI · Refresh every 5 s
        <br />Last sync · {new Date(snapshot.collectedAt!).toLocaleString()}</p>
      <Dashboard snapshot={snapshot} now={now} offline={stale || !!message} />
    </>}
  </div>
}

export function ProjectTracking({ projectId }: { projectId: string }) {
  const [open, setOpen] = useState(false)
  return <section className="card tracking" aria-label="Story tracking">
    <h3><button type="button" className="secondary" aria-expanded={open}
      onClick={() => setOpen(!open)}>Story tracking</button></h3>
    {open && <LiveTracking key={projectId} projectId={projectId} />}
  </section>
}
