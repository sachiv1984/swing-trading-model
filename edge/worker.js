/**
 * Access-layer Worker (ST-09, EPIC-02, v9.20, BLG-SEC-48).
 *
 * Serves the built front end from Workers Static Assets and forwards /api/*
 * to the Render API, on one free workers.dev hostname protected by Cloudflare
 * Access (decision: credential_policy.md §1.1; runbook:
 * docs/ops/access_control_runbook.md).
 *
 * Defence in depth: Access stops unauthenticated visitors before this code
 * runs. The Worker also checks Access's signed JWT itself, so if Access is
 * ever switched off or misconfigured on this hostname the Worker fails closed
 * instead of serving the app and the API to anyone. With ACCESS_TEAM_DOMAIN or
 * ACCESS_AUD unset it refuses every request.
 *
 * Forwarding: /api/<path> -> API_ORIGIN/<path>, adding X-Edge-Secret (the
 * shared secret Render checks in edge_secret_middleware) and dropping the
 * Access cookie and assertion, which the API does not need.
 *
 * Bindings (wrangler.toml / dashboard): ASSETS (static assets), API_ORIGIN
 * (var), ACCESS_TEAM_DOMAIN (var, e.g. "myteam.cloudflareaccess.com"),
 * ACCESS_AUD (var, the Access application's audience tag), EDGE_SHARED_SECRET
 * (secret, `wrangler secret put EDGE_SHARED_SECRET`).
 */

const JWKS_TTL_MS = 10 * 60 * 1000;
let jwksCache = { url: null, keys: null, fetchedAt: 0 };

function b64urlToBytes(s) {
  const pad = s.length % 4 === 0 ? '' : '='.repeat(4 - (s.length % 4));
  const bin = atob(s.replace(/-/g, '+').replace(/_/g, '/') + pad);
  return Uint8Array.from(bin, (c) => c.charCodeAt(0));
}

function jsonPart(s) {
  return JSON.parse(new TextDecoder().decode(b64urlToBytes(s)));
}

async function getKeys(teamDomain, fetchImpl, now, { refresh = false } = {}) {
  const url = `https://${teamDomain}/cdn-cgi/access/certs`;
  if (!refresh && jwksCache.url === url && jwksCache.keys && now - jwksCache.fetchedAt < JWKS_TTL_MS) {
    return jwksCache.keys;
  }
  const res = await fetchImpl(url);
  if (!res.ok) throw new Error(`certs ${res.status}`);
  const body = await res.json();
  if (!body || !Array.isArray(body.keys)) throw new Error('certs: no keys array');
  jwksCache = { url, keys: body.keys, fetchedAt: now };
  return body.keys;
}

/** Returns true only for a valid, unexpired RS256 Access token for this app. */
export async function verifyAccessJwt(token, env, { fetchImpl = fetch, now = Date.now() } = {}) {
  if (!token || !env.ACCESS_TEAM_DOMAIN || !env.ACCESS_AUD) return false;
  const parts = token.split('.');
  if (parts.length !== 3) return false;
  let header;
  let payload;
  try {
    header = jsonPart(parts[0]);
    payload = jsonPart(parts[1]);
  } catch {
    return false;
  }
  if (header.alg !== 'RS256') return false;
  const aud = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
  if (!aud.includes(env.ACCESS_AUD)) return false;
  if (payload.iss !== `https://${env.ACCESS_TEAM_DOMAIN}`) return false;
  const nowSec = Math.floor(now / 1000);
  if (typeof payload.exp !== 'number' || payload.exp <= nowSec) return false;
  if (typeof payload.nbf === 'number' && payload.nbf > nowSec + 60) return false;
  // Any failure from here on (certs fetch, a malformed key or signature) is
  // a refusal (403), never an uncaught error (500).
  try {
    let keys = await getKeys(env.ACCESS_TEAM_DOMAIN, fetchImpl, now);
    let jwk = keys.find((k) => k.kid === header.kid);
    if (!jwk) {
      // Access rotates its signing key: an unknown kid refetches the certs
      // once rather than refusing until the cache expires.
      keys = await getKeys(env.ACCESS_TEAM_DOMAIN, fetchImpl, now, { refresh: true });
      jwk = keys.find((k) => k.kid === header.kid);
      if (!jwk) return false;
    }
    const key = await crypto.subtle.importKey(
      'jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify'],
    );
    const data = new TextEncoder().encode(`${parts[0]}.${parts[1]}`);
    return await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64urlToBytes(parts[2]), data);
  } catch {
    return false;
  }
}

function forbidden() {
  return new Response(JSON.stringify({ status: 'error', message: 'Forbidden' }), {
    status: 403,
    headers: { 'content-type': 'application/json' },
  });
}

function stripAccessCookie(cookieHeader) {
  if (!cookieHeader) return null;
  const kept = cookieHeader.split(';').map((c) => c.trim()).filter((c) => c && !c.startsWith('CF_Authorization='));
  return kept.length ? kept.join('; ') : null;
}

export async function forwardToApi(request, env, url, fetchImpl = fetch) {
  const target = new URL(env.API_ORIGIN);
  target.pathname = (target.pathname.replace(/\/$/, '') + url.pathname.slice('/api'.length)) || '/';
  target.search = url.search;
  const headers = new Headers(request.headers);
  headers.set('X-Edge-Secret', env.EDGE_SHARED_SECRET);
  headers.delete('Cf-Access-Jwt-Assertion');
  const cookie = stripAccessCookie(headers.get('Cookie'));
  if (cookie) headers.set('Cookie', cookie);
  else headers.delete('Cookie');
  headers.delete('Host');
  const init = { method: request.method, headers, redirect: 'manual' };
  // Buffered (API bodies are small JSON), which avoids streaming-body
  // differences between runtimes.
  if (!['GET', 'HEAD'].includes(request.method)) init.body = await request.arrayBuffer();
  return rewriteLocation(await fetchImpl(new Request(target.toString(), init)), env, url, target);
}

// A redirect the API sends to its own address would take the browser off this
// site, to an address that refuses it (no edge secret). Point it back at /api
// here; a redirect to any other host is left alone (ST-71, BLG-OPS-233).
function rewriteLocation(response, env, url, target) {
  const location = response.headers.get('Location');
  if (!location) return response;
  const api = new URL(env.API_ORIGIN);
  const base = api.pathname.replace(/\/$/, '');
  let to;
  try {
    to = new URL(location, target);
  } catch {
    return response;
  }
  // Host, not origin: behind Render's proxy the API can write http:// links.
  const inBase = to.pathname === base || to.pathname.startsWith(`${base}/`);
  if (!['http:', 'https:'].includes(to.protocol) || to.host !== api.host || !inBase) return response;
  const headers = new Headers(response.headers);
  headers.set('Location', `${url.origin}/api${to.pathname.slice(base.length)}${to.search}${to.hash}`);
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

export default {
  async fetch(request, env, ctx, deps = {}) {
    const fetchImpl = deps.fetchImpl || fetch;
    if (!env.EDGE_SHARED_SECRET || !env.API_ORIGIN) return forbidden();
    const token = request.headers.get('Cf-Access-Jwt-Assertion');
    if (!(await verifyAccessJwt(token, env, { fetchImpl, now: deps.now }))) return forbidden();
    const url = new URL(request.url);
    if (url.pathname === '/api' || url.pathname.startsWith('/api/')) {
      return forwardToApi(request, env, url, fetchImpl);
    }
    return env.ASSETS.fetch(request);
  },
};

export function _resetJwksCacheForTests() {
  jwksCache = { url: null, keys: null, fetchedAt: 0 };
}
