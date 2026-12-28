import { useEffect, useState } from 'react'
import { projectApi } from '../api'
import type { TrackingSnapshot } from '../generated'

type State = { snapshot?: TrackingSnapshot, message?: string, now: number }

export function useTracking(projectId: string) {
  const [state, setState] = useState<State>(() => ({ now: Date.now() }))
  useEffect(() => {
    let request: AbortController | undefined
    async function sync() {
      request?.abort()
      const controller = new AbortController()
      request = controller
      try {
        const snapshot = await projectApi.apiV1ProjectsProjectIdTrackingGet({ projectId },
          { signal: controller.signal, cache: 'no-store' })
        if (controller.signal.aborted) return
        const now = Date.now()
        if (snapshot.projectId !== projectId || !snapshot.collectedAt || !snapshot.baselineAt) {
          setState({ now, message: 'Tracking unavailable.' })
          return
        }
        setState(previous => (previous.snapshot?.collectedAt ?? 0) > snapshot.collectedAt!
          ? previous : { snapshot, now })
      } catch (error) {
        if (controller.signal.aborted) return
        const now = Date.now()
        const status = (error as { response?: Response })?.response?.status
        if (status === 401 || status === 403 || status === 404) {
          setState({ now, message: 'Tracking unavailable.' })
        } else {
          setState(previous => ({ ...previous, now, message: 'Connection lost. Retrying.' }))
        }
      }
    }
    void sync()
    const poll = window.setInterval(sync, 5000)
    return () => {
      request?.abort()
      window.clearInterval(poll)
    }
  }, [projectId])

  // Expire links and source freshness even while a request is stalled.
  useEffect(() => {
    const { snapshot, now } = state
    if (!snapshot?.collectedAt) return
    const deadlines = [snapshot.collectedAt + 15000, ...snapshot.stories.map(s => s.expiresAt ?? 0)]
    const next = Math.min(...deadlines.filter(time => time > now))
    if (!Number.isFinite(next)) return
    const timer = window.setTimeout(() => {
      const current = Date.now()
      setState(previous => ({ ...previous, now: current }))
    }, Math.min(next - Date.now(), 2147483647))
    return () => window.clearTimeout(timer)
  }, [state])
  return state
}
