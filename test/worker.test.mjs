import assert from 'node:assert/strict';
import test from 'node:test';
import worker from '../src/worker.mjs';

test('Oracle health uses the supported manual redirect mode and checks the reply', async (t) => {
  const url = 'https://example.org/health';
  const upstream = t.mock.method(globalThis, 'fetch', async () => new Response('freeforge-ok\n'));
  const request = new Request('https://example.com/oracle-health');
  const env = { ORACLE_HEALTH_URL: url };
  const result = await worker.fetch(request, env);
  assert.equal(result.status, 200);
  assert.equal(await result.text(), 'freeforge-ok\n');
  const [destination, options] = upstream.mock.calls[0].arguments;
  assert.equal(destination, url);
  assert.equal(options.redirect, 'manual');

  upstream.mock.mockImplementation(() => Response.redirect('https://example.org/'));
  assert.equal((await worker.fetch(request, env)).status, 502);
});

test('the Worker forwards site requests to the static assets binding', async (t) => {
  const fetch = t.mock.fn(async () => new Response('site'));
  const request = new Request('https://example.com/');
  const result = await worker.fetch(request, { ASSETS: { fetch } });

  assert.equal(await result.text(), 'site');
  assert.equal(fetch.mock.calls[0].arguments[0], request);
});

test('the health route rejects unsupported methods without contacting Oracle', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch');
  const request = new Request('https://example.com/oracle-health', { method: 'POST' });
  const result = await worker.fetch(request, {});

  assert.equal(result.status, 405);
  assert.equal(result.headers.get('Allow'), 'GET');
  assert.equal(fetch.mock.callCount(), 0);
});

test('the health route returns a non-cacheable error for an unexpected body', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('unhealthy'));
  const request = new Request('https://example.com/oracle-health');
  const result = await worker.fetch(request, { ORACLE_HEALTH_URL: 'https://example.org/health' });

  assert.equal(result.status, 502);
  assert.equal(result.headers.get('Cache-Control'), 'no-store');
});

test('the Circuit2DSP domain serves Studio at the root through the existing tunnel mount', async (t) => {
  const upstream = t.mock.method(globalThis, 'fetch', async () => new Response('Studio'));
  const env = { CIRCUIT_ORIGIN: 'https://origin.example.org' };
  const response = await worker.fetch(new Request('https://circuit2dsp.mdmarinato.dpdns.org/?view=studio'), env);
  assert.equal(await response.text(), 'Studio');
  assert.equal(upstream.mock.calls[0].arguments[0].href, 'https://origin.example.org/circuit2vult/?view=studio');
});

test('Circuit2DSP POST requests on both hosts keep the origin URL, body and review headers', async (t) => {
  const upstream = t.mock.method(globalThis, 'fetch', async () => new Response('proposal'));
  const env = { CIRCUIT_ORIGIN: 'https://origin.example.org' };
  const urls = [
    'https://circuit2dsp.mdmarinato.dpdns.org/raster-proposal',
    'https://freeforge.mdmarinato.workers.dev/circuit2vult/raster-proposal',
  ];
  for (const [index, url] of urls.entries()) {
    const request = new Request(url + '?mode=review', {
      method: 'POST',
      headers: { 'Content-Type': 'application/pdf', 'X-Raster-Review': 'annotation' },
      body: 'scan',
    });
    const response = await worker.fetch(request, env);
    assert.equal(await response.text(), 'proposal');
    const [destination, options] = upstream.mock.calls[index].arguments;
    assert.equal(destination.href, 'https://origin.example.org/circuit2vult/raster-proposal?mode=review');
    assert.equal(options.method, 'POST');
    assert.equal(options.headers.get('Content-Type'), 'application/pdf');
    assert.equal(options.headers.get('X-Raster-Review'), 'annotation');
    assert.equal(options.body, request.body);
  }
});

