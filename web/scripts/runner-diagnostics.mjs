// Read only the new diagnostics for a single cold load on a dedicated runner.
export function runnerDiagnostics(previous, current) {
  if (!current.startsWith(previous)) throw new Error('Runner log rotated during the probe')
  const delta = current.slice(previous.length)
  const loads = [...delta.matchAll(/offloaded (\d+)\/(\d+) layers to GPU/gi)]
  if (loads.length !== 1 || Number(loads[0][2]) === 0) throw new Error('No unique layer offload measurement')
  const gpuLayers = Number(loads[0][1])
  const totalLayers = Number(loads[0][2])
  const buffers = [...delta.matchAll(/\b(CPU(?:_Mapped)?|CUDA\d+|Vulkan\d+|Metal)\s+model buffer size\s*=\s*([\d.]+)\s*MiB/gi)]
  const modelBuffersMiB = { cpu: 0, gpu: 0 }
  for (const [, device, size] of buffers) {
    modelBuffersMiB[/^cpu/i.test(device) ? 'cpu' : 'gpu'] += Number(size)
  }
  if (gpuLayers > totalLayers || !(modelBuffersMiB[gpuLayers ? 'gpu' : 'cpu'] > 0)) {
    throw new Error('No matching model memory measurement')
  }
  return { backend: gpuLayers ? 'GPU' : 'CPU', gpuLayers, totalLayers, modelBuffersMiB }
}
