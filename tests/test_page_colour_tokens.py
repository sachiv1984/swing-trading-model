"""Page colour token sweep check (ST-08, EPIC-03, v9.17, BLG-FE-265).

Extended to every file in `src/components/` by ST-34 (EPIC-02, v9.22, BLG-FE-288).

Acceptance criterion: no bare `text-white` remains in `src/pages/` or
`src/components/` outside coloured fills. A bare `text-white` renders white text in both themes, so on
the light theme's white cards and slate-100 page it disappears
(design_system.md §Semantic Colour Tokens; primary text is `text-app-fg`).

`text-white` is allowed in a class string only when one of these holds:
- the same string has a solid coloured fill (`bg-<hue>-500..900` or a
  `from-<hue>-500..900` gradient) that the text sits on;
- the string has a `dark:text-...` partner, so it is a light/dark pair;
- the fill is supplied from elsewhere on the same line (a `bg:` key in a
  config object, or a `cfg.bg`-style variable passed to `cn()`), by an inline
  `style={{ backgroundColor }}` on the next two lines, or by a
  template-literal expression in the same string.

Also checks, across the same files, that every class string with a dark-only surface or text class (`bg-slate-800/900`,
`text-slate-300/400`, a solid `bg-<hue>-900` without white text, 300/400-shade
hue text) has its light partner in the same string, unless the string makes its element a
container that is dark in both themes (the `dark` class). Limits: single-line string
literals only, and literals containing `${` are skipped; the light-theme axe
scans in `tests/e2e/accessibility-axe-scan.spec.js` are the rendered check.
"""

import pathlib
import re
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = sorted((ROOT / "src" / "pages").glob("*.js"))
# ST-34 (BLG-FE-288, EPIC-02, v9.22): every shared component, not a swept list.
COMPONENTS = sorted((ROOT / "src" / "components").rglob("*.js"))
SWEPT = PAGES + COMPONENTS

# White text whose coloured fill is on a parent element or a sibling string, which
# the line-based check below cannot see. {file: number of such strings}, so a new
# one in the same file still fails.
WHITE_ON_A_NEARBY_FILL = {
    # icon inside a gradient chip
    "analytics/Arc5ComplianceSection.js": 1, "analytics/CohortAnalysis.js": 1,
    "analytics/DisciplineComplianceSection.js": 1, "analytics/ExecutiveSummaryCards.js": 1,
    "analytics/KeyInsightsCard.js": 1, "analytics/RMultipleAnalysis.js": 3,
    "analytics/RMultipleDistribution.js": 1, "analytics/TagPerformance.js": 1,
    "analytics/UnderwaterChart.js": 1, "reports/ExportModal.js": 3,
    "analytics/MonthlyHeatmap.js": 3,  # text on a coloured tile
    "cash/CashManagementModal.js": 1,  # the button's fill is the next cn() argument
    "shared/ExitConditionPills.js": 1,  # PILL: every use sets backgroundColor
    "trades/EntryChecklist.js": 1,  # tick on the checked box
}

STRING = re.compile(r"""(["'`])((?:(?!\1)[^\n\\]|\\.)*?)\1""")
HUES = "emerald|green|rose|red|amber|yellow|cyan|blue|violet|purple|orange|sky|teal|indigo|pink|fuchsia|gray|slate"
FILL = re.compile(r"(?<![:\w-])(?:bg|from)-(?:" + HUES + r")-[5-9]00(?!/)")
FILL_ON_LINE = re.compile(r"""bg:\s*["']|\.bg\b|backgroundColor""")
BARE_TEXT_WHITE = re.compile(r"(?<![:\w-])text-white(?![\w-])")

# Dark-only values that need a light partner in the same string: dark slate
# surfaces, light slate text, solid dark hue fills (unless they carry white
# text, i.e. a coloured fill), and 300/400-shade hue text.
HUE = "emerald|green|rose|red|amber|yellow|cyan|blue|violet|purple|orange|sky|teal|indigo|pink|lime|fuchsia"
DARK_ONLY = re.compile(
    r"(?<![:\w/-])(?P<prop>text|bg|border|divide)-"
    r"(?P<val>slate-(?:[7-9]00|950)(?:/\d+)?|slate-[2-4]00|(?:" + HUE + r")-(?:[89]00|950|[34]00))(?![\w/-])"
)


def _line(src, pos):
    """The literal's line plus the two after it (an inline `style` fill sits there)."""
    start = src.rfind("\n", 0, pos) + 1
    end = pos
    for _ in range(3):
        nxt = src.find("\n", end + 1)
        end = len(src) if nxt == -1 else nxt
    return src[start:end]


