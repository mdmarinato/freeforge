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
