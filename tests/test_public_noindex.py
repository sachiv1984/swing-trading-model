"""ST-26 (BLG-SEC-49, v9.19): the front end asks search engines not to list it.

CRA copies public/ into build/ (robots.txt and 404.html verbatim; index.html
through html-webpack-plugin, which keeps meta tags), so these source checks
stand for the built site. The build output itself was checked at ST-26 and is
recorded in qa_evidence_EPIC-04.md. robots.txt under the project-site path is
not read by crawlers (BLG-SEC-50); the noindex tag is the working control.
"""

import re
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / "public"
NOINDEX = re.compile(r'<meta\s+name="robots"\s+content="noindex,\s*nofollow"\s*/?>', re.I)


def test_robots_txt_disallows_all_paths():
    lines = [l.strip() for l in (PUBLIC / "robots.txt").read_text().splitlines()
             if l.strip() and not l.strip().startswith("#")]
    assert lines == ["User-agent: *", "Disallow: /"]


def test_index_html_has_noindex_in_head():
    head = (PUBLIC / "index.html").read_text().split("</head>")[0]
    assert NOINDEX.search(head)


def test_404_html_has_noindex_in_head():
    head = (PUBLIC / "404.html").read_text().split("</head>")[0]
    assert NOINDEX.search(head)


def test_noindex_pattern_rejects_near_misses():
    for bad in ('<meta name="robots" content="index, follow">',
                '<meta name="robots" content="nofollow">',
                '<meta name="googlebot" content="noindex, nofollow">'):
        assert not NOINDEX.search(bad)
