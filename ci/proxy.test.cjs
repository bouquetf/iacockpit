const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const http = require('node:http')
const { once } = require('node:events')
const { test } = require('node:test')
const { runInNewContext } = require('node:vm')

const host = '127.0.0.1:18028'
const origin = 'http://' + host

// Run the Docker entry point with both sockets redirected to ephemeral loopback ports.
async function fixture(t, handler) {
  const app = http.createServer(handler).listen(0, '127.0.0.1')
  t.after(() => app.close())
  await once(app, 'listening')
  const proxy = http.createServer()
  t.after(() => proxy.close())
  const transport = {
    createServer(listener) {
      proxy.on('request', listener)
      return { listen: () => proxy.listen(0, '127.0.0.1') }
    },
    request(options, listener) {
      return http.request({ ...options, hostname: '127.0.0.1', port: app.address().port }, listener)
    },
  }
  runInNewContext(readFileSync(require.resolve('./test_proxy.cjs'), 'utf8'), {
    require: () => transport, process: { argv: ['node', '18028'] }, URL,
  })
  await once(proxy, 'listening')
  return async (headers, method = 'POST') => {
    const request = http.request({ hostname: '127.0.0.1', port: proxy.address().port, method, headers })
    request.end()
    const [response] = await once(request, 'response')
    response.resume()
    return response
  }
}

test('only the validated TEST authority reaches the application', async t => {
  const send = await fixture(t, (request, response) => {
    response.writeHead(201, { location: 'http://' + request.headers.host + '/api/v1/projects/1' }).end()
  })
  const response = await send({ host, origin, 'x-forwarded-host': 'elsewhere.invalid' })
  assert.equal(response.statusCode, 201)
  assert.equal(response.headers.location, origin + '/api/v1/projects/1')
})

test('reject invalid hosts and origins before forwarding', async t => {
  let count = 0
  const send = await fixture(t, (_, response) => { count++; response.end() })
  for (const method of ['GET', 'POST']) {
    for (const headers of [{ host: 'elsewhere.invalid', origin }, { host, origin: 'null' },
      { host, origin: 'http://127.0.0.1:18029' }, { host, origin: '' }]) {
      assert.equal((await send(headers, method)).statusCode, 403)
    }
  }
  assert.equal((await send({ host })).statusCode, 403)
  assert.equal(count, 0)
})

test('never publish an external or ambiguous Location', async t => {
  let location
  const send = await fixture(t, (_, response) => response.writeHead(201, { location }).end())
  for (location of ['http://app:8080/path', origin + '@elsewhere.invalid', '//elsewhere.invalid',
    'https://elsewhere.invalid', 'http://[']) {
    assert.equal((await send({ host, origin })).headers.location, undefined)
  }
})
