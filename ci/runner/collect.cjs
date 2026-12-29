// Read bounded regular files inside the runner. The broker treats every byte as untrusted.
const fs = require('node:fs')
const { execFileSync } = require('node:child_process')
const { resolve } = require('node:path').posix
const stage = process.argv[1]
const root = '/tmp/src'
let remaining = 8 * 1024 * 1024
let incomplete = false
const documents = []

function read(path) {
  if (fs.realpathSync(path) !== path) throw Error()
  const fd = fs.openSync(path, fs.constants.O_NOFOLLOW | fs.constants.O_NONBLOCK)
  try {
    const stat = fs.fstatSync(fd)
    if (!stat.isFile() || stat.nlink !== 1 || stat.size > remaining) throw Error()
    remaining -= stat.size
    const bytes = Buffer.alloc(stat.size)
    if (fs.readSync(fd, bytes) !== bytes.length) throw Error()
    return bytes.toString('utf8')
  } finally {
    fs.closeSync(fd)
  }
}

function collect(module, path) {
  try {
    if (documents.length >= 512) throw Error()
    documents.push([module, read(path)])
  } catch {
    incomplete = true
  }
}

function java() {
  for (const module of ['', ...fs.readdirSync(root).filter(name => /^[\w-]+$/.test(name))]) {
    const path = resolve(root, module, 'build/test-results/test')
    if (!fs.existsSync(path)) continue
    if (fs.realpathSync(path) !== path) {
      incomplete = true
      continue
    }
    for (const file of fs.readdirSync(path)) {
      if (/^TEST-.*\.xml$/.test(file)) collect(':' + module, resolve(path, file))
    }
  }
  const stat = fs.lstatSync('/tmp/java.exec')
  if (!stat.isFile() || stat.nlink !== 1 || stat.size > 8388608) throw Error()
  return execFileSync('java', ['-Xmx96m', '-cp', '/opt/coverage:/opt/coverage/core.jar', 'Coverage'],
    { cwd: root, timeout: 5000, maxBuffer: 128, stdio: ['ignore', 'pipe', 'ignore'] })
    .toString().trim().split(' ').map(Number)
}

function web() {
  collect('web', '/tmp/web-junit.xml')
  const functions = new Map()
  remaining = 96 * 1024 * 1024
  for (const file of fs.readdirSync('/tmp/web-v8')) {
    if (!/^coverage-.*\.json$/.test(file)) continue
    for (const script of JSON.parse(read(resolve('/tmp/web-v8', file))).result) {
      const url = script.url.replace(/^file:\/\//, '').split('?')[0]
      if (!url.startsWith('/tmp/src/web/src/')) continue
      for (const fn of script.functions.slice(1)) {
        const { startOffset, endOffset, count } = fn.ranges[0]
        const id = [url, startOffset, endOffset].join(':')
        functions.set(id, functions.get(id) || count > 0)
      }
    }
  }
  return [[...functions.values()].filter(Boolean).length, functions.size]
}

let coverage = null
try {
  coverage = stage === 'web' ? web() : java()
} catch {
  // A missing coverage measurement does not invalidate test reports.
}
process.stdout.write(JSON.stringify({ documents, incomplete, coverage }))
