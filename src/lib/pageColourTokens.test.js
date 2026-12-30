/**
 * Page colour token check. First written as tests/test_page_colour_tokens.py (ST-08,
 * v9.17, BLG-FE-265; every component since ST-34, v9.22, BLG-FE-288). ST-94 (BLG-QA-267,
 * EPIC-07, v9.22) moved it here so that a JS parser reads the class names: the Python
 * version read single-line strings and skipped every template literal with a `${`.
 *
 * It reads every string literal and every template literal in src/pages/ and
 * src/components/, whatever it is used for: className, cn() and cva() arguments, and
 * class names kept in constants or config objects. A template literal is one class
 * string; a class glued to an expression (`bg-${x}`) is not read.
 *
 * 1. No bare `text-white` outside a coloured fill (design_system.md §Semantic Colour
 *    Tokens): it is white on the light theme's white cards. It is allowed only when
 *    - the class string has a solid coloured fill, or a `dark:text-` partner;
 *    - the element sets an inline `style={{ backgroundColor }}`;
 *    - the fill comes from a fill variable (FILL_PROPERTY, FILL_VARIABLES) in the same
 *      cn() call or template literal, or from a `bg` fill in the same config object;
 *    - the file is in WHITE_ON_A_NEARBY_FILL with that exact count.
 * 2. A dark-only surface or text class has its light partner in the same class string,
 *    unless the string makes its element dark in both themes (the `dark` class).
 * 3. In src/components/, a light/dark pair that has a token uses the token.
 * The light-theme axe scans in tests/e2e/accessibility-axe-scan.spec.js are the rendered check.
 */
import fs from "fs";
import path from "path";
import { parse } from "@babel/parser";

const SRC = path.resolve(__dirname, "..");
const jsFiles = (dir) =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) return jsFiles(full);
    return e.name.endsWith(".js") && !e.name.endsWith(".test.js") ? [full] : [];
  });
const PAGES = jsFiles(path.join(SRC, "pages"));
const COMPONENTS = jsFiles(path.join(SRC, "components"));

// White text whose coloured fill is on a parent element or in a sibling string.
// {file: number of such strings}, so a new one in the same file still fails.
const WHITE_ON_A_NEARBY_FILL = {
  // icon inside a gradient chip
  "analytics/Arc5ComplianceSection.js": 1, "analytics/CohortAnalysis.js": 1,
  "analytics/DisciplineComplianceSection.js": 1, "analytics/ExecutiveSummaryCards.js": 1,
  "analytics/KeyInsightsCard.js": 1, "analytics/RMultipleAnalysis.js": 3,
  "analytics/RMultipleDistribution.js": 1, "analytics/TagPerformance.js": 1,
  "analytics/UnderwaterChart.js": 1, "reports/ExportModal.js": 3,
  "analytics/MonthlyHeatmap.js": 3, // text on a coloured tile
  "cash/CashManagementModal.js": 1, // the button's fill is the next cn() argument
  "shared/ExitConditionPills.js": 1, // PILL: every use sets backgroundColor
  "trades/EntryChecklist.js": 1, // tick on the checked box
};

// Variables that hold a coloured fill class.
const FILL_PROPERTY = "bg"; // cfg.bg
const FILL_VARIABLES = new Set([
  "gradient", // analytics/MarketComparison.js: the panel's from-/to- gradient
  "stateColours", // positions/PositionsWarningStrip.js: a fill per position state
]);

const FILL_HUES = "emerald|green|rose|red|amber|yellow|cyan|blue|violet|purple|orange|sky|teal|indigo|pink|fuchsia|gray|slate";
const FILL = new RegExp(`(?<![:\\w-])(?:bg|from)-(?:${FILL_HUES})-[5-9]00(?!/)`);
const BARE_TEXT_WHITE = /(?<![:\w-])text-white(?![\w-])/;

const HUE = "emerald|green|rose|red|amber|yellow|cyan|blue|violet|purple|orange|sky|teal|indigo|pink|lime|fuchsia";
const DARK_ONLY = new RegExp(
  `^(?<prop>text|bg|border|divide)-(?<val>slate-(?:[7-9]00|950)(?:/\\d+)?|slate-[2-4]00|(?:${HUE})-(?:[89]00|950|[34]00))$`
);

// design_system.md §Semantic Colour Tokens: pairs whose light and dark values are
// exactly a token's. Written out, they are a second copy of the token.
const TOKEN_PAIRS = [
  ["text", "slate-600", "slate-400", "app-muted"], ["text", "slate-900", "white", "app-fg"],
  ["text", "rose-700", "rose-400", "app-negative"], ["text", "emerald-700", "emerald-400", "app-positive"],
  ["text", "amber-700", "amber-400", "app-warning"], ["border", "slate-200", "slate-700/50", "app-line"],
  ["divide", "slate-200", "slate-700/50", "app-line"], ["bg", "white", "slate-800/50", "app-raised"],
];

