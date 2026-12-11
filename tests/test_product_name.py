"""One product name in the static files (v9.19 ST-01, BLG-UX-16, EPIC-01).

The browser-rendered places (sidebar and mobile brand, tab title) are covered
by tests/e2e/help-page.spec.js SC-HW-05 and browser-tab-title.spec.js. This
file covers what a browser test cannot reach cheaply: the pre-render
public/index.html title and description, public/404.html, and the PDF export
header written by ExportModal.js.

Name: "Momentum Trading Assistant" (Product Owner decision, 2026-12-10;
docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md §2).
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NAME = "Momentum Trading Assistant"
OLD = "Position Manager"


def _read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def test_index_html_title_and_description():
    html = _read("public/index.html")
    assert re.search(r"<title>\s*Momentum Trading Assistant\s*</title>", html)
    assert (
        'content="Momentum Trading Assistant: a daily checklist for one rules-based momentum strategy"'
        in html
    )


def test_404_html_title():
    assert re.search(r"<title>\s*Momentum Trading Assistant\s*</title>", _read("public/404.html"))


def test_pdf_export_header_uses_the_product_name():
    # Both PDF exports name the product through APP_TITLE (asserted equal to NAME
    # below): the Reports export header and title, and the Performance Analytics
    # print report (EPIC-01 PR review, 2026-12-11).
    src = _read("src/components/reports/ExportModal.js")
    assert "<p>${APP_TITLE} — Performance Report</p>" in src
    assert "<title>Performance Report - ${period} - ${APP_TITLE}</title>" in src
    analytics = _read("src/components/performance/AnalyticsSection.js")
    assert "<title>Performance Analytics Report - ${APP_TITLE}</title>" in analytics
    assert '<div class="subtitle">${APP_TITLE} •' in analytics


def test_layout_uses_the_shared_name():
    src = _read("src/Layout.js")
    assert NAME not in src
    assert src.count("{APP_TITLE}") == 2


def test_alert_email_footer_uses_the_product_name():
    src = _read("backend/services/alerts_service.py")
    assert f"{NAME} &mdash; automated alert." in src
    assert "Swing Trading Model" not in src


def test_app_title_constant():
    src = _read("src/lib/pageLabels.js")
    assert f'export const APP_TITLE = "{NAME}";' in src


@pytest.mark.parametrize(
    "rel",
    [
        "public/index.html",
        "public/404.html",
        "src/Layout.js",
        "src/components/reports/ExportModal.js",
    ],
)
def test_old_name_is_gone(rel):
    assert OLD not in _read(rel)
