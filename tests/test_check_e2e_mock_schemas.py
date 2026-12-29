"""
scripts/check_e2e_mock_schemas.py (ST-54, EPIC-06, v9.21, BLG-QA-291): each
kind of drift fails, a correct mock passes, and known mismatches are honoured.
"""
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

_PATH = Path(__file__).parent.parent / "scripts" / "check_e2e_mock_schemas.py"
_spec = importlib.util.spec_from_file_location("check_e2e_mock_schemas", _PATH)
cms = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cms)

OPENAPI = yaml.safe_load("""
paths:
  /alerts/{id}:
    get:
      responses:
        200: {content: {application/json: {schema: {$ref: '#/components/schemas/Free'}}}}
  /alerts/latest:
    get:
      responses:
        '200': {$ref: '#/components/responses/Alert'}
        '401': {$ref: '#/components/responses/Missing'}
        '404': {content: {application/json: {schema: {$ref: '#/components/schemas/Error'}}}}
  /export:
    get:
      responses:
        '200': {content: {text/csv: {schema: {type: string}}}}
components:
  responses:
    Alert:
      content:
        application/json:
          schema:
            allOf:
              - $ref: '#/components/schemas/Ok'
              - type: object
                properties:
                  data:
                    type: object
                    required: [ticker]
                    properties:
                      ticker: {type: string}
                      market: {type: string, enum: [US, UK]}
                      price: {type: number, nullable: true}
                      count: {type: integer}
                      legs:
                        type: array
                        items: {type: object, properties: {qty: {type: number}}}
                      counts: {type: object, additionalProperties: {type: integer}}
  schemas:
    Ok: {type: object, required: [status], properties: {status: {type: string}, data: {}}}
    Error: {type: object, properties: {status: {type: string}, message: {type: string}}}
    Free: {type: object}
""")
GOOD = {"ticker": "AAPL", "market": "US", "price": None, "count": 3.0, "legs": [{"qty": 1}], "counts": {"any": 2}}


def _record(data, path="/alerts/latest", status=200, method="GET", raw=None):
    body = raw if raw is not None else json.dumps({"status": "ok", "data": data})
    return {"method": method, "path": path, "status": status, "body": body, "spec": "x.spec.js", "title": "t"}


def _found(*records):
    return sorted(cms.check_logs(OPENAPI, list(records))[0])


def test_a_download_is_checked_by_content_type_not_parsed():
    csv = {**_record(None, path="/export", raw="a,b"), "content_type": "text/csv; charset=utf-8"}
    assert _found(csv) == []
    assert _found({**csv, "content_type": "application/pdf"}) == [
        "GET /export 200 /: content type application/pdf not documented"]


def test_an_undefined_ref_is_a_mismatch_not_a_crash():
    assert _found(_record(None, status=401, raw="{}")) == [
        "GET /alerts/latest 401 /: openapi.yaml does not define #/components/responses/Missing"]


def test_the_status_guards_own_probe_routes_are_skipped():
    assert _found(_record(None, path="/guard-probe/positions/1", status=405, method="PATCH")) == []


def test_correct_mock_passes():
    assert _found(_record(GOOD)) == []


@pytest.mark.parametrize("change, expected", [
    ({"price": "12"}, "/data/price: expected number"),
    ({"count": 3.5}, "/data/count: expected integer"),
    ({"count": True}, "/data/count: expected integer"),
    ({"market": "EU"}, "/data/market: value not in enum"),
    ({"market": None}, "/data/market: null but not nullable"),
    ({"current_price": 1}, "/data/current_price: field not in schema"),
    ({"legs": [{"qty": 1}, {"quantity": 1}]}, "/data/legs/[]/quantity: field not in schema"),
    ({"legs": {}}, "/data/legs: expected array"),
    ({"counts": {"any": "2"}}, "/data/counts/*: expected integer"),
])
def test_each_kind_of_drift_fails(change, expected):
    assert _found(_record({**GOOD, **change})) == [f"GET /alerts/latest 200 {expected}"]


def test_missing_required_field_fails():
    assert _found(_record({"market": "US"})) == ["GET /alerts/latest 200 /data/ticker: required field missing"]


def test_unwrapped_envelope_fails():
    keys = _found(_record(None, raw=json.dumps(GOOD)))
    assert "GET /alerts/latest 200 /status: required field missing" in keys
    assert "GET /alerts/latest 200 /ticker: field not in schema" in keys


def test_literal_route_wins_over_parameter_route():
    assert _found(_record({"nope": 1}, path="/alerts/42")) == []
    assert len(_found(_record({**GOOD, "nope": 1}))) == 1


def test_undocumented_route_success_status_and_non_json_body_fail():
    assert _found(_record({}, path="/nope")) == ["GET /nope 200 /: route not in openapi.yaml"]
    assert _found(_record({}, status=201)) == ["GET /alerts/latest 201 /: status not documented"]
    assert _found(_record({}, raw="<html>")) == ["GET /alerts/latest 200 /: body is not JSON"]


def test_responses_without_a_json_schema_are_counted_not_failed():
    found, counts = cms.check_logs(OPENAPI, [_record({}, path="/export", raw="a,b"), _record({}, status=500)])
    assert found == {} and counts["skipped"] == 2


@pytest.mark.parametrize("raw", ["{}", "[]", '{"status": "ok"}', '{"status": "ok", "data": []}', '{"status": "ok", "data": null}'])
def test_an_empty_placeholder_is_counted_not_failed(raw):
    found, counts = cms.check_logs(OPENAPI, [_record(None, raw=raw)])
    assert found == {} and counts["placeholder"] == 1


def test_an_envelope_with_any_content_is_not_a_placeholder():
    assert _found(_record([{"ticker": "AAPL"}])) == ["GET /alerts/latest 200 /data: expected object"]


def test_error_body_is_checked_against_the_error_schema():
    assert _found(_record({}, status=404, raw='{"detail": "x"}')) == [
        "GET /alerts/latest 404 /detail: field not in schema"]


def _main(tmp_path, monkeypatch, record, known):
    (tmp_path / "openapi.yaml").write_text(yaml.safe_dump(OPENAPI))
    (tmp_path / "known.json").write_text(json.dumps(known))
    (tmp_path / "log.jsonl").write_text(json.dumps(record) + "\n")
    monkeypatch.setattr(cms, "OPENAPI_PATH", tmp_path / "openapi.yaml")
    monkeypatch.setattr(cms, "KNOWN_PATH", tmp_path / "known.json")
    return cms.main([str(tmp_path / "log.jsonl")])


def test_seeded_mismatch_fails_the_run_and_a_known_one_does_not(tmp_path, monkeypatch, capsys):
    drifted = _record({**GOOD, "nope": 1})
    key = "GET /alerts/latest 200 /data/nope: field not in schema"
    assert _main(tmp_path, monkeypatch, drifted, {}) == 1
    assert key in capsys.readouterr().out
    assert _main(tmp_path, monkeypatch, drifted, {key: "BLG-XX-TBD"}) == 0
    assert _main(tmp_path, monkeypatch, _record(GOOD), {key: "BLG-XX-TBD"}) == 0
    assert "no longer seen" in capsys.readouterr().out


def test_an_empty_log_fails(tmp_path, capsys):
    (tmp_path / "log.jsonl").write_text("")
    assert cms.main([str(tmp_path / "log.jsonl")]) == 1
