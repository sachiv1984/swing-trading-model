"""
The tax-year PDF builds with the installed reportlab (ST-50, BLG-TECH-27,
EPIC-05, v9.21). Written against 4.2.5 before the 5.x upgrade, so a layout or
encoding change in the library shows here.
"""
import base64
import re
import sys
import zlib
from pathlib import Path

import pytest
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import services.reports_service as reports_service  # noqa: E402
from services.reports_service import build_tax_year_pdf  # noqa: E402


def _trade(ticker, pnl, **extra):
    return {"ticker": ticker, "market": "US", "entry_date": "2025-05-01", "exit_date": "2025-06-02",
            "holding_days": 32, "entry_price_native": 1234.5, "exit_price_native": 1300.25, "shares": 2,
            "total_cost_gbp": 1900.1, "exit_proceeds_gbp": 2000.2, "realised_pnl_gbp": pnl, "pnl_pct": 5.27,
            "entry_fx_rate": 1.3, "exit_fx_rate": 1.31, "currency": "USD", "tags": ["momentum"], **extra}


def _report(trades):
    return {"tax_year_label": "2025/26", "generated_at": "2026-04-06T09:00:00", "trades": trades,
            "summary": {"total_realised_pnl": -1234.56, "total_gross_profit": 100.1, "total_gross_loss": -1334.66,
                        "win_rate": 50.0, "total_closed_trades": len(trades)}}


def _pages(pdf):
    """(page count, MediaBox, the text drawn, the colours set)."""
    assert pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF")
    drawn = b""
    for raw in re.findall(rb"stream\r?\n(.*?)endstream", pdf, re.S):
        raw = raw.strip()
        if raw.endswith(b"~>"):
            raw = base64.a85decode(raw[:-2])
        drawn += zlib.decompress(raw)
    text = " ".join(m.decode("latin-1") for m in re.findall(rb"\(((?:\\.|[^\\)])*)\) Tj", drawn))
    text = re.sub(r"\\([0-7]{3})", lambda m: bytes([int(m.group(1), 8)]).decode("cp1252"), text)
    return len(re.findall(rb"/Type /Page\b", pdf)), re.search(rb"/MediaBox \[(.*?)\]", pdf).group(1), text, drawn


def test_pdf_has_the_summary_the_trades_and_the_disclaimer():
    pages, box, text, drawn = _pages(build_tax_year_pdf(_report([
        _trade("NVDA", 100.1), _trade("GSK.L", -1334.66, entry_fx_rate=None, exit_fx_rate=None, tags=None)])))
    assert pages == 1
    assert [round(float(v)) for v in box.split()] == [0, 0, 842, 595]   # landscape A4
    # The title is drawn in pieces around "&", so compare it without spaces.
    joined = text.replace(" ", "")
    assert "TaxYearP&L—2025/26" in joined and "Thetax-yearP&Lreport" in joined
    for expected in ("£-1,234.56", "50.0%", "NVDA", "GSK.L", "1,234.5000", "£-1,334.66",
                     "1.3000", "—", "momentum", "Disclaimer:"):
        assert expected in text, expected
    for colour in (b".086275 .639216 .290196 rg", b".862745 .14902 .14902 rg"):   # profit green, loss red
        assert colour in drawn


@pytest.mark.parametrize("count, pages", [(0, 1), (120, 5)])
def test_empty_and_long_reports(count, pages):
    found, _, text, _ = _pages(build_tax_year_pdf(_report([_trade(f"T{i}", 1.0) for i in range(count)])))
    assert found == pages
    if count:
        assert text.count("Entry Date") == pages   # the header row repeats
        assert "T119" in text
    else:
        assert "No trades recorded in this tax year." in text


@pytest.mark.parametrize("tags", [
    ["breakout", "earnings-drift", "high-conviction"],
    ["a-single-tag-longer-than-the-whole-column"],
    ["R&D", "<early>", "momentum"],
])
def test_long_tags_wrap_inside_their_column(tags):
    """ST-69 (BLG-BE-254, v9.23)."""
    width = reports_service._TAGS_COL_MM * mm
    cell = reports_service._tags_cell(tags, width)
    cell.wrap(width - 12, 1000)
    lines = [" ".join(line[1]) if isinstance(line, tuple) else "".join(w.text for w in line.words)
             for line in cell.blPara.lines]
    assert len(lines) > 1
    assert all(stringWidth(line, "Helvetica", 7) <= width - 12 for line in lines), lines
    assert "".join(lines).replace(" ", "") == ",".join(tags)
    pages, _, text, _ = _pages(build_tax_year_pdf(_report([_trade("NVDA", 1.0, tags=tags)])))
    assert pages == 1 and "NVDA" in text


def test_a_trade_with_very_many_tags_does_not_stop_the_report():
    """A row taller than the page is split over two."""
    tags = [f"breakout-{i:03d}" for i in range(90)]
    pages, _, text, _ = _pages(build_tax_year_pdf(_report([_trade("NVDA", 1.0, tags=tags), _trade("GSK.L", 1.0)])))
    assert pages > 1
    assert "breakout-000" in text and "breakout-089" in text and "GSK.L" in text


@pytest.mark.parametrize("tags, shown", [(None, ""), ([], ""), (["momentum"], "momentum")])
def test_a_row_with_one_tag_or_none_is_unchanged(tags, shown):
    assert reports_service._tags_cell(tags, reports_service._TAGS_COL_MM * mm) == shown
