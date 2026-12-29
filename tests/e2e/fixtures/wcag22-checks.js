/**
 * WCAG 2.2 AA journey checks (v9.19 ST-12, BLG-QA-270).
 *
 * In-page detectors for the criteria axe cannot settle on its own. Each one
 * returns a list of findings (strings naming the element), so a spec can
 * compare them with a baseline of known, filed failures. Each detector also
 * has a negative-control test in wcag22-journeys.spec.js, run on a bad sample
 * page, so a detector that stops finding anything fails CI.
 *
 *   2.1.1  interactiveInventory + tabWalk: every visible interactive element is
 *          reached by Tab, and the walk finishes; pointerOnlyElements: elements
 *          that look clickable (cursor: pointer) with no focusable control
 *          inside that plainly does the same thing.
 *   2.1.2  tabWalk: focus never sticks on one element and never loops back
 *          without reaching the rest of the page; the spec's overlay tests: an
 *          overlay closes by keyboard (2.4.3: and gives focus back).
 *   2.4.11 tabWalk: at each stop, the focused element is not fully covered by a
 *          fixed or sticky element (sampled at its centre and four corners).
 *   1.4.10 reflowOffenders: at 320 CSS px, nothing makes the page scroll
 *          sideways, and no box scrolls sideways unless it holds a table, grid
 *          or chart (the WCAG 2D-content exception); clippedNow, compared at
 *          1280 and 320 px: no text is newly cut off.
 *   1.4.12 textSpacingClipping: elements that clip their content (overflow
 *          hidden or clip) only after the WCAG text-spacing overrides are applied.
 *   1.4.1  colourOnlyFindings: red loss figures with no minus sign, and colour
 *          dots or swatches with no text or name beside them.
 *   1.1.1  chartsWithoutTextAlternative: chart SVGs and canvases with no
 *          accessible name, no role="img" name and no labelled ancestor.
 *   2.5.8  axe's target-size rule (wcag22aa), run per journey page.
 *
 * What these cannot see: a cover with pointer-events: none (elementFromPoint
 * skips it; the focused element itself is hit-tested with pointer-events
 * forced on, because a modal's content inherits none from the body for a frame
 * after opening and the overlay beneath was read as a cover — v9.20 ST-06), whether a control does the right thing when pressed
 * (the journey steps exercise the main ones), what a screen reader actually
 * announces, overlap caused by absolutely positioned text after spacing
 * changes, and whether a chart's text alternative is useful. Those stay in the
 * manual listen-through in docs/qa/wcag22_manual_pass_v9.19.md.
 */

'use strict';

const AxeBuilder = require('@axe-core/playwright').default;

// WCAG 1.4.12 overrides (the values the criterion names).
const TEXT_SPACING_CSS = `
  *, *::before, *::after {
    line-height: 1.5 !important;
    letter-spacing: 0.12em !important;
    word-spacing: 0.16em !important;
  }
  p { margin-bottom: 2em !important; }
`;

