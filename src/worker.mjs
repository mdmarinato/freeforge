export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const circuitDomain = url.hostname === 'circuit2dsp.mdmarinato.dpdns.org';
    if (url.pathname === '/circuit2vult') {
      url.pathname += '/';
      return Response.redirect(url, 308);
    }
    if (circuitDomain || url.pathname.startsWith('/circuit2vult/')) {
      const origin = new URL(env.CIRCUIT_ORIGIN);
      // The tunnel serves the existing mount, while Studio uses same-origin URLs.
      origin.pathname = url.pathname.startsWith('/circuit2vult/')
        ? url.pathname : '/circuit2vult' + url.pathname;
      origin.search = url.search;
      const headers = new Headers();
      for (const name of ['Accept', 'Content-Type', 'X-Circuit-Preview', 'X-PDF-Intake', 'X-Raster-Review', 'X-Resistance-Fraction', 'X-Part-Type']) {
        const value = request.headers.get(name);
        if (value !== null) headers.set(name, value);
      }
      try {
        const upstream = await fetch(origin, {
          method: request.method,
          headers,
          body: request.body,
          redirect: 'manual',
          signal: AbortSignal.timeout(60000),
        });
        if (request.method !== 'POST') return upstream;
        // Keep converted schematics private even with an older backend.
        const result = new Response(upstream.body, upstream);
        result.headers.set('Cache-Control', 'no-store');
        return result;
      } catch {
        return new Response('Circuit2DSP temporarily unavailable.\n', {
          status: 502, headers: { 'Cache-Control': 'no-store' },
        });
      }
    }
    if (url.pathname !== '/oracle-health') {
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
