// Unit tests for the access-layer Worker (ST-09, EPIC-02, v9.20, BLG-SEC-48).
// Run: cd edge && npm test   (node --test; no network, no Cloudflare account)
import { test, beforeEach } from 'node:test';
import assert from 'node:assert/strict';
import worker, { verifyAccessJwt, _resetJwksCacheForTests } from './worker.js';

const TEAM = 'owner.cloudflareaccess.com';
const AUD = 'aud-tag-123';
const NOW = Date.UTC(2026, 11, 18, 12, 0, 0);
const ENV_BASE = { ACCESS_TEAM_DOMAIN: TEAM, ACCESS_AUD: AUD, API_ORIGIN: 'https://api.example.onrender.com', EDGE_SHARED_SECRET: 's3cret' };

const { publicKey, privateKey } = await crypto.subtle.generateKey(
  { name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify'],
);
const other = await crypto.subtle.generateKey(
  { name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify'],
);
const jwk = { ...(await crypto.subtle.exportKey('jwk', publicKey)), kid: 'k1' };
const b64url = (b) => Buffer.from(b).toString('base64url');

async function sign(payload, { kid = 'k1', alg = 'RS256', key = privateKey } = {}) {
  const h = b64url(JSON.stringify({ alg, kid, typ: 'JWT' }));
  const p = b64url(JSON.stringify(payload));
  const sig = await crypto.subtle.sign('RSASSA-PKCS1-v1_5', key, new TextEncoder().encode(`${h}.${p}`));
  return `${h}.${p}.${b64url(sig)}`;
}
const good = (over = {}) => ({ aud: [AUD], iss: `https://${TEAM}`, exp: NOW / 1000 + 3600, nbf: NOW / 1000 - 10, email: 'o@x', ...over });

let certFetches;
function deps(extra = {}) {
  const calls = [];
  const fetchImpl = async (input) => {
    const url = typeof input === 'string' ? input : input.url;
    if (url === `https://${TEAM}/cdn-cgi/access/certs`) {
      certFetches += 1;
      return new Response(JSON.stringify({ keys: [jwk] }), { status: 200 });
    }
    calls.push(input);
    return new Response('{"ok":true}', { status: 200, headers: { 'content-type': 'application/json' } });
  };
  return { fetchImpl, now: NOW, calls, ...extra };
}
const assets = { fetch: async (req) => new Response(`asset:${new URL(req.url).pathname}`, { status: 200 }) };

beforeEach(() => { _resetJwksCacheForTests(); certFetches = 0; });

test('a valid Access token passes', async () => {
  assert.equal(await verifyAccessJwt(await sign(good()), ENV_BASE, deps()), true);
});

for (const [name, tokenFn, env] of [
  ['missing token', async () => null, ENV_BASE],
  ['wrong audience', async () => sign(good({ aud: ['other'] })), ENV_BASE],
  ['wrong issuer', async () => sign(good({ iss: 'https://evil.cloudflareaccess.com' })), ENV_BASE],
  ['expired', async () => sign(good({ exp: NOW / 1000 - 1 })), ENV_BASE],
  ['not yet valid', async () => sign(good({ nbf: NOW / 1000 + 3600 })), ENV_BASE],
  ['unknown key id', async () => sign(good(), { kid: 'k2' }), ENV_BASE],
  ['signed by another key', async () => sign(good(), { key: other.privateKey }), ENV_BASE],
  ['alg none', async () => { const t = await sign(good()); const [, p] = t.split('.'); return `${b64url(JSON.stringify({ alg: 'none', kid: 'k1' }))}.${p}.`; }, ENV_BASE],
  ['garbage', async () => 'a.b.c', ENV_BASE],
  ['team domain unset', async () => sign(good()), { ...ENV_BASE, ACCESS_TEAM_DOMAIN: '' }],
  ['audience unset', async () => sign(good()), { ...ENV_BASE, ACCESS_AUD: undefined }],
]) {
  test(`refused: ${name}`, async () => {
    assert.equal(await verifyAccessJwt(await tokenFn(), env, deps()), false);
  });
}

test('the certs are fetched once and cached', async () => {
  const d = deps();
  await verifyAccessJwt(await sign(good()), ENV_BASE, d);
  await verifyAccessJwt(await sign(good()), ENV_BASE, d);
  assert.equal(certFetches, 1);
});

// ST-09 code-review high (2026-12-18): key rotation and malformed input.
test('a rotated signing key is picked up: an unknown kid refetches the certs once', async () => {
  const rotated = await crypto.subtle.generateKey(
    { name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' }, true, ['sign', 'verify'],
  );
  const jwk2 = { ...(await crypto.subtle.exportKey('jwk', rotated.publicKey)), kid: 'k2' };
  let served = [jwk];
  const fetchImpl = async () => { certFetches += 1; return new Response(JSON.stringify({ keys: served }), { status: 200 }); };
  assert.equal(await verifyAccessJwt(await sign(good()), ENV_BASE, { fetchImpl, now: NOW }), true);
  served = [jwk, jwk2];
  assert.equal(await verifyAccessJwt(await sign(good(), { kid: 'k2', key: rotated.privateKey }), ENV_BASE, { fetchImpl, now: NOW }), true);
  assert.equal(certFetches, 2);
});

for (const [name, tokenFn, certsBody] of [
  ['signature segment is not base64', async () => { const [h, p] = (await sign(good())).split('.'); return `${h}.${p}.!!!`; }, { keys: [jwk] }],
  ['certs body has no keys array', async () => sign(good()), { nope: true }],
  ['certs key is not an RSA key', async () => sign(good()), { keys: [{ kid: 'k1', kty: 'EC', crv: 'P-256', x: 'AA', y: 'AA' }] }],
]) {
  test(`refused, not thrown: ${name}`, async () => {
    const fetchImpl = async () => new Response(JSON.stringify(certsBody), { status: 200 });
    assert.equal(await verifyAccessJwt(await tokenFn(), ENV_BASE, { fetchImpl, now: NOW }), false);
  });
}

test('fails closed: no token -> 403 for the app and the API', async () => {
  const env = { ...ENV_BASE, ASSETS: assets };
  for (const path of ['/', '/static/js/main.js', '/api/positions']) {
    const res = await worker.fetch(new Request(`https://app.workers.dev${path}`), env, {}, deps());
    assert.equal(res.status, 403, path);
  }
});

test('fails closed: edge secret or API origin not configured -> 403 even with a valid token', async () => {
  const token = await sign(good());
  for (const env of [{ ...ENV_BASE, EDGE_SHARED_SECRET: '' }, { ...ENV_BASE, API_ORIGIN: '' }]) {
    const res = await worker.fetch(new Request('https://app.workers.dev/', { headers: { 'Cf-Access-Jwt-Assertion': token } }), { ...env, ASSETS: assets }, {}, deps());
    assert.equal(res.status, 403);
  }
});

test('with a valid token, non-API paths are served from assets', async () => {
  const token = await sign(good());
  const res = await worker.fetch(new Request('https://app.workers.dev/static/js/main.js', { headers: { 'Cf-Access-Jwt-Assertion': token } }), { ...ENV_BASE, ASSETS: assets }, {}, deps());
  assert.equal(await res.text(), 'asset:/static/js/main.js');
});

test('/api/* is forwarded to the origin with the edge secret, without the Access cookie or assertion', async () => {
  const token = await sign(good());
  const d = deps();
  const req = new Request('https://app.workers.dev/api/positions/abc/exit?x=1', {
    method: 'POST',
    body: '{"a":1}',
    headers: {
      'Cf-Access-Jwt-Assertion': token,
      Cookie: 'CF_Authorization=tok; theme=dark',
      'X-API-Key': 'k',
      'X-Edge-Secret': 'spoofed',
      'Content-Type': 'application/json',
    },
  });
  const res = await worker.fetch(req, { ...ENV_BASE, ASSETS: assets }, {}, d);
  assert.equal(res.status, 200);
  assert.equal(d.calls.length, 1);
  const fwd = d.calls[0];
  assert.equal(fwd.url, 'https://api.example.onrender.com/positions/abc/exit?x=1');
  assert.equal(fwd.method, 'POST');
  assert.equal(fwd.headers.get('X-Edge-Secret'), 's3cret');
  assert.equal(fwd.headers.get('X-API-Key'), 'k');
  assert.equal(fwd.headers.get('Cf-Access-Jwt-Assertion'), null);
  assert.equal(fwd.headers.get('Cookie'), 'theme=dark');
  assert.equal(await fwd.text(), '{"a":1}');
});

test('/api alone maps to the origin root; /apix is not the API', async () => {
  const token = await sign(good());
  const d = deps();
  const env = { ...ENV_BASE, ASSETS: assets };
  await worker.fetch(new Request('https://app.workers.dev/api', { headers: { 'Cf-Access-Jwt-Assertion': token } }), env, {}, d);
  assert.equal(d.calls[0].url, 'https://api.example.onrender.com/');
  const res = await worker.fetch(new Request('https://app.workers.dev/apix', { headers: { 'Cf-Access-Jwt-Assertion': token } }), env, {}, d);
  assert.equal(await res.text(), 'asset:/apix');
  assert.equal(d.calls.length, 1);
});

for (const [name, apiOrigin, location, expected] of [
  ['an absolute address on the API', undefined, 'https://api.example.onrender.com/positions/?x=1#top', 'https://app.workers.dev/api/positions/?x=1#top'],
  ['the same host over http', undefined, 'http://api.example.onrender.com/positions/', 'https://app.workers.dev/api/positions/'],
  ['a path only', undefined, '/positions/', 'https://app.workers.dev/api/positions/'],
  ['an API with a base path', 'https://api.example.onrender.com/v1/', 'https://api.example.onrender.com/v1/positions/', 'https://app.workers.dev/api/positions/'],
  ['another host', undefined, 'https://other.example.com/positions/?x=1', 'https://other.example.com/positions/?x=1'],
  ['a host that only starts like the API', undefined, 'https://api.example.onrender.com.evil.example/x', 'https://api.example.onrender.com.evil.example/x'],
  ['another port', undefined, 'https://api.example.onrender.com:8443/x', 'https://api.example.onrender.com:8443/x'],
  ['outside the base path', 'https://api.example.onrender.com/v1', 'https://api.example.onrender.com/v10/x', 'https://api.example.onrender.com/v10/x'],
  ['an unreadable address', undefined, 'http://[', 'http://['],
]) {
  test(`redirect to ${name}`, async () => {
    const d = deps();
    const certs = d.fetchImpl;
    d.fetchImpl = async (input) => (typeof input === 'string' ? certs(input)
      : new Response(null, { status: 307, headers: { Location: location, 'X-Kept': 'yes' } }));
    const env = { ...ENV_BASE, ...(apiOrigin && { API_ORIGIN: apiOrigin }), ASSETS: assets };
    const req = new Request('https://app.workers.dev/api/positions?x=1', { headers: { 'Cf-Access-Jwt-Assertion': await sign(good()) } });
    const res = await worker.fetch(req, env, {}, d);
    assert.equal(res.status, 307);
    assert.equal(res.headers.get('Location'), expected);
    assert.equal(res.headers.get('X-Kept'), 'yes');
  });
}