/** Installs window.__wcag before any page script runs. */
function installHelpers() {
  const FOCUSABLE = [
    'a[href]', 'button', 'input:not([type="hidden"])', 'select', 'textarea', 'summary',
    '[tabindex]', '[contenteditable="true"]',
    '[role="button"]', '[role="link"]', '[role="checkbox"]', '[role="radio"]', '[role="switch"]',
    '[role="tab"]', '[role="combobox"]', '[role="menuitem"]', '[role="option"]', '[role="slider"]',
  ].join(',');
  let seq = 0;
  const idOf = (el) => {
    if (!el.dataset.wcagId) el.dataset.wcagId = String(++seq);
    return el.dataset.wcagId;
  };
  const describe = (el) => {
    if (!el || el === document.body) return 'body';
    const tag = el.tagName.toLowerCase() + (el.tagName === 'INPUT' ? `[type=${el.type}]` : '');
    const id = el.id ? `#${el.id}` : '';
    const testId = el.getAttribute('data-testid') ? `[data-testid=${el.getAttribute('data-testid')}]` : '';
    const name = (el.getAttribute('aria-label') || el.getAttribute('title') || el.textContent || '')
      .replace(/\s+/g, ' ').trim().slice(0, 40);
    return `${tag}${id}${testId}${name ? ` "${name}"` : ''}`;
  };
  const isRendered = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return false;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') return false;
    for (let a = el; a; a = a.parentElement) {
      const s = getComputedStyle(a);
      if (s.opacity === '0' || s.display === 'none') return false;
      if (a.hasAttribute('inert')) return false;
    }
    return true;
  };
  const isFocusTarget = (el) => {
    if (!el.matches(FOCUSABLE)) return false;
    if (el.disabled || el.getAttribute('aria-disabled') === 'true') return false;
    if (el.closest('[aria-hidden="true"]')) return false;
    if (el.getAttribute('tabindex') === '-1') return false;
    if (el.tabIndex < 0) return false;
    return isRendered(el);
  };
  const positioned = (el) => {
    for (let a = el; a && a !== document.documentElement; a = a.parentElement) {
      const p = getComputedStyle(a).position;
      if (p === 'fixed' || p === 'sticky') return a;
    }
    return null;
  };

  window.__wcag = {
    idOf,
    describe,

    // 2.1.1: visible, enabled elements that should be reached by Tab, in `root`.
    interactiveInventory(rootSelector) {
      const root = rootSelector ? document.querySelector(rootSelector) : document.body;
      if (!root) return [];
      return Array.from(root.querySelectorAll(FOCUSABLE))
        .filter(isFocusTarget)
        // A focusable element nested in another focusable element (a span with
        // tabindex inside a link) is reached through its parent.
        .filter((el) => !el.parentElement.closest(FOCUSABLE) || !isFocusTarget(el.parentElement.closest(FOCUSABLE)))
        .map((el) => ({ id: idOf(el), desc: describe(el) }));
    },

    // 2.1.1: looks clickable (cursor: pointer) but cannot take focus, and has
    // no focusable ancestor or descendant. Reports the outermost such element.
    pointerOnlyElements(rootSelector) {
      const root = rootSelector ? document.querySelector(rootSelector) : document.body;
      if (!root) return [];
      const bad = (el) => {
        if (!isRendered(el)) return false;
        if (getComputedStyle(el).cursor !== 'pointer') return false;
        if (el.matches(FOCUSABLE) && el.tabIndex >= 0) return false;
        if (el.closest('label')) return false; // a label focuses its control
        const anc = el.parentElement && el.parentElement.closest(FOCUSABLE);
        if (anc && anc.tabIndex >= 0) return false;
        // The clickable region (this element and any clickable ancestors, e.g.
        // a table row whose cells inherit its pointer cursor) has a keyboard
        // equivalent only when a focusable control inside it plainly does the
        // same thing: a disclosure button (aria-expanded), or a control that
        // covers most of the region. Any other control (a Research link in a
        // row that expands on click) does something else and does not count.
        const area = (n) => { const r = n.getBoundingClientRect(); return r.width * r.height; };
        for (let a = el; a && a !== document.body && getComputedStyle(a).cursor === 'pointer'; a = a.parentElement) {
          const twin = Array.from(a.querySelectorAll(FOCUSABLE)).some((d) => d.tabIndex >= 0 && isRendered(d)
            && (d.hasAttribute('aria-expanded') || area(d) >= 0.5 * area(a)));
          if (twin) return false;
        }
        if (el.closest('[aria-hidden="true"]')) return false;
        return true;
      };
      return Array.from(root.querySelectorAll('*'))
        .filter((el) => bad(el) && !(el.parentElement && bad(el.parentElement)))
        .map(describe);
    },

    // One stop of a Tab walk: what has focus, and is it fully hidden by a
    // fixed or sticky element (2.4.11)?
    focusStop() {
      const el = document.activeElement;
      if (!el || el === document.body || el === document.documentElement) return { id: null, desc: 'body' };
      const r = el.getBoundingClientRect();
      const vw = window.innerWidth;
      const vh = window.innerHeight;
      const inset = 2;
      const pts = [
        [r.left + r.width / 2, r.top + r.height / 2],
        [r.left + inset, r.top + inset], [r.right - inset, r.top + inset],
        [r.left + inset, r.bottom - inset], [r.right - inset, r.bottom - inset],
      ].filter(([x, y]) => x >= 0 && y >= 0 && x < vw && y < vh);
      const elFixed = positioned(el);
      let coveredBy = null;
      let visiblePoints = 0;
      // Radix sets body pointer-events: none when a modal opens and gives the
      // dialog pointer-events: auto one render later; in between the dialog
      // inherits none, elementFromPoint skips it and lands on the overlay painted
      // beneath. pointer-events does not change what is painted, so hit-test the
      // focused element as if it took pointer events (BLG-QA-287).
      const forced = getComputedStyle(el).pointerEvents === 'none';
      const savedPe = el.style.getPropertyValue('pointer-events');
      const savedPri = el.style.getPropertyPriority('pointer-events');
      if (forced) el.style.setProperty('pointer-events', 'auto', 'important');
      try {
      for (const [x, y] of pts) {
        const hit = document.elementFromPoint(x, y);
        if (!hit || hit === el || el.contains(hit) || hit.contains(el)) { visiblePoints += 1; continue; }
        const cover = positioned(hit);
        // elementFromPoint skips layers with pointer-events: none, so a cover
      // of that kind is not seen (a limit recorded in the module docstring).
      // Covered only counts when the cover is a fixed/sticky layer the focused
        // element is not itself part of (a sticky header's own buttons are fine).
        if (cover && cover !== elFixed && !cover.contains(el)) coveredBy = cover;
        else visiblePoints += 1;
      }
      } finally {
        if (forced) {
          if (savedPe) el.style.setProperty('pointer-events', savedPe, savedPri);
          else el.style.removeProperty('pointer-events');
        }
      }
      return {
        id: idOf(el),
        desc: describe(el),
        // Chrome moves Tab through the day, month and year fields of a date
        // input, so focus stays on one element for several presses.
        // datetime-local has up to six fields; the others three.
        segments: el.tagName === 'INPUT' ? ({ date: 3, time: 3, month: 2, week: 2, 'datetime-local': 6 }[el.type] || 1) : 1,
        offscreen: pts.length === 0 && r.width > 1 && r.height > 1,
        obscuredBy: visiblePoints === 0 && coveredBy ? describe(coveredBy) : null,
      };
    },

    // 1.4.10: elements that stick out past the right edge at the current
    // viewport and are not inside a horizontal scroll container. Outermost only.
    reflowOffenders() {
      const vw = document.documentElement.clientWidth;
      const pageScrolls = document.documentElement.scrollWidth > vw + 1;
      // Sideways scrolling is allowed only for two-dimensional content (WCAG
      // 1.4.10 exception): a scroll container holding a table, grid or chart.
      // CSS also computes overflow-x: auto for any overflow-y: auto box, so a
      // scrolling list or card does not count by its overflow alone.
      const isScroller = (a) => /^(auto|scroll)$/.test(getComputedStyle(a).overflowX);
      const twoD = (a) => !!a.querySelector('table, [role="grid"], [role="table"], svg, canvas');
      const inScroller = (el) => {
        for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
          if (isScroller(a)) return twoD(a);
        }
        return false;
      };
      // Content cut off by an overflow: hidden/clip ancestor, and anything
      // inside an <svg> (clipped by the svg box), does not widen the page.
      const clippedByAncestor = (el) => {
        for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
          const ox = getComputedStyle(a).overflowX;
          if (ox === 'hidden' || ox === 'clip') return true;
        }
        return false;
      };
      const out = (el) => {
        if (!isRendered(el) || el.closest('svg') && el.tagName.toLowerCase() !== 'svg') return false;
        const r = el.getBoundingClientRect();
        return r.right > vw + 1 && !inScroller(el) && !clippedByAncestor(el) && positioned(el) === null;
      };
      const offenders = Array.from(document.body.querySelectorAll('*'))
        .filter((el) => out(el) && !(el.parentElement && out(el.parentElement)))
        .map(describe);
      // A box that scrolls sideways for content that is not a table or chart
      // fails too, even when the page itself does not scroll.
      const innerScrollers = Array.from(document.body.querySelectorAll('*'))
        .filter((a) => isRendered(a) && isScroller(a) && a.scrollWidth > a.clientWidth + 1 && !twoD(a))
        .map(describe);
      return { pageScrolls, offenders, innerScrollers };
    },

    // 1.4.12, step 1: mark every element that already clips its content.
    clippedNow() {
      const clipped = [];
      for (const el of document.body.querySelectorAll('*')) {
        if (!isRendered(el)) continue;
        const cs = getComputedStyle(el);
        const clipsX = cs.overflowX === 'hidden' || cs.overflowX === 'clip';
        const clipsY = cs.overflowY === 'hidden' || cs.overflowY === 'clip';
        if (!clipsX && !clipsY) continue;
        const over = (clipsX && el.scrollWidth > el.clientWidth + 1) || (clipsY && el.scrollHeight > el.clientHeight + 1);
        if (!over) continue;
        if (!(el.innerText || '').trim()) continue; // clips no text
        clipped.push(idOf(el));
      }
      return clipped;
    },

    // 1.4.1: a red figure with no minus sign or bracket, and colour dots with
    // nothing beside them that says what they mean.
    colourOnlyFindings() {
      const findings = [];
      const rgb = (c) => (c.match(/\d+(\.\d+)?/g) || []).map(Number);
      // Judged by hue, so the light (red-700) and dark (rose-400) loss colours both count.
      const isRed = ([r, g, b]) => r > 150 && r - g > 80 && r - b > 60;
      const number = /^[+\-−(]?\s*[£$€]?\s*[+\-−]?\d[\d,]*(\.\d+)?\s*(%|R|p)?\)?$/;
      for (const el of document.body.querySelectorAll('*')) {
        if (!isRendered(el) || el.children.length > 0) continue;
        const text = (el.textContent || '').trim();
        if (!number.test(text)) continue;
        if (!isRed(rgb(getComputedStyle(el).color))) continue;
        if (/^[\-−(]|[\-−]\d/.test(text)) continue;
        // A money gain ("+£78.74") in the loss colour; a plus-signed cost or ratio
        // (fee drag, slippage, R) in red or amber can be correct, so only money counts.
        if (/^\+\s*[£$€]/.test(text)) { findings.push(`gain shown in the loss colour: ${describe(el)}`); continue; }
        if (/^\+/.test(text)) continue;
        if (/^[£$€]?\s*0(\.0+)?\s*(%|R|p)?$/.test(text)) continue;
        // A label next to the figure says what the colour means ("Gross Loss",
        // "Stop", "Red flags", "Portfolio heat"): colour is not the only means.
        // In a table only the column header counts (another cell in the row,
        // such as an exit reason "Trailing stop", does not label this figure).
        // Elsewhere: the figure's own box and the element just before it.
        let label = '';
        const cell = el.closest('td, th');
        if (cell) {
          const th = cell.closest('table')?.querySelectorAll('thead th')[cell.cellIndex];
          label = `${th ? th.innerText : ''} ${cell.innerText.replace(text, '')}`;
        } else {
          // A small box (a stat card's figure and caption) labels its figure; a
          // large one (a whole page section) says nothing about this figure.
          const box = el.parentElement;
          const boxText = (box?.innerText || '').replace(text, '');
          label = boxText.length <= 80
            ? `${boxText} ${box?.previousElementSibling?.innerText || ''}`
            : (el.previousElementSibling?.innerText || '');
        }
        if (/\b(loss(es)?|stop|drawdown|risk|heat|red flags?|grace|earnings|watch|distance|warning|overdue|breach)\b/i.test(label)) continue;
        findings.push(`red figure with no sign or label: ${describe(el)}`);
      }
      for (const el of document.body.querySelectorAll('*')) {
        if (!isRendered(el) || el.children.length > 0 || (el.textContent || '').trim()) continue;
        const r = el.getBoundingClientRect();
        if (r.width > 16 || r.height > 16 || r.width < 4) continue;
        const [cr, cg, cb, ca = 1] = rgb(getComputedStyle(el).backgroundColor);
        if (ca === 0 || Math.max(cr, cg, cb) - Math.min(cr, cg, cb) < 60) continue; // grey or clear
        if (el.getAttribute('aria-label') || el.getAttribute('title')) continue;
        // Text in the dot's own box (its siblings) says what it means; text
        // elsewhere in the row or card does not.
        if ((el.parentElement?.innerText || '').trim()) continue;
        findings.push(`colour dot with no text: ${describe(el.parentElement || el)}`);
      }
      return findings;
    },

    // 1.1.1: charts with no text alternative. Recharts always renders an empty
    // <title> and <desc> in its <svg>, so only non-empty text counts, and only a
    // name on the chart itself or on a wrapper that stands for it (role img or
    // figure, or <figure> with a caption). A tab panel's or section's label
    // names the region, not the chart.
    chartsWithoutTextAlternative() {
      const text = (s) => (s || '').replace(/\s+/g, ' ').trim();
      const refText = (ids) => text((ids || '').split(/\s+/).map((id) => document.getElementById(id)?.textContent || '').join(' '));
      const nameOf = (el) => text(el.getAttribute('aria-label'))
        || refText(el.getAttribute('aria-labelledby'))
        || refText(el.getAttribute('aria-describedby'))
        || (el.tagName.toLowerCase() === 'svg' ? text(el.querySelector(':scope > title')?.textContent) : '');
      const standsForChart = (el) => el.tagName.toLowerCase() === 'svg' || el.tagName.toLowerCase() === 'canvas'
        || /^(img|figure)$/.test(el.getAttribute('role') || '') || el.classList.contains('recharts-wrapper');
      const charts = Array.from(document.querySelectorAll('svg.recharts-surface, canvas')).filter(isRendered);
      return charts.filter((c) => {
        for (let a = c, i = 0; a && i < 4; a = a.parentElement, i += 1) {
          if (standsForChart(a) && nameOf(a)) return false;
          if (a.tagName.toLowerCase() === 'figure' && text(a.querySelector('figcaption')?.textContent)) return false;
        }
        return true;
      }).map((c) => {
        const card = c.closest('section, [class*="rounded"]');
        const heading = card && card.querySelector('h1, h2, h3, h4, [class*="font-semibold"]');
        return `${describe(c.closest('.recharts-wrapper') || c).split(' ')[0]} in "${text(heading?.textContent).slice(0, 40)}"`;
      });
    },
  };
}

