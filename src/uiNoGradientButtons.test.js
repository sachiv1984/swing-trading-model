/**
 * No gradient on buttons (v9.19 ST-09, design_system.md §Buttons; guard added
 * after the EPIC-01 Director of Quality review, 2026-12-11).
 *
 * SC-PBT-01 checks only the buttons visible on nine page loads, so a gradient
 * could return on a button in a dialog, a toolbar or a rarely shown state. This
 * scans every src file outside components/ui for a <Button> or <button> opening
 * tag whose attributes contain `bg-gradient-to`, in any string form (plain,
 * template literal, multi-line cn() call). It reads the opening tag up to the `>` at brace depth 0, so
 * arrow functions and comparisons inside {…} do not end it early.
 *
 * Limits: a gradient class held in a variable defined elsewhere and passed as
 * className={x} is not seen; nor is a non-button element given role="button"
 * (none exist today). A gradient on a child of a button (an icon tile) is
 * allowed: it is not the button's own fill.
 */
const fs = require("fs");
const path = require("path");

const SRC = __dirname;

function openingTags(text) {
  const tags = [];
  const re = /<(Button|button)\b/g;
  let m;
  while ((m = re.exec(text))) {
    let depth = 0;
    let quote = null;
    let i = m.index + m[0].length;
    for (; i < text.length; i++) {
      const c = text[i];
      if (quote) {
        if (c === "\\") { i++; continue; }
        if (c === quote) quote = null;
        continue;
      }
      if (c === '"' || c === "'" || c === "`") quote = c;
      else if (c === "{") depth++;
      else if (c === "}") depth--;
      else if (c === ">" && depth === 0) break;
    }
    tags.push(text.slice(m.index, i + 1));
  }
  return tags;
}

function gradientButtonCount(text) {
  return openingTags(text).filter((t) => /bg-gradient-to-/.test(t)).length;
}

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    if (d.isDirectory()) return d.name === "ui" && dir.endsWith("components") ? [] : walk(p);
    return /\.(js|jsx)$/.test(d.name) && !/\.test\.js$/.test(d.name) ? [p] : [];
  });
}

describe("no gradient on buttons", () => {
  test("bad samples are caught in every string form", () => {
    expect(gradientButtonCount('<Button className="bg-gradient-to-r from-cyan-500 to-violet-500">Go</Button>')).toBe(1);
    expect(gradientButtonCount("<button\n  className={`px-2 ${x} bg-gradient-to-br from-a to-b`}\n>")).toBe(1);
    expect(gradientButtonCount("<Button onClick={() => a > b && go()} className={cn(\n 'px-2',\n 'bg-gradient-to-r'\n)}>")).toBe(1);
    expect(gradientButtonCount("<Button title=\"it's\" className='bg-gradient-to-l'>")).toBe(1);
  });
  test("good samples pass", () => {
    expect(gradientButtonCount('<Button variant="default">Save</Button>')).toBe(0);
    expect(gradientButtonCount('<button className="p-2"><div className="bg-gradient-to-br from-a to-b" /></button>')).toBe(0);
    expect(gradientButtonCount('<div className="bg-gradient-to-r"><Button>Go</Button></div>')).toBe(0);
    expect(gradientButtonCount("<Button onClick={() => x > 1}>Go</Button> <span className=\"bg-gradient-to-r\" />")).toBe(0);
  });
  test("no src file outside components/ui gives a button a gradient", () => {
    const hits = {};
    for (const f of walk(SRC)) {
      const n = gradientButtonCount(fs.readFileSync(f, "utf8"));
      if (n) hits[path.relative(SRC, f).split(path.sep).join("/")] = n;
    }
    expect(hits).toEqual({});
  });
});