def _strings(path):
    src = path.read_text()
    for m in STRING.finditer(src):
        yield src.count("\n", 0, m.start()) + 1, m.group(2), _line(src, m.start())


def test_pages_exist():
    assert len(PAGES) >= 20, "expected the routed pages under src/pages/"
    assert len(COMPONENTS) >= 100, "expected the shared components under src/components/"


def test_no_bare_text_white_outside_coloured_fills():
    offenders = []
    for path in SWEPT:
        for lineno, s, line in _strings(path):
            if not BARE_TEXT_WHITE.search(s):
                continue
            if FILL.search(s) or "dark:text-" in s or "${" in s or FILL_ON_LINE.search(line):
                continue
            offenders.append((path, f"{path.relative_to(ROOT)}:{lineno}: {s.strip()[:100]}"))
    root = ROOT / "src" / "components"
    counts = Counter(str(p.relative_to(root)) for p, _ in offenders if p.is_relative_to(root))
    allowed = {f for f, n in WHITE_ON_A_NEARBY_FILL.items() if counts[f] == n}
    offenders = [text for p, text in offenders if not (p.is_relative_to(root) and str(p.relative_to(root)) in allowed)]
    assert not offenders, (
        "Bare text-white outside a coloured fill (use text-app-fg, or a "
        "light/dark pair):\n" + "\n".join(offenders)
    )


def test_dark_only_classes_have_a_light_partner():
    offenders = []
    for path in SWEPT:
        for lineno, s, _ in _strings(path):
            toks = s.split()
            if len(toks) < 1 or "${" in s or "dark" in toks:
                continue
            dark_props = {
                re.sub(r"^dark:(?:[a-z-]+:)*", "", t).split("-")[0]
                for t in toks
                if t.startswith("dark:") and not re.match(r"^dark:[a-z-]+:", t)
            }
            for t in toks:
                m = DARK_ONLY.fullmatch(t)
                if not m or m.group("prop") in dark_props:
                    continue
                # Mid-tone text and fills that pass in both themes are not dark-only.
                if m.group("prop") == "text" and m.group("val").startswith("slate-") and m.group("val") >= "slate-700":
                    continue
                if m.group("prop") == "bg" and m.group("val") in {"slate-200", "slate-300", "slate-400"}:
                    continue
                if m.group("prop") in {"border", "divide"} and m.group("val") in {"slate-200", "slate-300", "slate-400"}:
                    continue
                hue_val = m.group("val").split("-")
                if hue_val[0] != "slate":
                    shade = int(hue_val[1])
                    if m.group("prop") == "bg" and (shade <= 400 or BARE_TEXT_WHITE.search(s) or len(toks) == 1):
                        continue  # light hue fills are not dark-only; a dark fill with white text, or a fill-only value (heatmap tile), is a coloured fill
                    if m.group("prop") == "text" and shade >= 800:
                        continue  # dark hue text is the light-theme half
                    if m.group("prop") in {"border", "divide"}:
                        continue  # hue borders are decorative, not text contrast
                offenders.append(f"{path.relative_to(ROOT)}:{lineno}: {t} in '{s.strip()[:90]}'")
    assert not offenders, (
        "Dark-only colour class without a light partner in a swept file (design_system.md "
        "§Light-Theme Colour Tokens rule 1):\n" + "\n".join(offenders)
    )


# design_system.md §Semantic Colour Tokens: pairs whose light and dark values are
# exactly a token's. Written out, they are a second copy of the token.
TOKEN_PAIRS = [
    ("text", "slate-600", "slate-400", "app-muted"), ("text", "slate-900", "white", "app-fg"),
    ("text", "rose-700", "rose-400", "app-negative"), ("text", "emerald-700", "emerald-400", "app-positive"),
    ("text", "amber-700", "amber-400", "app-warning"), ("border", "slate-200", "slate-700/50", "app-line"),
    ("divide", "slate-200", "slate-700/50", "app-line"), ("bg", "white", "slate-800/50", "app-raised"),
]


def test_components_use_the_token_not_its_pair():
    offenders = []
    for path in COMPONENTS:
        for lineno, s, _ in _strings(path):
            toks = s.split()
            for prop, light, dark, token in TOKEN_PAIRS:
                for variant in ("", "hover:", "placeholder:"):
                    if f"{variant}{prop}-{light}" in toks and f"dark:{variant}{prop}-{dark}" in toks:
                        offenders.append(f"{path.relative_to(ROOT)}:{lineno}: use {variant}{prop}-{token}")
    assert not offenders, "Light/dark pair that has a token (design_system.md):\n" + "\n".join(offenders)
