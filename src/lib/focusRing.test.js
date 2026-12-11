import { FOCUS_RING } from "./focusRing";

// decision record polish-and-motion §2: 2 px ring, --ring token, 2 px offset in the
// background colour, keyboard focus only.
describe("FOCUS_RING", () => {
  const classes = FOCUS_RING.split(/\s+/);
  test.each([
    "focus-visible:outline-none",
    "focus-visible:ring-2",
    "focus-visible:ring-ring",
    "focus-visible:ring-offset-2",
    "focus-visible:ring-offset-background",
  ])("includes %s", (cls) => {
    expect(classes).toContain(cls);
  });
  test("applies on keyboard focus only (no bare focus: classes)", () => {
    expect(classes.filter((c) => c.startsWith("focus:"))).toEqual([]);
  });
  test("has no duplicate classes", () => {
    expect(new Set(classes).size).toBe(classes.length);
  });
});

// design_system.md v1.31 §Hover & Focus States: never focus:outline-none without a
// focus-visible ring. Scans every src file outside components/ui (the primitives
// keep their own built-in ring, BLG-FE-341). It reads raw file text, so it sees
// the token in any string form (plain, template, multi-line, cn() argument).
const fs = require("fs");
const path = require("path");

const SRC = path.join(__dirname, "..");
// Script-focused, not a control: the Arc5 section heading (tabIndex={-1}).
const ALLOWED = { "components/analytics/Arc5ComplianceSection.js": 1 };

// Counts outline removals that are not keyboard-only (bare outline-none, focus:
// or any variant prefix such as sm:focus:, outline-0), plus one-off cyan focus
// rings (about 2.4:1 on white) in place of FOCUS_RING.
function bareFocusOutlineCount(text) {
  const removed = text.match(/(^|[\s"'`{])(?:[\w-]+:)*outline-(?:none|0)(?=[\s"'`}]|$)/g) || [];
  const notKeyboardOnly = removed.filter((m) => !/focus-visible:outline-(none|0)$/.test(m.trim().replace(/^["'`{]/, "")));
  const cyanRing = text.match(/focus(?:-visible)?:ring-cyan-\d+/g) || [];
  return notKeyboardOnly.length + cyanRing.length;
}

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    if (d.isDirectory()) return d.name === "ui" && dir.endsWith("components") ? [] : walk(p);
    return /\.(js|jsx)$/.test(d.name) && !/\.test\.js$/.test(d.name) ? [p] : [];
  });
}

describe("no outline removal without the shared ring", () => {
  test("bad samples are caught in every string form", () => {
    expect(bareFocusOutlineCount('className="px-2 focus:outline-none focus:border-cyan-500"')).toBe(1);
    expect(bareFocusOutlineCount("className={`px-2 ${x} focus:outline-none`}")).toBe(1);
    expect(bareFocusOutlineCount("cn(\n  'px-2',\n  'focus:outline-none'\n)")).toBe(1);
    expect(bareFocusOutlineCount("const c = \"it's focus:outline-none\";")).toBe(1);
    expect(bareFocusOutlineCount('"outline-none focus:border-cyan-500"')).toBe(1);
    expect(bareFocusOutlineCount('"sm:focus:outline-none"')).toBe(1);
    expect(bareFocusOutlineCount('"focus:outline-0"')).toBe(1);
    expect(bareFocusOutlineCount('"focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500"')).toBe(1);
    expect(bareFocusOutlineCount('"focus:ring-cyan-500/20"')).toBe(1);
  });
  test("good samples pass", () => {
    expect(bareFocusOutlineCount(`className={\`px-2 \${FOCUS_RING}\`}`)).toBe(0);
    expect(bareFocusOutlineCount('"focus-visible:outline-none focus-visible:ring-2"')).toBe(0);
    expect(bareFocusOutlineCount('"ring-2 ring-cyan-500"')).toBe(0); // a highlight, not focus
    expect(bareFocusOutlineCount('"outline-dashed"')).toBe(0);
  });
  test("no src file outside components/ui removes the outline without FOCUS_RING", () => {
    const hits = {};
    for (const f of walk(SRC)) {
      const n = bareFocusOutlineCount(fs.readFileSync(f, "utf8"));
      if (n) hits[path.relative(SRC, f).split(path.sep).join("/")] = n;
    }
    expect(hits).toEqual(ALLOWED);
  });
});
