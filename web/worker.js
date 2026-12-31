export default {
  fetch(request) {
    if (request.method !== 'GET' && request.method !== 'HEAD') return new Response('Not allowed', {status: 405})
    const url = new URL(request.url)
    if (url.protocol === 'http:') return Response.redirect(url.href.replace('http:', 'https:'), 301)
    const file = Object.hasOwn(FILES, url.pathname) ? FILES[url.pathname] : url.pathname === '/' ? FILES['/index.html'] : url.pathname === '/guide' || url.pathname === '/guide/' ? FILES['/guide.html'] : null
    if (!file) return new Response('Page not found', {status: 404})
    const [body, type, etag] = file, size = body.byteLength
    const headers = {'content-type': type, etag, 'cache-control': type.startsWith('text/html') ? 'no-cache, no-transform' : 'public, max-age=300',
      'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin', 'x-frame-options': 'SAMEORIGIN'}
    if (type === 'video/mp4') headers['accept-ranges'] = 'bytes'
    if (request.headers.get('if-none-match')?.replace('W/', '') === etag) return new Response(null, {status: 304, headers})
    const send = (data, status) => new Response(request.method === 'HEAD' ? null : data, {status, headers})
    // Safari plays video only if it can ask for a part of the file
    const part = type === 'video/mp4' && /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('range') || '')
    if (part && (part[1] || part[2])) {
      const start = part[1] ? +part[1] : Math.max(0, size - part[2]), end = part[1] && part[2] ? Math.min(+part[2], size - 1) : size - 1
      if (start > end) return new Response(null, {status: 416, headers: {'content-range': `bytes */${size}`}})
      headers['content-range'] = `bytes ${start}-${end}/${size}`
      return send(body.slice(start, end + 1), 206)
    }
    return send(body, 200)
  }
}