// Stands for a `${expression}` in a template literal's text.
const HOLE = "\u0000";

const isNode = (v) => v && typeof v === "object" && typeof v.type === "string";
const keyName = (prop) => prop.key?.name ?? prop.key?.value;

function visit(node, ancestors, fn) {
  fn(node, ancestors);
  const next = [node, ...ancestors];
  for (const value of Object.values(node)) {
    for (const child of Array.isArray(value) ? value : [value]) if (isNode(child)) visit(child, next, fn);
  }
}

/** [{ line, text, node, ancestors }] for each string and template literal; ancestors nearest first. */
function classStrings(source) {
  const found = [];
  visit(parse(source, { sourceType: "module", plugins: ["jsx"] }).program, [], (node, ancestors) => {
    const text =
      node.type === "StringLiteral" ? node.value
        : node.type === "TemplateLiteral" ? node.quasis.map((q) => q.value.cooked).join(HOLE)
          : null;
    if (text) found.push({ line: node.loc.start.line, text, node, ancestors });
  });
  return found;
}

const tokens = (text) => text.split(/\s+/).filter((t) => t && !t.includes(HOLE));

function setsInlineBackground(ancestors) {
  const attribute = ancestors.findIndex((a) => a.type === "JSXAttribute");
  const element = attribute === -1 ? null : ancestors[attribute + 1];
  const style = element?.attributes.find((a) => a.type === "JSXAttribute" && a.name.name === "style");
  const object = style?.value?.expression;
  return object?.type === "ObjectExpression" && object.properties.some((p) => keyName(p) === "backgroundColor");
}

function isFillVariable(node) {
  if (node.type === "LogicalExpression") return isFillVariable(node.left);
  if (node.type === "Identifier") return FILL_VARIABLES.has(node.name);
  if (node.type !== "MemberExpression") return false;
  return (!node.computed && node.property.name === FILL_PROPERTY) || isFillVariable(node.object);
}

function hasFillVariable({ node, ancestors }) {
  if (node.type === "TemplateLiteral" && node.expressions.some(isFillVariable)) return true;
  const [parent, grandparent] = ancestors;
  if (parent?.type === "CallExpression" && parent.callee.name === "cn") return parent.arguments.some(isFillVariable);
  return (
    parent?.type === "ObjectProperty" &&
    grandparent.properties.some((p) => keyName(p) === FILL_PROPERTY && p.value?.type === "StringLiteral" && FILL.test(p.value.value))
  );
}

const describeUnit = ({ line, text }) => `${line}: ${text.replaceAll(HOLE, "${…}").trim().replace(/\s+/g, " ").slice(0, 100)}`;

function bareWhite(source) {
  return classStrings(source)
    .filter(({ text }) => BARE_TEXT_WHITE.test(text) && !FILL.test(text) && !text.includes("dark:text-"))
    .filter((unit) => !setsInlineBackground(unit.ancestors) && !hasFillVariable(unit))
    .map(describeUnit);
}

function isDarkOnly(token, all) {
  const m = DARK_ONLY.exec(token);
  if (!m) return false;
  const { prop, val } = m.groups;
  const [hue, shade] = [val.split("-")[0], parseInt(val.split("-")[1], 10)];
  if (hue === "slate") {
    if (prop === "text") return shade < 700; // dark slate text is the light-theme half
    return shade >= 700; // light slate fills and lines are not dark-only
  }
  if (prop === "text") return shade < 800; // dark hue text is the light-theme half
  // A dark fill with white text, or a fill-only value (heatmap tile), is a coloured fill.
  if (prop === "bg") return shade > 400 && !all.includes("text-white") && all.length > 1;
  return false; // hue borders are decorative, not text contrast
}

function unpairedDark(source) {
  return classStrings(source).flatMap((unit) => {
    const all = tokens(unit.text);
    if (all.includes("dark")) return [];
    const paired = new Set(all.map((t) => /^dark:([a-z]+)-/.exec(t)?.[1]).filter(Boolean));
    return all.filter((t) => isDarkOnly(t, all) && !paired.has(t.split("-")[0])).map((t) => `${t} in ${describeUnit(unit)}`);
  });
}

function writtenOutTokens(source) {
  return classStrings(source).flatMap((unit) => {
    const all = tokens(unit.text);
    return TOKEN_PAIRS.flatMap(([prop, light, dark, token]) =>
      ["", "hover:", "placeholder:"]
        .filter((v) => all.includes(`${v}${prop}-${light}`) && all.includes(`dark:${v}${prop}-${dark}`))
        .map((v) => `use ${v}${prop}-${token} in ${describeUnit(unit)}`)
    );
  });
}

