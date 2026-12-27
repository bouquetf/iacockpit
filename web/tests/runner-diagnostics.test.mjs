import { expect, test } from 'vitest'
import { runnerDiagnostics } from '../scripts/runner-diagnostics.mjs'

test('attributes only model buffers logged during this load', () => {
  const prior = 'offloaded 0/24 layers to GPU\nCPU model buffer size = 100 MiB\n'
  const load = 'offloaded 22/24 layers to GPU\nCUDA0 model buffer size = 64.75 MiB\nCPU_Mapped model buffer size = 9 MiB'
  expect(runnerDiagnostics(prior, prior + load)).toEqual({
    backend: 'GPU', gpuLayers: 22, totalLayers: 24, modelBuffersMiB: { cpu: 9, gpu: 64.75 },
  })
  expect(runnerDiagnostics('', prior).backend).toBe('CPU')
  expect(() => runnerDiagnostics(prior, load)).toThrow()
  expect(() => runnerDiagnostics('', prior + load)).toThrow()
  expect(() => runnerDiagnostics('', 'CUDA available')).toThrow()
  expect(() => runnerDiagnostics('', 'offloaded 24/24 layers to GPU')).toThrow()
})
