#!/usr/bin/env python3
"""
Playwright Mock vs OpenAPI Schema Check (ST-54, EPIC-06, v9.21, BLG-QA-291).

Checks every API response the Playwright suite mocks against the response
schema in docs/reference/openapi.yaml, so a mock cannot keep a test green
after the real response changed.

Input: one or more JSONL logs written by tests/e2e/fixtures/api-status-guard.js
when API_MOCK_LOG=<file> is set. The log holds what each route.fulfill() call
returned, so shared fixtures and inline page.route() bodies are both covered.

What counts as a mismatch, for the response documented for that method, path
and status:
- a value of the wrong type, a null in a field that is not nullable, or a
  value outside the enum;
- a missing `required` field;
- a field the schema does not name, where the schema lists its properties and
  does not set `additionalProperties`. Without this rule a renamed field would
  pass, because most schemas declare no `required` list;
- a 2xx status, or a route, that openapi.yaml does not document.

Placeholders are counted, not checked: `{}`, `[]`, `{"status": "ok"}` and
`{"status": "ok", "data": <empty or null>}`. Specs answer the requests they do
not care about this way, and an empty body has no field that could drift.

What it cannot see: numeric ranges, string formats and patterns; responses
with no JSON schema (counted in the summary); undocumented 4xx/5xx statuses
(counted); a mock no test triggers; a page opened from browser.newContext().

Known mismatches live in tests/e2e/fixtures/mock-schema-known-mismatches.json,
keyed "METHOD /path STATUS pointer: kind", each with its backlog item. A listed
mismatch that no longer occurs in a full run is reported so it can be removed,
and does not fail the check.

Usage:
    API_MOCK_LOG=/tmp/mocks.jsonl npx playwright test
    python3 scripts/check_e2e_mock_schemas.py /tmp/mocks.jsonl [more.jsonl ...]

Exit code 0: no unlisted mismatch. Exit code 1: at least one, or no input.
"""
import json
import re
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
OPENAPI_PATH = REPO_ROOT / "docs" / "reference" / "openapi.yaml"
KNOWN_PATH = REPO_ROOT / "tests" / "e2e" / "fixtures" / "mock-schema-known-mismatches.json"

TYPE_CHECKS = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    # JSON has one number type: 3.0 is a valid integer, 3.5 is not.
    "integer": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v == int(v),
}


class UnresolvedRef(Exception):
    """openapi.yaml points at a component it does not define."""


def deref(spec: dict, node: dict) -> dict:
    while isinstance(node, dict) and "$ref" in node:
        target = spec
        for part in node["$ref"].lstrip("#/").split("/"):
            target = target.get(part) if isinstance(target, dict) else None
        if target is None:
            raise UnresolvedRef(node["$ref"])
        node = target
    return node


def merge(spec: dict, schema: dict) -> dict:
    """Resolve $ref and flatten allOf into one schema. Properties named by
    more than one member are combined, so an envelope's `data` keeps both the
    base definition and the specific one."""
    schema = deref(spec, schema)
    if "allOf" not in schema:
        return schema
    out = {k: v for k, v in schema.items() if k not in ("allOf", "properties", "required")}
    out["properties"], out["required"] = {}, []
    nullable = schema.get("nullable")
    for member in [*schema["allOf"], {k: schema[k] for k in ("properties", "required") if k in schema}]:
        m = merge(spec, member)
        for name, sub in (m.get("properties") or {}).items():
            have = out["properties"].get(name)
            out["properties"][name] = {"allOf": [have, sub]} if have else sub
        out["required"] += m.get("required") or []
        for k, v in m.items():
            if k not in ("properties", "required", "nullable"):
                out[k] = v
        if nullable is None and m.get("nullable"):
            nullable = True
    if nullable:
        out["nullable"] = True
    return out


def validate(spec: dict, schema: dict, value, pointer: str = "") -> list[str]:
    """Mismatches as "pointer: kind" strings. Array items share the pointer
    "[]", so one drifted field in a list is one mismatch."""
    schema = merge(spec, schema)
    where = pointer or "/"
    if value is None:
        if schema.get("nullable") or not schema.get("type") and "properties" not in schema and "oneOf" not in schema:
            return []
        return [f"{where}: null but not nullable"]
    for union in ("oneOf", "anyOf"):
        if union in schema:
            results = [validate(spec, option, value, pointer) for option in schema[union]]
            return [] if any(not r for r in results) else min(results, key=len)
    expected = schema.get("type") or ("object" if "properties" in schema else None)
    if expected and not TYPE_CHECKS[expected](value):
        return [f"{where}: expected {expected}"]
    problems = []
    if "enum" in schema and value not in schema["enum"]:
        problems.append(f"{where}: value not in enum")
    if isinstance(value, dict):
        props = schema.get("properties") or {}
        extra = schema.get("additionalProperties")
        problems += [f"{pointer}/{name}: required field missing"
                     for name in schema.get("required") or [] if name not in value]
        for name, sub in value.items():
            if name in props:
                problems += validate(spec, props[name], sub, f"{pointer}/{name}")
            elif isinstance(extra, dict):
                problems += validate(spec, extra, sub, f"{pointer}/*")
            elif extra is False or (extra is None and props):
                problems.append(f"{pointer}/{name}: field not in schema")
    elif isinstance(value, list) and "items" in schema:
        for item in value:
            problems += validate(spec, schema["items"], item, f"{pointer}/[]")
    return list(dict.fromkeys(problems))


