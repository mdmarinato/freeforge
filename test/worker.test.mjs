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