async function install(page) {
  await page.addInitScript(installHelpers);
}

/**
 * Presses Tab up to `max` times from the top of the page and records each stop.
 * Returns the stops, the ids reached, any element that kept focus for three
 * presses in a row (a keyboard trap), and any stop fully covered by a fixed or
 * sticky element.
 */
async function tabWalk(page, { max = 400 } = {}) {
  // Start from the top of the document: blur() alone keeps the browser's
  // sequential-focus starting point, so focus a temporary sentinel placed
  // first in <body> and remove it after the first Tab.
  await page.evaluate(() => {
    window.scrollTo(0, 0);
    const s = document.createElement('span');
    s.id = '__wcag-start';
    s.tabIndex = -1;
    document.body.prepend(s);
    s.focus();
  });
  const stops = [];
  const reached = new Set();
  let repeat = 0;
  let trap = null;
  let cycle = null;
  let first = null;
  let wrapped = false;
  for (let i = 0; i < max; i += 1) {
    await page.keyboard.press('Tab');
    if (i === 0) await page.evaluate(() => document.getElementById('__wcag-start')?.remove());
    const stop = await page.evaluate(() => window.__wcag.focusStop());
    stops.push(stop);
    const prev = stops[stops.length - 2];
    if (prev && stop.id && prev.id === stop.id) {
      repeat += 1;
      // A date input takes one press per field; one more leaves it.
      if (repeat >= (stop.segments || 1) + 1) { trap = stop.desc; break; }
      continue; // still on the same element: not a wrap
    }
    repeat = 0;
    if (first === null && stop.id) first = stop.id;
    else if (stop.id && stop.id === first) { wrapped = true; break; } // wrapped round
    else if (stop.id && reached.has(stop.id)) {
      // Back to an element already visited without passing the first stop:
      // focus is going round a loop the rest of the page cannot be reached from.
      cycle = stop.desc;
      break;
    }
    if (stop.id) reached.add(stop.id);
  }
  return {
    stops,
    reached,
    trap,
    cycle,
    // Neither wrapped nor stopped: the walk hit `max`, so later elements were not checked.
    incomplete: !wrapped && !trap && !cycle && stops.length >= max,
    obscured: stops.filter((s) => s.obscuredBy).map((s) => `${s.desc} covered by ${s.obscuredBy}`),
  };
}

