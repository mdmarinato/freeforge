import test from 'node:test';
import assert from 'node:assert/strict';
import worker from '../templates/health-worker.mjs';

test('generated worker routes only health endpoint and works if origin is absent', async () => {
  const url = 'https://generic.example';
  let forwarded = null;
  const env = {ASSETS: {fetch: request => { forwarded = request.url; return new Response('static'); }}};
  const staticResponse = await worker.fetch(new Request(url + '/circuit2vult/test'), env);
  assert.equal(await staticResponse.text(), 'static');
  assert.equal(forwarded, url + '/circuit2vult/test');
  assert.equal((await worker.fetch(new Request(url + '/oracle-health'), env)).status, 502);
  assert.equal((await worker.fetch(new Request(url + '/oracle-health', {method:'POST'}), env)).status, 405);
});

test('health returns no-store on successful validated loop-free fetch and failures', async () => {
  const original = globalThis.fetch;
  const request = new Request('https://generic.example/oracle-health');
  try {
    let called = false;
    globalThis.fetch = async (url, options) => {
      called = true;
      assert.equal(url.href, 'https://backend.example/health');
      assert.equal(options.redirect, 'manual');
      return new Response('freeforge-ok\n');
    };
    const env = {ORACLE_HEALTH_URL:'https://backend.example/health'};
    const result = await worker.fetch(request, env);
    assert.equal(result.status, 200);
    assert.equal(result.headers.get('Cache-Control'), 'no-store');
    assert.equal(called, true);
    called = false;
    assert.equal((await worker.fetch(request, {ORACLE_HEALTH_URL:'http://localhost/'})).status, 502);
    assert.equal(called, false);
  } finally {
    globalThis.fetch = original;
  }
});

test('health rejects non-200 and oversized bodies', async () => {
  const original = globalThis.fetch;
  const request = new Request('https://generic.example/oracle-health');
  const env = {ORACLE_HEALTH_URL:'https://backend.example/health'};
  try {
    globalThis.fetch = async () => new Response('freeforge-ok', {status:201});
    assert.equal((await worker.fetch(request, env)).status, 502);
    globalThis.fetch = async () => new Response('freeforge-ok' + ' '.repeat(100));
    assert.equal((await worker.fetch(request, env)).status, 502);
  } finally {
    globalThis.fetch = original;
  }
});
