"""
ST-73 (EPIC-05, v9.22, BLG-QA-261): no workflow, .env file, Playwright config or render.yaml puts a
secret into a REACT_APP_* variable.

Create React App writes every REACT_APP_* value into the JavaScript it ships, so
whoever can load the site can read it. An Anthropic key was published that way until
v9.16. A variable is flagged when its value comes from `secrets.*`, or when its name
says it holds a key, token, secret, password or credential. The one allowed name may
take only the secret of the same name.

It reads one line at a time, so it does not see a secret written on the line after the
variable, or passed through another variable first, unless the name gives it away.

Failures name the file, line and variable, never the value.
"""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted([*(ROOT / ".github").rglob("*.y*ml"), *ROOT.glob(".env*"), ROOT / "playwright.config.js", ROOT / "render.yaml"])

# The only secret allowed into the bundle, with the reason. Add no third-party key.
ALLOWED = {
    "REACT_APP_API_KEY": "The app's own X-API-Key, which the browser must send. Known to be readable in the "
                         "bundle (docs/security/api_key_security_register.md, entry 6); the site and the API "
                         "are behind Cloudflare Access.",
}

NAME = re.compile(r"\bREACT_APP_[A-Z0-9_]+", re.I)
SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|PRIVATE", re.I)
SECRET_VALUE = re.compile(r"\bsecrets\s*[.\[]", re.I)
OWN_SECRET = re.compile(r"\$\{\{\s*secrets\.(REACT_APP_API_KEY)\s*\}\}")


def flagged(text):
    """(line number, variable) for each REACT_APP_ variable that carries a secret."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("#", "//")):
            continue
        for name in NAME.findall(line):
            if name in ALLOWED:
                # Its own secret, or no value at all.
                rest = OWN_SECRET.sub("", line).replace(name, "", 1)
                if SECRET_VALUE.search(rest) or re.search(r"[:=]\s*['\"]?[\w$-]", rest):
                    found.append((number, name))
            elif (SECRET_NAME.search(name) or SECRET_VALUE.search(line)):
                found.append((number, name))
    return found


def test_the_files_that_feed_the_build_are_all_read():
    names = {p.name for p in FILES}
    assert {"deploy.yml", ".env.production", ".env.staging", "playwright.config.js", "render.yaml"} <= names


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_no_secret_goes_into_the_frontend_bundle(path):
    assert flagged(path.read_text()) == [], "a REACT_APP_ value is published in the site's JavaScript"


def test_only_the_apps_own_key_is_allowed():
    assert list(ALLOWED) == ["REACT_APP_API_KEY"]


def test_putting_the_anthropic_key_back_into_deploy_fails():
    text = (ROOT / ".github/workflows/deploy.yml").read_text()
    line = "        REACT_APP_API_KEY: ${{ secrets.REACT_APP_API_KEY }}\n"
    assert line in text
    changed = text.replace(line, line + "        REACT_APP_ANTHROPIC_API_KEY: ${{ secrets.REACT_APP_ANTHROPIC_API_KEY }}\n", 1)
    assert {name for _, name in flagged(changed)} == {"REACT_APP_ANTHROPIC_API_KEY"}


@pytest.mark.parametrize("line", [
    "REACT_APP_FEED: ${{ secrets.FEED }}",
    "REACT_APP_FEED: ${{ secrets['FEED'] }}",
    'echo "REACT_APP_FEED=${{ secrets.FEED }}" >> .env',
    "REACT_APP_NEWS_TOKEN=abc",
    "- key: REACT_APP_NEWS_TOKEN",
    "REACT_APP_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}",
    "REACT_APP_API_KEY: ${{ secrets.REACT_APP_API_KEY || secrets.OTHER }}",
    "REACT_APP_API_KEY=abc",
    "REACT_APP_API_KEY_2=",
    "  REACT_APP_DB_PASSWORD: 'x',",
])
def test_each_form_is_flagged(line):
    assert flagged(line)


@pytest.mark.parametrize("line", [
    "REACT_APP_API_URL: /api", "REACT_APP_API_KEY: ${{ secrets.REACT_APP_API_KEY }}",
    "REACT_APP_API_KEY=", "# REACT_APP_ANTHROPIC_API_KEY was removed", "API_KEY: ${{ secrets.API_KEY }}"])
def test_safe_lines_are_not_flagged(line):
    assert flagged(line) == []