const read = (file) => fs.readFileSync(file, "utf8");
const inTree = (files, check) => files.flatMap((f) => check(read(f)).map((o) => `${path.relative(SRC, f)}:${o}`));

describe("the source tree", () => {
  test("the pages and shared components are found", () => {
    expect(PAGES.length).toBeGreaterThanOrEqual(20);
    expect(COMPONENTS.length).toBeGreaterThanOrEqual(100);
  });

  test("no bare text-white outside a coloured fill (use text-app-fg, or a light/dark pair)", () => {
    const offenders = [...PAGES, ...COMPONENTS].flatMap((f) => {
      const found = bareWhite(read(f));
      const allowed = WHITE_ON_A_NEARBY_FILL[path.relative(path.join(SRC, "components"), f)] ?? 0;
      return found.length === allowed ? [] : found.map((o) => `${path.relative(SRC, f)}:${o} (${allowed} allowed in this file)`);
    });
    expect(offenders).toEqual([]);
  });

  test("a dark-only colour class has a light partner (design_system.md §Light-Theme Colour Tokens rule 1)", () => {
    expect(inTree([...PAGES, ...COMPONENTS], unpairedDark)).toEqual([]);
  });

  test("a component uses the token, not its light/dark pair", () => {
    expect(inTree(COMPONENTS, writtenOutTokens)).toEqual([]);
  });
});

describe("what the check reads", () => {
  const jsx = (body) => `const cfg = {}; const gradient = ""; const A = ({ on, x }) => (${body});`;

  test.each([
    ["a multi-line class string", '<p className="px-2\n  text-white\n  font-bold" />'],
    ["a template literal", "<p className={`px-2 text-white ${on ? 'font-bold' : ''}`} />"],
    ["a multi-line template literal", "<p className={`px-2 ${x}\n  text-white`} />"],
    ["a string inside a template expression", "<p className={`px-2 ${on ? 'text-white' : ''}`} />"],
    ["a string after text with an apostrophe", '<div>don\'t<p className="text-white" />it\'s</div>'],
    ["a cn() argument", '<p className={cn("px-2", on && "text-white")} />'],
    ["a cva() variant", 'cva("px-2", { variants: { tone: { plain: "text-white" } } })'],
    ["a fill that is only a hover state", '<p className="hover:bg-red-600 text-white" />'],
    ["another variable in the template", "<p className={`text-white ${x.color}`} />"],
    ["a style with no background", '<p className="text-white" style={{ width: 4 }} />'],
    ["a background on the parent only", '<div style={{ backgroundColor: "#123" }}><p className="text-white" /></div>'],
    ["a config object whose bg is not a fill", '({ bg: "bg-white", text: "text-white" })'],
  ])("bare text-white fails in %s", (_name, body) => {
    expect(bareWhite(jsx(body))).toHaveLength(1);
  });

  test.each([
    ["a coloured fill in the string", '<p className="bg-red-600\n text-white" />'],
    ["a gradient fill in the template", "<p className={`from-cyan-600 text-white ${x}`} />"],
    ["a dark: text partner", '<p className="text-white dark:text-slate-900" />'],
    ["an inline backgroundColor", '<p className="text-white" style={{ backgroundColor: "#123" }} />'],
    ["a .bg variable in cn()", '<p className={cn("text-white", cfg.bg)} />'],
    ["a named fill variable in the template", "<p className={`text-white ${gradient}`} />"],
    ["a bg fill in the same config object", '({ bg: "bg-red-600", text: "text-white" })'],
  ])("text-white passes with %s", (_name, body) => {
    expect(bareWhite(jsx(body))).toEqual([]);
  });

  test("an unpaired dark-only class fails in multi-line strings and template literals", () => {
    expect(unpairedDark(jsx('<p className="p-2\n text-slate-400" />'))).toHaveLength(1);
    expect(unpairedDark(jsx("<p className={`bg-slate-800 ${x}`} />"))).toHaveLength(1);
    expect(unpairedDark(jsx("<p className={`text-slate-600 dark:text-slate-400 ${x}`} />"))).toEqual([]);
    expect(unpairedDark(jsx("<p className={`text-slate-${x}`} />"))).toEqual([]);
  });

  test("a written-out token pair fails across lines and in template literals", () => {
    expect(writtenOutTokens(jsx('<p className="text-slate-600\n dark:text-slate-400" />'))).toHaveLength(1);
    expect(writtenOutTokens(jsx("<p className={`border-slate-200 dark:border-slate-700/50 ${x}`} />"))).toHaveLength(1);
  });
});
