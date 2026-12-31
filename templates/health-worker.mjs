export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/oracle-health') return env.ASSETS.fetch(request);
    const headers = {'Cache-Control': 'no-store', 'Content-Type': 'text/plain; charset=utf-8'};
    if (request.method !== 'GET') return new Response('Method not allowed', {status: 405, headers: {...headers, Allow: 'GET'}});
    try {
      const configured = new URL(env.ORACLE_HEALTH_URL);
      if (configured.protocol !== 'https:' || configured.username || configured.password) throw new Error('Invalid endpoint');
      const result = await fetch(configured, {redirect: 'manual', signal: AbortSignal.timeout(5000)});
      if (result.status === 200 && result.body) {
        const reader = result.body.getReader();
        const buffer = new Uint8Array(64);
        let length = 0;
        let valid = true;
        try {
          while (true) {
            const {done, value} = await reader.read();
            if (done) break;
            if (value.byteLength > buffer.length - length) { valid = false; break; }
            buffer.set(value, length);
            length += value.byteLength;
          }
        } finally { await reader.cancel(); }
        if (valid && new TextDecoder().decode(buffer.subarray(0, length)).trim() === 'freeforge-ok') {
          return new Response('freeforge-ok\n', {headers});
        }
      }
    } catch {}
    return new Response('Health service unavailable.\n', {status: 502, headers});
  }
};
