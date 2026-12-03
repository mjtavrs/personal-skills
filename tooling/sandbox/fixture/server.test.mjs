import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import assert from 'node:assert/strict';

const entry = fileURLToPath(new URL('./server.mjs', import.meta.url));
test('disposable synthetic HTTP fixture', { timeout: 10000 }, async (t) => {
  const child = spawn(process.execPath, [entry], { env: { SANDBOX_HOST: '127.0.0.1', SANDBOX_PORT: '0' }, stdio: ['ignore', 'pipe', 'inherit'] });
  const exited = once(child, 'exit');
  t.after(async () => { if (child.exitCode === null && child.signalCode === null) child.kill(); await exited; });
  const lines = createInterface({ input: child.stdout });
  const [line] = await Promise.race([once(lines, 'line'), exited.then(() => { throw new Error('Fixture exited before ready'); })]);
  const match = /^Sandbox ready (http:\/\/127\.0\.0\.1:\d+)$/.exec(line);
  assert.ok(match, line);
  const url = match[1];
  await t.test('health and cache policy', async () => {
    const res = await fetch(url + '/health');
    assert.equal(res.status, 200);
    assert.equal(res.headers.get('cache-control'), 'no-store');
    assert.deepEqual(await res.json(), { status: 'ok' });
  });
  await t.test('synthetic UI and restrictive policy', async () => {
    const res = await fetch(url + '/');
    assert.equal(res.status, 200);
    assert.match(res.headers.get('content-security-policy'), /default-src 'none'/);
    const html = await res.text();
    assert.match(html, /Atlas Demo/);
    assert.match(html, /Harbor Demo/);
  });
  await t.test('unknown path and unsupported method rejected', async () => {
    assert.equal((await fetch(url + '/unknown')).status, 404);
    assert.equal((await fetch(url + '/', { method: 'POST' })).status, 405);
  });
});
