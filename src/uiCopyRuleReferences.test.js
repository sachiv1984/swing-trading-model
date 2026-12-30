/**
 * Strategy-rule references (§) in user-visible copy.
 * ST-04 (EPIC-01, v9.19, BLG-UX-14). Rule: docs/reference/glossary.md §UI Labels
 * "Strategy-rule references" (Product Owner decision, 2026-12-10): visible text uses
 * plain words; a § reference may appear only in a tooltip.
 *
 * Scans every non-test .js file under src/ with @babel/parser and reports § in string
 * literals, template-literal text and JSX text. Comments are not scanned. It cannot see
 * text that arrives from the API (backend messages are covered by
 * tests/test_ui_rule_references_backend.py) or text built at runtime from parts that
 * hold no § themselves.
 */
const fs = require('fs');
const path = require('path');
const { parse } = require('@babel/parser');
const { EXIT_REASON_VALUES, EXIT_REASON_ALIASES } = require('./constants/exitReasons');

// Tooltip-only text and internal values where § is allowed.
const ALLOWED = [
  { file: 'components/positions/StopProvenance.js', fn: 'StopDetailsContent', reason: 'stop details tooltip content (rendered only in TooltipContent)' },
  { file: 'components/risk/PositionRiskTable.js', ctx: 'var:GRACE_STOP_TEXT', reason: 'title tooltip' },
  { file: 'components/positions/PositionCells.js', ctx: 'prop:tip', reason: 'lifecycle badge tooltip' },
  { file: 'constants/exitReasons.js', ctx: /^var:SECTION_8_/, reason: 'internal category keys, never shown or stored' },
  { ctx: 'attr:title', reason: 'native tooltip' },
];

function contextOf(ancestors) {
  for (let i = ancestors.length - 1; i >= 0; i -= 1) {
    const n = ancestors[i];
    if (n.type === 'JSXAttribute') return `attr:${n.name.name}`;
    if (n.type === 'ObjectProperty' && n.key) return `prop:${n.key.name || n.key.value}`;
    if (n.type === 'VariableDeclarator' && n.id && n.id.name) return `var:${n.id.name}`;
  }
  return 'text';
}

function enclosingFunction(ancestors) {
  for (let i = ancestors.length - 1; i >= 0; i -= 1) {
    const n = ancestors[i];
    if (n.type === 'FunctionDeclaration' && n.id) return n.id.name;
  }
  return null;
}

function findRuleReferences(source) {
  const ast = parse(source, { sourceType: 'module', plugins: ['jsx'] });
  const hits = [];
  const visit = (node, ancestors) => {
    if (!node || typeof node.type !== 'string') return;
    let text = null;
    if (node.type === 'StringLiteral' || node.type === 'JSXText') text = node.value;
    if (node.type === 'TemplateElement') text = node.value.raw;
    if (text && text.includes('§')) hits.push({ line: node.loc.start.line, ctx: contextOf(ancestors), fn: enclosingFunction(ancestors), text: text.trim() });
    for (const key of Object.keys(node)) {
      if (key === 'loc' || key === 'leadingComments' || key === 'trailingComments' || key === 'innerComments') continue;
      const v = node[key];
      if (Array.isArray(v)) v.forEach((c) => visit(c, [...ancestors, node]));
      else if (v && typeof v === 'object') visit(v, [...ancestors, node]);
    }
  };
  visit(ast.program, []);
  return hits;
}

const isAllowed = (file, ctx, fn = null) => ALLOWED.some((a) => (!a.file || a.file === file)
  && (!a.fn || a.fn === fn)
  && (!a.ctx || (a.ctx instanceof RegExp ? a.ctx.test(ctx) : a.ctx === ctx)));

function walk(dir, out = []) {
  for (const f of fs.readdirSync(dir)) {
    const p = path.join(dir, f);
    if (fs.statSync(p).isDirectory()) walk(p, out);
    else if (/\.jsx?$/.test(f) && !/\.test\.jsx?$/.test(f)) out.push(p);
  }
  return out;
}

describe('strategy-rule references in user-visible copy', () => {
  test('no § in visible text under src/ outside tooltips and internal keys', () => {
    const root = __dirname;
    const offending = [];
    for (const file of walk(root)) {
      const src = fs.readFileSync(file, 'utf8');
      if (!src.includes('§')) continue;
      const rel = path.relative(root, file).split(path.sep).join('/');
      for (const h of findRuleReferences(src)) {
        if (!isAllowed(rel, h.ctx, h.fn)) offending.push(`${rel}:${h.line} [${h.ctx}] ${h.text}`);
      }
    }
    expect(offending).toEqual([]);
  });

  test.each([
    ['JSX text', 'const A = () => <p>Stops never move down (§7.3).</p>;'],
    ['multi-line JSX text', 'const A = () => (<p>\n  First line\n  second line (§6).\n</p>);'],
    ['template literal with ${}', 'const s = `Entry − ${m}× ATR (§5).`;'],
    ["string with an apostrophe", 'const s = "The strategy\'s stop (§7.2)";'],
    ['object label', 'const L = [{ key: "x", label: "Manual (§8.3)" }];'],
  ])('catches § in %s', (_name, sample) => {
    const hits = findRuleReferences(sample);
    expect(hits).toHaveLength(1);
    expect(isAllowed('pages/Example.js', hits[0].ctx)).toBe(false);
  });

  test('StopProvenance: § allowed in the tooltip content only, not in its visible cell', () => {
    const src = 'export function StopDetailsContent() { return <p>Never loosens (§7.3).</p>; }\n'
      + 'export function StopCell() { return <span>Stop (§7.2)</span>; }';
    const hits = findRuleReferences(src);
    expect(hits.map((h) => isAllowed('components/positions/StopProvenance.js', h.ctx, h.fn))).toEqual([true, false]);
  });

  test('ignores comments and allows a title tooltip', () => {
    expect(findRuleReferences('// per §5\n/* §6 */ const A = () => <p>{/* §7 */}Plain</p>;')).toEqual([]);
    const [hit] = findRuleReferences('const A = () => <span title="Strategy rules §6">x</span>;');
    expect(isAllowed('pages/Example.js', hit.ctx)).toBe(true);
  });

  test('stored exit-reason values contain no §', () => {
    for (const v of [...EXIT_REASON_VALUES, ...Object.keys(EXIT_REASON_ALIASES), ...Object.values(EXIT_REASON_ALIASES)]) {
      expect(String(v)).not.toContain('§');
    }
  });
});