test('both Studio hosts preserve the potentiometer setting for export and analysis', async (t) => {
  const env = { CIRCUIT_ORIGIN: 'https://origin.example.org' };
  const upstream = t.mock.method(globalThis, 'fetch', async () => new Response('ok'));
  for (const base of ['https://circuit2dsp.mdmarinato.dpdns.org', 'https://freeforge.mdmarinato.workers.dev/circuit2vult']) {
    for (const [route, fraction] of [['convert', '0.5'], ['analyze', '0.75']]) {
      await worker.fetch(new Request(base + '/' + route, {
        method: 'POST',
        headers: { 'X-Resistance-Fraction': fraction, Cookie: 'local=only' },
        body: 'VR1 in a 22k',
      }), env);
      const [url, options] = upstream.mock.calls.at(-1).arguments;
      assert.equal(url.pathname, '/circuit2vult/' + route);
      assert.equal(options.headers.get('X-Resistance-Fraction'), fraction);
      assert.equal(options.headers.has('Cookie'), false);
    }
  }
});

test('an origin outage leaves static pages available and both Studio routes recover', async t => {
  const origin = t.mock.method(globalThis, 'fetch', async () => { throw new DOMException('timeout', 'TimeoutError'); });
  const env = {
    ORACLE_HEALTH_URL: 'https://example.org/health',
    CIRCUIT_ORIGIN: 'https://example.org/',
    ASSETS: { fetch: async () => new Response('guide') },
  };
  const request = path => worker.fetch(new Request('https://' + path), env);
  const routes = ['example.net/oracle-health', 'example.net/circuit2vult/analyze', 'circuit2dsp.mdmarinato.dpdns.org/convert'];
  for (const route of routes) assert.equal((await request(route)).status, 502);
  assert.equal(await (await request('example.net/')).text(), 'guide');
  origin.mock.mockImplementation(async () => new Response('freeforge-ok'));
  for (const route of routes) assert.equal((await request(route)).status, 200);
});

test('Studio upload responses stay private on both routes, including errors', async t => {
  const origin = t.mock.method(globalThis, 'fetch');
  const env = { CIRCUIT_ORIGIN: 'https://origin.example' };
  for (const url of ['https://example.com/circuit2vult/convert', 'https://circuit2dsp.mdmarinato.dpdns.org/convert']) {
    for (const status of [200, 422, 502]) {
      origin.mock.mockImplementation(async () => {
        if (status === 502) throw new Error('offline');
        return new Response('result', { status, headers: { 'Cache-Control': 'public', 'Content-Type': 'text/plain' } });
      });
      const response = await worker.fetch(new Request(url, { method: 'POST', body: 'example' }), env);
      assert.equal(response.status, status);
      assert.equal(response.headers.get('Cache-Control'), 'no-store');
      if (status !== 502) {
        assert.equal(response.headers.get('Content-Type'), 'text/plain');
        assert.equal(await response.text(), 'result');
      }
    }
  }
});

test('both Studio routes preserve the selected part type for crop recognition', async t => {
  const upstream = t.mock.method(globalThis, 'fetch', async () => new Response('[]'));
  const env = { CIRCUIT_ORIGIN: 'https://origin.example.org' };
  for (const base of ['https://circuit2dsp.mdmarinato.dpdns.org', 'https://example.org/circuit2vult']) {
    for (const mode of ['bands', 'chip', 'smd', 'capacitor']) {
      const request = new Request(base + '/stock-part', {
        method: 'POST',
        headers: { 'Content-Type': 'image/png', 'X-Part-Type': mode, Cookie: 'local=only' },
        body: 'crop',
      });
      const response = await worker.fetch(request, env);
      const [url, options] = upstream.mock.calls.at(-1).arguments;
      assert.equal(url.pathname, '/circuit2vult/stock-part');
      assert.equal(options.body, request.body);
      assert.equal(options.headers.get('X-Part-Type'), mode);
      assert.equal(options.headers.get('Content-Type'), 'image/png');
      assert.equal(options.headers.has('Cookie'), false);
      assert.equal(response.headers.get('Cache-Control'), 'no-store');
    }
  }
});
