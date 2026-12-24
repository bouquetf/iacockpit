import process from 'node:process'
import { Buffer } from 'node:buffer'
import { hash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { lstatSync, mkdtempSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const expected = '/tmp/src/web/src/generated'

export function inventory(directory) {
  const entries = new Map()
  function visit(relative) {
    const path = join(directory, relative)
    const stat = lstatSync(path)
    if (stat.isDirectory()) {
      entries.set(relative, 'directory')
      for (const child of readdirSync(path).sort()) visit(join(relative, child))
    } else if (stat.isFile() && stat.nlink === 1) {
      entries.set(relative, hash('sha256', readFileSync(path)))
    } else {
      throw new Error('Unsupported client entry')
    }
  }
  visit('')
  if (entries.size < 2) throw new Error('Empty client')
  return entries
}

function digest(tree) {
  return hash('sha256', JSON.stringify([...tree]))
}

function compare(left, right) {
  const differences = []
  for (const path of new Set([...left.keys(), ...right.keys()])) {
    if (left.get(path) !== right.get(path)) {
      const change = !left.has(path) ? 'added' : !right.has(path) ? 'removed' : 'modified'
      differences.push(change + ' ' + JSON.stringify(path))
    }
  }
  if (differences.length) throw new Error('Client drift: ' + differences.slice(0, 20).join(', '))
}

async function request(path) {
  const response = await fetch('http://127.0.0.1:8080' + path, {
    redirect: 'error', signal: AbortSignal.timeout(10000),
  })
  if (!response.ok) throw new Error('HTTP ' + response.status)
  return response
}

async function verifyWeb() {
  const bundle = inventory('web/dist')
  async function check(path, type) {
    const response = await request(path)
    if (!type.test(response.headers.get('content-type') ?? '')) {
      throw new Error('Web content type mismatch: ' + path)
    }
    const bytes = Buffer.from(await response.arrayBuffer())
    const file = path === '/' ? 'index.html' : join(path.slice(1))
    if (!bytes.length || hash('sha256', bytes) !== bundle.get(file)) {
      throw new Error('Web content mismatch: ' + path)
    }
    return bytes
  }
  const html = (await check('/', /^text\/html(?:;|$)/i)).toString()
  if (!html.includes('id="root"')) throw new Error('Missing web root')
  const scripts = [...html.matchAll(/<script\b[^>]*\bsrc="(\/assets\/[\w.-]+\.js)"/g)]
  const styles = [...html.matchAll(/<link\b[^>]*\bhref="(\/assets\/[\w.-]+\.css)"/g)]
  if (!scripts.length || !styles.length) throw new Error('Missing web entry points')
  for (const [, path] of scripts) await check(path, /^(text|application)\/javascript(?:;|$)/i)
  for (const [, path] of styles) await check(path, /^text\/css(?:;|$)/i)
  console.log('Matching web package: index.html and assets:', scripts.length + styles.length)
}

async function generate(snapshot) {
  const original = inventory(expected)
  if (digest(original) !== snapshot) throw new Error('Client changed during build')
  const { normalizeClient, prepareSchema } = await import(join('/opt', 'normalize-client.mjs'))
  const temporary = mkdtempSync('/tmp/contract-')
  const schema = join(temporary, 'schema.json')
  const output = join(temporary, 'generated')
  const response = await request('/q/openapi?format=json')
  writeFileSync(schema, prepareSchema(await response.text()))
  execFileSync('java', ['-jar', '/opt/generator.jar', 'generate', '-i', schema, '-g',
    'typescript-fetch', '-o', output, '--additional-properties=typescriptThreePlus=true'],
    { cwd: temporary, stdio: 'inherit', timeout: 90000 })
  await normalizeClient(output)
  const generated = inventory(output)
  compare(original, generated)
  if (digest(generated) !== snapshot) throw new Error('Unexpected generated client')
  console.log('Matching client entries:', generated.size)
}

const [, , mode, first, second] = process.argv
switch (mode) {
  case 'snapshot':
    console.log(digest(inventory(expected)))
    break
  case 'compare':
    compare(inventory(first), inventory(second))
    break
  case 'generate':
    await generate(first)
    break
  case 'ui':
    await verifyWeb()
    break
  case 'ready':
    if ((await (await request('/q/health/ready')).json()).status !== 'UP') process.exit(1)
    break
  default:
    throw new Error('Unknown contract operation')
}
