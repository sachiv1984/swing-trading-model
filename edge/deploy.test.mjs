// Tests for edge/deploy.sh (ST-27, EPIC-03, v9.21, BLG-OPS-234).
// Run: cd edge && npm test. A stub `npx` stands in for wrangler and records
// each call, so these prove what runs and in which order, with no network.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, existsSync, rmSync, readdirSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const SECRET = [{ name: 'EDGE_SHARED_SECRET', type: 'secret_text' }];
const PLAIN = 'plain-value-from-dashboard';

// wrangler 4.176.0's own wording, rendered with its own formatter
// (esbuild.formatMessagesSync, colour on: it colours headlines even when its
// output goes to a file), then its normal deploy output.
const headline = (kind, c) => `\x1b[${c}m${kind === 'ERROR' ? '✘' : '▲'} \x1b[4${c};3${c}m[\x1b[4${c};97m${kind}\x1b[4${c};3${c}m]\x1b[0m`;
const DEPLOY_LOG = `
 ⛅️ wrangler 4.176.0
────────────────────
${headline('WARNING', 3)} \x1b[1mThe local configuration being used (generated from your local configuration file) differs from the remote configuration of your Worker set via the Cloudflare Dashboard:\x1b[0m
   {
     "vars": {
-      "EDGE_SECRET": "${PLAIN}"
+      "API_ORIGIN": "https://x"
     }
   }

Uploading the Worker will override the remote configuration with your local one.

Total Upload: 4.81 KiB / gzip: 1.87 KiB
env.API_ORIGIN ("(hidden)")              Environment Variable
Uploaded swing-trading-model (2.37 sec)
Deployed swing-trading-model triggers (1.11 sec)
  https://swing-trading-model.example.workers.dev
Current Version ID: 43ef65dd
`;

function run({ list = JSON.stringify(SECRET), listExit = 0, deployLog = DEPLOY_LOG, deployExit = 0, env = {} } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'edge-deploy-'));
  try {
    mkdirSync(join(dir, 'tmp'));
    writeFileSync(join(dir, 'list'), list);
    writeFileSync(join(dir, 'deploylog'), deployLog);
    writeFileSync(join(dir, 'npx'), `#!/usr/bin/env bash
echo "$*" >> "${dir}/calls"
if [ "$2" = secret ]; then cat "${dir}/list"; exit ${listExit}; fi
cat "${dir}/deploylog"; exit ${deployExit}
`, { mode: 0o755 });
    const r = spawnSync('bash', [join(HERE, 'deploy.sh')], {
      encoding: 'utf8',
      env: {
        PATH: `${dir}:${process.env.PATH}`, TMPDIR: join(dir, 'tmp'),
        CLOUDFLARE_API_TOKEN: 't', CLOUDFLARE_ACCOUNT_ID: 'a', API_ORIGIN: 'https://api.example',
        ACCESS_TEAM_DOMAIN: 'team.example', ACCESS_AUD: 'aud', ...env,
      },
    });
    const calls = existsSync(join(dir, 'calls')) ? readFileSync(join(dir, 'calls'), 'utf8').trim().split('\n') : [];
    return { code: r.status, out: r.stdout + r.stderr, calls, left: readdirSync(join(dir, 'tmp')) };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}
const deployed = (r) => r.calls.some((c) => c.startsWith('wrangler deploy'));

test('with the secret stored as a Secret it lists secrets, then deploys with the three vars', () => {
  const r = run();
  assert.equal(r.code, 0, r.out);
  assert.deepEqual(r.calls, [
    'wrangler secret list --format json',
    'wrangler deploy --var API_ORIGIN:https://api.example --var ACCESS_TEAM_DOMAIN:team.example --var ACCESS_AUD:aud',
  ]);
});

for (const [name, list] of [
  ['no secrets at all (a plain-text variable is not listed)', '[]'],
  ['only another secret', JSON.stringify([{ name: 'OTHER', type: 'secret_text' }])],
  ['a similar name', JSON.stringify([{ name: 'EDGE_SHARED_SECRET_OLD', type: 'secret_text' }])],
  ['the right name but not a Secret', JSON.stringify([{ name: 'EDGE_SHARED_SECRET', type: 'plain_text' }])],
  ['output that is not JSON', 'something else'],
]) {
  test(`refuses before wrangler deploy: ${name}`, () => {
    const r = run({ list });
    assert.equal(r.code, 1);
    assert.equal(deployed(r), false);
    assert.match(r.out, /::error::EDGE_SHARED_SECRET is not stored/);
    assert.match(r.out, /access_control_runbook\.md §3 Part A step 6/);
  });
}

test('refuses before wrangler deploy when the secrets cannot be listed', () => {
  const r = run({ list: 'Authentication error [code: 10000]', listExit: 1 });
  assert.equal(r.code, 1);
  assert.equal(deployed(r), false);
  assert.match(r.out, /Authentication error/);
  assert.match(r.out, /access_control_runbook\.md §3 Part A step 6/);
});

test('refuses before any wrangler call when a setting is missing', () => {
  const r = run({ env: { ACCESS_AUD: '' } });
  assert.equal(r.code, 1);
  assert.deepEqual(r.calls, []);
  assert.match(r.out, /ACCESS_AUD is not set/);
});

for (const deployExit of [0, 1]) {
  test(`a dashboard diff's values never reach the log (deploy exit ${deployExit})`, () => {
    const r = run({ deployExit });
    assert.equal(r.code, deployExit);
    assert.equal(r.out.includes(PLAIN), false);
    assert.equal(r.out.includes('EDGE_SECRET"'), false);
    assert.match(r.out, /\[WARNING\] The local configuration being used/);
    assert.match(r.out, /Current Version ID: 43ef65dd/);
    assert.match(r.out, /https:\/\/swing-trading-model\.example\.workers\.dev/);
    assert.match(r.out, /\(\d+ other wrangler output lines not shown/);
    assert.deepEqual(r.left, [], 'the captured output is deleted');
  });
}

test('a failed deploy fails the step and shows the error headline', () => {
  const r = run({ deployExit: 3, deployLog: `${headline('ERROR', 1)} \x1b[1mA request to the Cloudflare API failed.\x1b[0m\n\n  detail\n` });
  assert.equal(r.code, 3);
  assert.match(r.out, /\[ERROR\] A request to the Cloudflare API failed/);
  assert.match(r.out, /::error::wrangler deploy failed \(exit 3\)/);
});

test('wrangler.toml turns preview URLs off, and deploy.yml deploys only through deploy.sh', () => {
  assert.match(readFileSync(join(HERE, 'wrangler.toml'), 'utf8'), /^preview_urls = false$/m);
  const yml = readFileSync(join(HERE, '../.github/workflows/deploy.yml'), 'utf8');
  assert.match(yml, /^\s+run: bash deploy\.sh$/m);
  assert.doesNotMatch(yml, /^[^#]*npx wrangler deploy/m);
});