/** 2.1.1: interactive elements in `root` that the Tab walk never reached. */
async function unreachedByTab(page, walk, rootSelector = 'main') {
  // A roving-focus container (Radix tab list, radio group, toolbar) has
  // tabindex 0 but hands focus to its active item, so it counts as reached
  // when an element inside it was reached.
  return page.evaluate(([sel, reached]) => {
    const got = new Set(reached);
    return window.__wcag.interactiveInventory(sel)
      .filter((i) => {
        if (got.has(i.id)) return false;
        const el = document.querySelector(`[data-wcag-id="${i.id}"]`);
        return !Array.from(el.querySelectorAll('[data-wcag-id]')).some((d) => got.has(d.dataset.wcagId));
      })
      .map((i) => i.desc);
  }, [rootSelector, [...walk.reached]]);
}

/** 1.4.12: elements that clip text only once the spacing overrides are on. */
async function textSpacingClipping(page) {
  const before = new Set(await page.evaluate(() => window.__wcag.clippedNow()));
  const handle = await page.addStyleTag({ content: TEXT_SPACING_CSS });
  // Fixed wait: lets colours and layout settle; no DOM event marks the end.
  await page.waitForTimeout(100);
  const after = await page.evaluate(() => window.__wcag.clippedNow());
  const added = after.filter((id) => !before.has(id));
  const described = await page.evaluate(
    (ids) => ids.map((id) => window.__wcag.describe(document.querySelector(`[data-wcag-id="${id}"]`))),
    added,
  );
  await handle.evaluate((el) => el.remove());
  return described;
}

/** 2.5.8 via axe (wcag22aa target-size), on the current state. */
async function targetSizeViolations(page) {
  const results = await new AxeBuilder({ page }).withRules(['target-size']).analyze();
  return results.violations.flatMap((v) => v.nodes.map((n) => `${v.id}: ${n.target.join(' ')}`));
}

module.exports = {
  TEXT_SPACING_CSS,
  installHelpers,
  install,
  tabWalk,
  unreachedByTab,
  textSpacingClipping,
  targetSizeViolations,
};
