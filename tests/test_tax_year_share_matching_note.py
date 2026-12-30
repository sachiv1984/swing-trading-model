"""The tax-year page, PDF and CSV carry the same share-matching statement.

ST-02 (EPIC-01, v9.22, BLG-FE-366); reports.md §Disclaimer Banner.
"""
import csv
import io
import re
from pathlib import Path

import pytest

from services.reports_service import _SHARE_MATCHING_NOTE, build_tax_year_csv, build_tax_year_pdf
from tests.test_tax_year_pdf import _pages, _report, _trade

ROOT = Path(__file__).resolve().parent.parent
TRADES = {"trades": [_trade("NVDA", 100.1, id="t-1")], "no trades": []}


def test_the_page_and_the_spec_hold_the_same_words():
    page = (ROOT / "src/components/performance/ReportViews.js").read_text(encoding="utf-8")
    assert re.search(r'const SHARE_MATCHING_NOTE =\s*"([^"]*)";', page).group(1) == _SHARE_MATCHING_NOTE
    for spec in ("docs/specs/frontend/pages/reports.md", "docs/specs/api_contracts/reports_endpoints.md"):
        assert _SHARE_MATCHING_NOTE in (ROOT / spec).read_text(encoding="utf-8"), spec


@pytest.mark.parametrize("trades", TRADES.values(), ids=TRADES.keys())
def test_the_pdf_and_csv_carry_it(trades):
    report = _report(trades)
    rows = list(csv.reader(io.StringIO(build_tax_year_csv(report))))
    assert rows[5] == ["Share Matching", _SHARE_MATCHING_NOTE]
    assert rows[6] == [] and rows[7][0] == "Trade ID"
    assert len(rows) == 8 + len(trades)

    _, _, text, _ = _pages(build_tax_year_pdf(report))
    squash = lambda value: re.sub(r"[\s\\]", "", value)
    drawn = squash(text)
    assert squash(_SHARE_MATCHING_NOTE) in drawn
    assert drawn.index("Disclaimer:") < drawn.index(squash(_SHARE_MATCHING_NOTE))
