export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/oracle-health') {
      return env.ASSETS.fetch(request);
    }

    if (request.method !== 'GET') {
      return new Response('Method not allowed', { status: 405, headers: { Allow: 'GET' } });
    }

    const headers = { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' };
    try {
      const response = await fetch(env.ORACLE_HEALTH_URL, {
        redirect: 'manual',
        signal: AbortSignal.timeout(5000),
      });
      if (response.ok && (await response.text()).trim() === 'freeforge-ok') {
        return new Response('freeforge-ok\n', { headers });
      }
    } catch {
      // A stopped tunnel and a timed-out VM both make the demo unavailable.
    }
    return new Response('Oracle demo temporarily unavailable.\n', { status: 502, headers });
  },
};
