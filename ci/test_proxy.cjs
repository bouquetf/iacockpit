// The only published container. No application code runs on its front network.
const http = require('node:http')
const host = '127.0.0.1:' + process.argv[1]
const origin = 'http://' + host
const server = http.createServer((request, response) => {
  const headers = request.headers
  if (headers.host !== host || request.headersDistinct.host.length !== 1 || !request.url.startsWith('/') ||
      (headers.origin !== undefined && headers.origin !== origin) ||
      (!['GET', 'HEAD'].includes(request.method) && headers.origin !== origin)) {
    response.writeHead(403).end()
    return
  }
  const forwarded = { host }
  for (const key of ['content-type', 'if-match', 'idempotency-key', 'accept']) {
    if (headers[key]) forwarded[key] = headers[key]
  }
  const upstream = http.request({
    hostname: 'app', port: 8080, method: request.method, path: request.url, headers: forwarded,
    timeout: 10000,
  }, reply => {
    const output = {
      'cache-control': 'no-store',
      'referrer-policy': 'no-referrer',
      'x-content-type-options': 'nosniff',
      'content-security-policy': "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'",
    }
    for (const key of ['content-type', 'etag']) {
      if (reply.headers[key]) output[key] = reply.headers[key]
    }
    if (reply.statusCode === 201 && reply.headersDistinct.location?.length === 1) {
      const location = URL.parse(reply.headers.location, origin)
      if (location?.origin === origin && !location.username && !location.password && location.protocol === 'http:') {
        output.location = location.href
      }
    }
    response.writeHead(reply.statusCode, output)
    reply.on('error', () => response.destroy())
    reply.pipe(response)
  })
  upstream.on('timeout', () => upstream.destroy())
  upstream.on('error', () => {
    if (!response.headersSent) response.writeHead(502)
    response.end()
  })
  request.pipe(upstream)
})
server.listen(8080, '0.0.0.0')
