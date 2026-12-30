#!/usr/bin/env node
// ST-17 (BLG-TECH-35, v9.22): fails CI when src/ reads grace_period outside src/lib/positionUrgency.js.
// It takes the rule from eslint.config.mjs, so there is one definition, and runs only
// that rule: the full config also reports older findings that are not a gate.
// Usage: node scripts/check_grace_predicate_lint.mjs
import { ESLint } from 'eslint';
import config from '../eslint.config.mjs';

const RULE = 'no-restricted-syntax';
const ruleEntry = config.find((entry) => entry.rules?.[RULE]);
if (!ruleEntry) {
  console.error(`grace predicate lint: ${RULE} is missing from eslint.config.mjs`);
  process.exit(1);
}
const eslint = new ESLint({
  overrideConfigFile: true,
  overrideConfig: [
    { files: ['src/**/*.{js,jsx}'], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } } },
    ruleEntry,
  ],
});
const findings = (results) =>
  results.flatMap((r) => r.messages.filter((m) => m.fatal || m.ruleId === RULE).map((m) => ({ file: r.filePath, ...m })));

// The rule must still catch each planted read, and allow writing the field, or a clean
// result means nothing.
const PROBES = [
  ['p.grace_period === true', 1],
  ['false !== p?.grace_period', 1],
  ['!p?.grace_period', 1],
  ['p["grace_period"] === true', 1],
  ['(({ grace_period }) => grace_period)(p)', 1],
  ['(({ grace_period: g = false }) => g)(p)', 1],
  ['({ ...p, grace_period: true })', 0],
  ['p.grace_period_alerts', 0],
];
for (const [code, expected] of PROBES) {
  const got = findings(await eslint.lintText(`export const f = (p) => ${code};`, { filePath: 'src/lib/probe.js' })).length;
  if (got !== expected) {
    console.error(`grace predicate lint: expected ${expected} finding(s) for \`${code}\`, got ${got}`);
    process.exit(1);
  }
}
const results = await eslint.lintFiles(['src']);
const found = findings(results);
found.forEach((m) => console.error(`${m.file}:${m.line}: ${m.message}`));
console.log(`grace predicate lint: ${found.length} finding(s) in ${results.length} files`);
process.exit(found.length ? 1 : 0);
