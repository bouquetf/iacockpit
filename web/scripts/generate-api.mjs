import { spawnSync } from 'node:child_process'
import { cp, mkdtemp, rm, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defaultOrigin, normalizeClient, prepareSchema } from './normalize-client.mjs'

const webDirectory = path.resolve(fileURLToPath(new URL('..', import.meta.url)))
const specUrl = process.env.OPENAPI_URL ?? `${defaultOrigin}/q/openapi?format=json`
const temporaryDirectory = await mkdtemp(path.join(webDirectory, '.openapi-temp-'))
const specPath = path.join(temporaryDirectory, 'openapi.json')
const output = path.join(temporaryDirectory, 'generated')

try {
  const response = await fetch(specUrl)
  if (!response.ok) {
    throw new Error(`OpenAPI endpoint returned HTTP ${response.status}: ${specUrl}`)
  }

  await writeFile(specPath, prepareSchema(await response.text()), 'utf8')

  const generator = fileURLToPath(import.meta.resolve('@openapitools/openapi-generator-cli/main.js'))
  const result = spawnSync(
    process.execPath,
    [
      generator,
      'generate',
      '-i',
      specPath,
      '-g',
      'typescript-fetch',
      '-o',
      output,
      '--additional-properties=typescriptThreePlus=true',
    ],
    { cwd: webDirectory, stdio: 'inherit' },
  )

  if (result.error) throw result.error
  if (result.status !== 0) process.exitCode = result.status ?? 1
  else {
    await normalizeClient(output)
    await cp(output, path.join(webDirectory, 'src', 'generated'), { recursive: true })
  }
} finally {
  await rm(temporaryDirectory, { recursive: true, force: true })
}