def load_routes(spec: dict) -> list[tuple[str, str, re.Pattern, dict]]:
    """(METHOD, path, pattern, operation), literal paths before parameter ones."""
    routes = []
    for path, ops in (spec.get("paths") or {}).items():
        pattern = re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "/?$")
        for method, op in ops.items():
            if method in ("get", "post", "put", "patch", "delete"):
                routes.append((method.upper(), path, pattern, op))
    return sorted(routes, key=lambda r: r[1].count("{"))


def is_placeholder(body) -> bool:
    if isinstance(body, dict) and body.get("status") == "ok" and set(body) <= {"status", "data"}:
        body = body.get("data")
    return body is None or body == {} or body == []


def check_record(spec: dict, routes: list, record: dict) -> tuple[str, list[str]]:
    """("checked" | "placeholder" | "skipped", mismatch keys) for one logged mock response."""
    method, status = record["method"], str(record["status"])
    if record["path"].startswith("/guard-probe/"):
        # api-status-guard.spec.js probes routes that must not exist.
        return "skipped", []
    hit = next((r for r in routes if r[0] == method and r[2].match(record["path"])), None)
    if hit is None:
        # The browser's own preflight is not an app call.
        return ("skipped", []) if method == "OPTIONS" else (
            "checked", [f"{method} {record['path']} {status} /: route not in openapi.yaml"])
    prefix = f"{method} {hit[1]} {status} "
    responses = {str(k): v for k, v in hit[3].get("responses", {}).items()}
    if status not in responses:
        if status.startswith("2"):
            return "checked", [prefix + "/: status not documented"]
        return "skipped", []
    try:
        content = deref(spec, responses[status]).get("content") or {}
        return check_body(spec, content, record, prefix)
    except UnresolvedRef as error:
        return "checked", [f"{prefix}/: openapi.yaml does not define {error}"]


def check_body(spec: dict, content: dict, record: dict, prefix: str) -> tuple[str, list[str]]:
    media_type = (record.get("content_type") or "application/json").split(";")[0].strip().lower()
    if media_type != "application/json":
        # A download: only its content type is comparable.
        documented = media_type in content or not content
        return "skipped", [] if documented else [f"{prefix}/: content type {media_type} not documented"]
    schema = (content.get("application/json") or {}).get("schema")
    if schema is None:
        return "skipped", []
    try:
        body = json.loads(record["body"])
    except ValueError:
        return "checked", [prefix + "/: body is not JSON"]
    if is_placeholder(body):
        return "placeholder", []
    return "checked", [prefix + p for p in validate(spec, schema, body)]


def check_logs(spec: dict, records: list[dict]) -> tuple[dict[str, set[str]], dict[str, int]]:
    """({mismatch key: specs that mock it}, counts per outcome)."""
    routes = load_routes(spec)
    found: dict[str, set[str]] = {}
    counts = {"checked": 0, "placeholder": 0, "skipped": 0}
    for record in records:
        outcome, keys = check_record(spec, routes, record)
        counts[outcome] += 1
        for key in keys:
            found.setdefault(key, set()).add(record["spec"])
    return found, counts


def main(argv: list[str]) -> int:
    records = [json.loads(line) for name in argv for line in Path(name).read_text(encoding="utf-8").splitlines() if line]
    if not records:
        print("ERROR: no logged mock responses. Run the suite with API_MOCK_LOG=<file> and pass the file(s).")
        return 1
    spec = yaml.safe_load(OPENAPI_PATH.read_text(encoding="utf-8"))
    known = json.loads(KNOWN_PATH.read_text(encoding="utf-8")) if KNOWN_PATH.is_file() else {}
    found, counts = check_logs(spec, records)
    new = {k: v for k, v in sorted(found.items()) if k not in known}
    print(f"{len(records)} mocked responses: {counts['checked']} checked, {counts['placeholder']} empty placeholders, "
          f"{counts['skipped']} with no documented JSON schema. {len(found)} distinct mismatches, {len(found) - len(new)} known, {len(new)} new.")
    for key in sorted(set(known) - set(found)):
        print(f"  no longer seen (remove from {KNOWN_PATH.name} if this was a full run): {key}")
    if new:
        print("Playwright Mock vs OpenAPI Schema Check: FAILED")
        for key, specs in new.items():
            shown = sorted(specs)
            more = f" and {len(shown) - 3} more" if len(shown) > 3 else ""
            print(f"  - {key}\n      in {', '.join(shown[:3])}{more}")
        print("Correct the mock, or correct openapi.yaml if the API really returns this.")
        return 1
    print("Playwright Mock vs OpenAPI Schema Check: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
