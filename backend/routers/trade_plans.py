"""
Trade Plans Router (DS-04 / ST-02)

CRUD endpoints for pre-trade reasoning documents.
Spec: docs/specs/api_contracts/trade_plan_endpoints.md v0.1
"""
import re
import db_pool
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from services.rate_limiter import _ai_limiter
from typing import Optional, List, Any
from datetime import timezone, datetime
from utils.checklist import count_unchecked_judgement_items
from services.health_service import record_red_flag_write_failure
from database import (
    get_portfolio,
    create_trade_plan,
    get_trade_plans,
    get_trade_plan_by_id,
    update_trade_plan,
    delete_trade_plan,
    get_trade_plans_by_position,
    ensure_trade_plans_table,
    ensure_si02_trade_plans_columns,
    ensure_strategy_version_at_entry_columns,
    ensure_triggered_by_price_alert_id_column,
    create_red_flag_event,
    ensure_red_flag_events_table,
    get_latest_snapshot,
    get_settings,
    get_trade_history,
    get_all_trade_plan_tags,
    bulk_tag_trade_plans,
    bulk_archive_trade_plans,
    bulk_delete_trade_plans,
)
from strategy_version_registry import get_current_strategy_version
from strategy_parameters import GRACE_PERIOD_DAYS, INITIAL_ATR_MULTIPLIER, PROFIT_ATR_MULTIPLIER

_DEFAULT_BULK_ARCHIVE_REASON = "Bulk archived via Trade Plans bulk-action toolbar"

# Tag Rules — journal_components.md §3/§4 (reused for trade_tags, ST-05 BLG-FEAT-52)
_TAG_MAX_LENGTH = 20
_TAG_MAX_COUNT = 10
_TAG_PATTERN = re.compile(r"^[a-z0-9-]+$")


def _validate_trade_tags(tags: Optional[List[str]]) -> List[str]:
    """Lowercase, alphanumeric+hyphen, max 20 chars, max 10 tags, deduped."""
    if not tags:
        return []
    validated: List[str] = []
    for tag in tags:
        clean = (tag or "").strip().lower()
        if clean and len(clean) <= _TAG_MAX_LENGTH and _TAG_PATTERN.match(clean) and clean not in validated:
            validated.append(clean)
    return validated[:_TAG_MAX_COUNT]

_SETUP_QUALITY_MIN_TRADES = 20

router = APIRouter(prefix="/trade-plans", tags=["Trade Plans"])


SETUP_TYPE_OPTIONS = {
    "Breakout",
    "Pullback to MA",
    "Momentum Continuation",
    "Mean Reversion",
    "Catalyst-driven",
    "Other",
}


class TradePlanCreate(BaseModel):
    ticker: str
    market: str
    position_id: Optional[str] = None
    setup_type: Optional[str] = None
    setup_thesis: Optional[str] = None
    entry_rationale: Optional[str] = None
    regime_context_at_entry: Optional[str] = None
    r_target: Optional[float] = None
    early_exit_conditions: Optional[str] = None
    confirmation_criteria: Optional[str] = None
    checklist_completed: bool = False
    checklist_items: list = []
    status: str = "draft"
    pre_entry_override_acknowledged: Optional[bool] = None
    thesis_feedback: Optional[str] = None
    # Pre-entry check inputs — persisted so they survive save/reload
    planned_quantity: Optional[int] = None
    planned_entry_price: Optional[float] = None
    planned_stop_price: Optional[float] = None
    # SI-02 DS-07 fields (frontend-passed)
    signal_id: Optional[str] = None
    risk_percent_used: Optional[float] = None
    pre_entry_validation_snapshot: Optional[Any] = None
    trade_tags: Optional[List[str]] = None
    idempotency_key: Optional[str] = None  # ST-03 (EPIC-01, v7.10): opt-in dedup key, see utils/idempotency.py
    # ST-12 (EPIC-03, v8.4, BLG-BE-70): frontend-passed, nullable -- set only when
    # setup_thesis/entry_rationale etc. were saved as-received from a prior
    # generate-plan response (see gemini_service.py's returned
    # model_version/prompt_version), not user-edited before save.
    thesis_model_version: Optional[str] = None
    thesis_prompt_version: Optional[str] = None
    # ST-01 (EPIC-01, v8.7, BLG-FEAT-84): optional manually-authored "what would
    # prove this thesis wrong?" field, trade_plan.md §5.1
    invalidation_condition: Optional[str] = None
    # ST-03 (EPIC-01, v8.7, BLG-BE-95): AI-origin flag, trade_plan.md §10.5
    is_ai_draft: Optional[bool] = None
    # ST-09 (EPIC-02, v8.8, BLG-BE-84): set only when this plan was created
    # via the alert-notification-to-trade-plan UI path; null for plans
    # created any other way. See data_model.md DS-15 for the reporting-
    # treatment decision (separate field, not a third trade_origin value).
    triggered_by_price_alert_id: Optional[str] = None


class TradePlanUpdate(BaseModel):
    position_id: Optional[str] = None
    setup_type: Optional[str] = None
    setup_thesis: Optional[str] = None
    entry_rationale: Optional[str] = None
    regime_context_at_entry: Optional[str] = None
    r_target: Optional[float] = None
    early_exit_conditions: Optional[str] = None
    confirmation_criteria: Optional[str] = None
    checklist_completed: Optional[bool] = None
    checklist_items: Optional[list] = None
    status: Optional[str] = None
    abandonment_reason: Optional[str] = None
    pre_entry_override_acknowledged: Optional[bool] = None
    thesis_feedback: Optional[str] = None
    planned_quantity: Optional[int] = None
    planned_entry_price: Optional[float] = None
    planned_stop_price: Optional[float] = None
    trade_tags: Optional[List[str]] = None
    thesis_model_version: Optional[str] = None
    thesis_prompt_version: Optional[str] = None
    invalidation_condition: Optional[str] = None
    is_ai_draft: Optional[bool] = None
    # ST-05 (EPIC-02, v9.16, BLG-FE-271): the plan form re-sends its dated
    # pre-entry result on edit (trade_plan.md v1.22 §5e). Object replaces the
    # stored snapshot; omitted leaves it unchanged. ST-29 (v9.20): an explicit
    # null clears it on a plan not linked to a position, the one exception to
    # the PUT null rule; a linked plan's snapshot is replace-only.
    pre_entry_validation_snapshot: Optional[Any] = None


class BulkTagRequest(BaseModel):
    ids: List[str]
    tags: List[str]


class BulkIdsRequest(BaseModel):
    ids: List[str]


def _get_portfolio_id():
    portfolio = get_portfolio()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return str(portfolio["id"])


def _serialize(plan: dict) -> dict:
    out = dict(plan)
    for k, v in out.items():
        if hasattr(v, "isoformat"):
            out[k] = v.isoformat()
    if "checklist_items" in out and not isinstance(out["checklist_items"], list):
        import json
        try:
            out["checklist_items"] = json.loads(out["checklist_items"])
        except Exception:
            out["checklist_items"] = []
    if "r_target" in out and out["r_target"] is not None:
        out["r_target"] = float(out["r_target"])
    return out


def _maybe_write_override_event(ticker: str, position_id=None, plan_id=None) -> None:
    try:
        ensure_red_flag_events_table()
        create_red_flag_event(
            event_type="pre_entry_override",
            ticker=ticker,
            position_id=str(position_id) if position_id else None,
            # ST-44 (BLG-BE-186, v9.21): plan_id lets the event follow the plan
            # to its position (database.link_override_events_to_position).
            context={
                "source": "trade_plan",
                "override_acknowledged": True,
                "plan_id": str(plan_id) if plan_id else None,
            },
        )
    except Exception as exc:
        record_red_flag_write_failure("pre_entry_override", ticker, exc)


def _unchecked_count(checklist_items) -> tuple:
    """(unchecked, total) for a saved checklist; (0, 0) when there is none.

    ST-12 (BLG-UX-19, v9.18; ESC-EXEC-20261126-01, judgement items only):
    items saved with "auto": true are system statuses (trade_plan.md v1.30
    §6.5: Position size checks, Stop level defined) that the trader cannot
    tick, so they are not counted. Their failures are recorded elsewhere
    (pre_entry_override). Legacy items have no "auto" key; their two system
    ids (heat_limit_checked, stop_defined) are not counted either.
    """
    # One rule with the rules-followed evidence (utils/checklist.py): the two
    # system ids also never count, so a pre-v9.18 plan re-saved with only the
    # old heat tick unticked writes no event.
    if not isinstance(checklist_items, list) or not checklist_items:
        return 0, 0
    return count_unchecked_judgement_items(checklist_items)


def _maybe_write_checklist_skipped_event(plan: dict, checklist_items) -> None:
    """ST-04 (BLG-BE-182, v9.13): a plan saved with a non-empty, incomplete
    checklist writes one checklist_skipped event, at most one per plan however
    often it is saved (ST-46, BLG-BE-189, v9.21; ruling DEL-20261224-01).
    Non-blocking: the plan is saved whether or not this write succeeds
    (red_flag_journal.md)."""
    unchecked, total = _unchecked_count(checklist_items)
    if unchecked == 0:
        return
    try:
        ensure_red_flag_events_table()
        create_red_flag_event(
            event_type="checklist_skipped",
            ticker=plan.get("ticker", ""),
            position_id=str(plan["position_id"]) if plan.get("position_id") else None,
            context={
                "source": "trade_plan",
                "plan_id": str(plan.get("id")) if plan.get("id") else None,
                "unchecked_items": unchecked,
                "total_items": total,
            },
            once_per_plan=True,
        )
    except Exception as exc:
        record_red_flag_write_failure("checklist_skipped", plan.get("ticker", ""), exc)


@router.post("", status_code=201)
def create_plan(body: TradePlanCreate):
    """POST /trade-plans — create a new trade plan.

    SI-02 DS-07: backend captures portfolio_value_at_entry and effective_settings_snapshot
    at creation time. signal_id, risk_percent_used, and pre_entry_validation_snapshot are
    frontend-passed and persisted without validation (nullable — may be absent from body).
    Spec: docs/specs/data_model/si02_data_schema.md §7
    """
    try:
        ensure_trade_plans_table()
        ensure_si02_trade_plans_columns()
        ensure_strategy_version_at_entry_columns()
        ensure_triggered_by_price_alert_id_column()
        portfolio_id = _get_portfolio_id()

        # ST-03 (BLG-BE-91, EPIC-02, v8.6): same active-status-requires-position
        # rule as update_plan() below -- a client could otherwise POST a new
        # plan with status='active' and no position_id, producing an
        # orphaned "active" plan from creation, not just via a later edit.
        if body.status == "active" and not body.position_id:
            raise HTTPException(
                status_code=400,
                detail="Cannot create a trade plan with status='active' without a position_id — an active plan must back a real position",
            )

        def _create():
            plan_data = body.dict()
            # ST-13 (BLG-QA-150, EPIC-04, v8.9): setup_type had no server-side
            # default -- any creation path other than the linked-watchlisted-
            # signal pre-population (TradePlan.js) saved null, undercounting
            # Arc 6/SI-02's future win_rate_by_setup_type analysis. "Other" is
            # already a canonical, live SETUP_TYPE_OPTIONS value (both here and
            # in the frontend dropdown) -- normalizing null/absent to it here
            # covers every creation path (frontend and direct API) at the
            # single choke point, with no new UI or enum value. Product Owner
            # decision (agent-mediated, §5.3): option (b).
            plan_data["setup_type"] = plan_data.get("setup_type") or "Other"
            plan_data["trade_tags"] = _validate_trade_tags(plan_data.get("trade_tags"))
            # ST-01 (EPIC-01, v8.0): stamp the active strategy version at creation time,
            # forward-only — no backfill of existing rows.
            plan_data["strategy_version_at_entry"] = get_current_strategy_version()

            # Capture portfolio_value_at_entry from latest snapshot
            try:
                snapshot = get_latest_snapshot(portfolio_id)
                plan_data["portfolio_value_at_entry"] = float(snapshot["total_value"]) if snapshot and snapshot.get("total_value") is not None else None
            except Exception:
                plan_data["portfolio_value_at_entry"] = None

            # Capture effective_settings_snapshot. ST-16 (BLG-BE-144, v9.12): the
            # stop parameters are the fixed strategy_rules.md §11 values
            # (backend/strategy_parameters.py, ruling (a), ESC-EXEC-20261006-01),
            # never the editable settings row, which no stop path reads. Only
            # default_risk_percent is a user setting.
            try:
                settings_list = get_settings()
                if settings_list:
                    s = settings_list[0]
                    plan_data["effective_settings_snapshot"] = {
                        "default_risk_percent": float(s["default_risk_percent"]) if s.get("default_risk_percent") is not None else None,
                        "atr_multiplier_initial": INITIAL_ATR_MULTIPLIER,
                        "atr_multiplier_trailing": PROFIT_ATR_MULTIPLIER,
                        "min_hold_days": GRACE_PERIOD_DAYS,
                        "captured_at": datetime.now(timezone.utc).isoformat(),
                    }
                else:
                    plan_data["effective_settings_snapshot"] = None
            except Exception:
                plan_data["effective_settings_snapshot"] = None

            plan = create_trade_plan(portfolio_id, plan_data)
            if body.pre_entry_override_acknowledged:
                _maybe_write_override_event(body.ticker, body.position_id, plan.get("id"))
            _maybe_write_checklist_skipped_event(plan, body.checklist_items)
            return {"status": "ok", "data": _serialize(plan)}

        if body.idempotency_key:
            from utils.idempotency import replay_or_create
            return replay_or_create(portfolio_id, "POST /trade-plans", body.idempotency_key, _create)
        return _create()
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.get("")
@db_pool.shared_reads()
def list_plans(
    status: Optional[str] = Query(default=None),
    ticker: Optional[str] = Query(default=None),
    cursor: Optional[str] = Query(default=None),
    limit: Optional[int] = Query(default=None, ge=1, le=200),
):
    """GET /trade-plans — list all trade plans, optionally filtered by status
    and/or ticker.

    cursor/limit (ST-17, BLG-BE-47 — canonical cursor pagination pattern):
    additive and opt-in. Omit both for the original unpaginated behaviour
    (full result set, unchanged response shape). Pass `limit` to paginate;
    the response then includes `next_cursor` (null when no further page) —
    pass it back as `cursor` to fetch the next page."""
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        if limit is not None:
            from utils.pagination import paginate_results
            try:
                rows = get_trade_plans(portfolio_id, status, ticker, cursor=cursor, limit=limit)
            except ValueError:
                return JSONResponse(status_code=400, content={"status": "error", "message": "invalid cursor"})
            page, next_cursor = paginate_results(rows, limit)
            return {"status": "ok", "data": [_serialize(p) for p in page], "next_cursor": next_cursor}
        plans = get_trade_plans(portfolio_id, status, ticker)
        return {"status": "ok", "data": [_serialize(p) for p in plans]}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.get("/by-position/{position_id}")
def list_plans_by_position(position_id: str):
    """GET /trade-plans/by-position/{position_id} — plans linked to a position."""
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        plans = get_trade_plans_by_position(position_id, portfolio_id)
        return {"status": "ok", "data": [_serialize(p) for p in plans]}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


# ST-08, EPIC-04, v6.1
@router.get("/setup-quality-score")
def get_setup_quality_score(ticker: str = Query(..., description="Ticker symbol")):
    """
    GET /trade-plans/setup-quality-score?ticker={ticker}

    Return a 0–100 setup quality score derived from closed trade history.
    Gate: returns gate_not_met when fewer than 20 closed trades exist.

    Score factors:
      - win_rate: % of closed trades where pnl > 0
      - average_pnl_pct: average pnl_pct across all closed trades
      - score: clamp(round(win_rate * 0.6 + max(average_pnl_pct, 0) * 0.4), 0, 100)

    Spec: stage4_backlog_slice.md#ST-08
    """
    try:
        portfolio = get_portfolio()
        if not portfolio:
            return {"status": "ok", "data": {"gate_not_met": True, "min_trades_required": _SETUP_QUALITY_MIN_TRADES, "current_trades": 0}}

        trades = get_trade_history(str(portfolio["id"]))
        closed = [t for t in trades if t.get("pnl") is not None]
        total = len(closed)

        if total < _SETUP_QUALITY_MIN_TRADES:
            return {
                "status": "ok",
                "data": {
                    "gate_not_met": True,
                    "min_trades_required": _SETUP_QUALITY_MIN_TRADES,
                    "current_trades": total,
                },
            }

        winning = [t for t in closed if float(t["pnl"]) > 0]
        win_rate = round(len(winning) / total * 100, 1)
        avg_pnl = round(sum(float(t.get("pnl_pct") or 0) for t in closed) / total, 2)

        raw_score = win_rate * 0.6 + max(avg_pnl, 0) * 0.4
        score = max(0, min(100, round(raw_score)))

        return {
            "status": "ok",
            "data": {
                "gate_not_met": False,
                "ticker": ticker.upper(),
                "score": score,
                "matching_trades": total,
                "win_rate": win_rate,
                "average_pnl_pct": avg_pnl,
                "score_explanation": (
                    f"Based on {total} closed trades: {win_rate}% win rate, "
                    f"{avg_pnl}% average return. "
                    f"Score = win_rate×0.6 + max(avg_return,0)×0.4."
                ),
            },
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.get("/tags")
def get_trade_plan_tags_endpoint():
    """GET /trade-plans/tags — unique trade-plan tags for autocomplete (ST-05 BLG-FEAT-52).

    Mirrors GET /positions/tags. Reads trade_plans.trade_tags only — data-independent
    from the existing position/journal tags (journal_components.md).
    Spec: docs/design/2026-07-08__release-v6.8/trade-tagging/ux_spec.md
    """
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        tags = get_all_trade_plan_tags(portfolio_id)
        return {"status": "ok", "data": tags}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


# IMPORTANT — router ordering: bulk-tag/bulk-archive/bulk MUST be declared
# before GET/PUT/DELETE /{plan_id} below, or FastAPI routes them to the
# wildcard handler with plan_id="bulk-tag"/"bulk-archive"/"bulk" (same
# constraint as alerts.py's /notifications/mark-all-read note).
@router.post("/bulk-tag")
def bulk_tag_plans_endpoint(request: BulkTagRequest):
    """
    POST /trade-plans/bulk-tag — add tags to each selected plan's trade_tags (union, not replace).
    Contract: trade_plan_endpoints.md §POST /trade-plans/bulk-tag
    ST-03 (BLG-FE-117, EPIC-03, v7.5).
    """
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        validated_tags = _validate_trade_tags(request.tags)
        result = bulk_tag_trade_plans(portfolio_id, request.ids, validated_tags)
        return {"status": "ok", "data": result}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": str(e)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.put("/bulk-archive")
def bulk_archive_plans_endpoint(request: BulkIdsRequest):
    """
    PUT /trade-plans/bulk-archive — abandon each selected plan (reuses the existing
    single-plan abandonment transition, trade_plan.md §8). Plans with status='active'
    are excluded (mirrors §8.1's single-item hide rule) and reported in `failed`
    with reason 'active_status_excluded'.
    Contract: trade_plan_endpoints.md §PUT /trade-plans/bulk-archive
    ST-03 (BLG-FE-117, EPIC-03, v7.5).
    """
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        result = bulk_archive_trade_plans(portfolio_id, request.ids, _DEFAULT_BULK_ARCHIVE_REASON)
        return {"status": "ok", "data": result}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": str(e)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.delete("/bulk")
def bulk_delete_plans_endpoint(request: BulkIdsRequest):
    """
    DELETE /trade-plans/bulk — delete each selected trade plan.
    Contract: trade_plan_endpoints.md §DELETE /trade-plans/bulk
    ST-03 (BLG-FE-117, EPIC-03, v7.5).
    """
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        result = bulk_delete_trade_plans(portfolio_id, request.ids)
        return {"status": "ok", "data": result}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": str(e)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.get("/{plan_id}")
def get_plan(plan_id: str):
    """GET /trade-plans/{id} — retrieve a single trade plan."""
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        plan = get_trade_plan_by_id(plan_id, portfolio_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Trade plan not found")
        return {"status": "ok", "data": _serialize(plan)}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.put("/{plan_id}")
def update_plan(plan_id: str, body: TradePlanUpdate):
    """PUT /trade-plans/{id} — update a trade plan.

    Abandonment rules (BLG-FEAT-21):
    - status='abandoned' requires abandonment_reason (400 if missing)
    - Cannot abandon a plan linked to an active (open) position (400)

    Active-status linkage rule (ST-03, BLG-BE-91, EPIC-02, v8.6):
    - status='active' requires a position_id (either already on the plan, or
      supplied in this same update) (400 if neither). 'active' means "this
      plan backs a live position" -- position_service.py::add_position()'s
      auto-link step is the only other code path that ever sets it, and it
      always sets position_id in the same write. Without this guard, a
      client could PUT status='active' directly with no position_id,
      producing an orphaned "active" plan the DB-level CHECK constraint
      (ensure_trade_plans_active_requires_position_constraint) exists to
      catch as a last resort -- this router-level check is the primary
      defense, giving a clear 400 instead of a raw constraint-violation 500.
    """
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        data = {k: v for k, v in body.dict().items() if v is not None}
        # ST-29 (BLG-FE-277, EPIC-05, v9.20; trade_plan.md §5e v1.37): the one named
        # exception to "null leaves it unchanged". An explicit null snapshot clears
        # the stored one on a plan not linked to a position (trade_plan_endpoints.md
        # v0.24). A linked plan's snapshot is the pre-entry evidence for that trade
        # (rules-followed reads it), so it is never cleared: replace-only (ruling
        # 2026-12-22). Omitted still leaves it unchanged.
        if "pre_entry_validation_snapshot" in body.model_fields_set and body.pre_entry_validation_snapshot is None:
            current = get_trade_plan_by_id(plan_id, portfolio_id)
            if current and not current.get("position_id") and not data.get("position_id"):
                data["pre_entry_validation_snapshot"] = None
        if "trade_tags" in data:
            data["trade_tags"] = _validate_trade_tags(data["trade_tags"])

        # ST-59 (BLG-BE-214, v9.23): closed and abandoned are final
        # (data_model.md Trade Plan Lifecycle). Re-sending the same status is allowed.
        if data.get("status"):
            stored = get_trade_plan_by_id(plan_id, portfolio_id)
            if stored and stored.get("status") in ("closed", "abandoned") and data["status"] != stored["status"]:
                raise HTTPException(status_code=400, detail=f"This plan is {stored['status']}; its status cannot change")

        if data.get("status") == "abandoned":
            if not data.get("abandonment_reason"):
                raise HTTPException(status_code=400, detail="abandonment_reason is required when status is 'abandoned'")
            existing = get_trade_plan_by_id(plan_id, portfolio_id)
            if not existing:
                raise HTTPException(status_code=404, detail="Trade plan not found")
            if existing.get("position_id"):
                from database import get_positions
                linked_positions = get_positions(portfolio_id, status="open")
                linked_ids = {str(p["id"]) for p in linked_positions}
                if str(existing["position_id"]) in linked_ids:
                    raise HTTPException(
                        status_code=400,
                        detail="Cannot abandon a trade plan linked to an active open position",
                    )

        if data.get("status") == "active" and not data.get("position_id"):
            existing = get_trade_plan_by_id(plan_id, portfolio_id)
            if not existing:
                raise HTTPException(status_code=404, detail="Trade plan not found")
            if not existing.get("position_id"):
                raise HTTPException(
                    status_code=400,
                    detail="Cannot set status='active' without a linked position_id — an active plan must back a real position",
                )

        # ST-05 (EPIC-02, v9.16, PR #2228 review): the edit form re-sends the stored
        # acknowledgement on every save, so write the override event only when the
        # stored value goes from not-true to true. A re-save of an already
        # acknowledged plan writes nothing (trade_plan_endpoints.md v0.23).
        was_acknowledged = False
        if body.pre_entry_override_acknowledged:
            before = get_trade_plan_by_id(plan_id, portfolio_id)
            was_acknowledged = bool(before) and before.get("pre_entry_override_acknowledged") is True

        plan = update_trade_plan(plan_id, portfolio_id, data)
        if not plan:
            raise HTTPException(status_code=404, detail="Trade plan not found")
        if body.pre_entry_override_acknowledged and not was_acknowledged:
            _maybe_write_override_event(plan.get("ticker", ""), plan.get("position_id"), plan_id)
        # Only an update that saves the checklist can skip it.
        if "checklist_items" in data:
            _maybe_write_checklist_skipped_event(plan, data["checklist_items"])
        return {"status": "ok", "data": _serialize(plan)}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


@router.delete("/{plan_id}")
def delete_plan(plan_id: str):
    """DELETE /trade-plans/{id} — delete a trade plan."""
    try:
        ensure_trade_plans_table()
        portfolio_id = _get_portfolio_id()
        deleted = delete_trade_plan(plan_id, portfolio_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Trade plan not found")
        return {"status": "ok", "message": "Trade plan deleted"}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


class GeneratePlanRequest(BaseModel):
    ticker: str
    market: str = "US"
    setup_type: Optional[str] = None
    signal_data: Optional[dict] = None
    planned_entry_price: Optional[float] = None
    planned_stop_price: Optional[float] = None
    planned_quantity: Optional[int] = None
    r_target: Optional[float] = None


_GENERATE_PLAN_LIMIT = 10  # ST-08 (EPIC-08, v7.8, BLG-SEC-21) — calls Claude directly, was previously unlimited


@router.post("/generate-plan")
def generate_plan(body: GeneratePlanRequest, http_request: Request):
    """POST /trade-plans/generate-plan — generate all plan fields from ticker + signal.

    Does not require a saved plan. Accepts form data and signal data in the request body.
    Returns all fields: setup_thesis, entry_rationale, confirmation_criteria,
    early_exit_conditions, r_target.

    Rate limit: 10 requests/minute/IP (ST-08, EPIC-08, v7.8, BLG-SEC-21) —
    calls Claude directly via services.gemini_service; was previously unlimited.
    """
    client_ip = http_request.client.host if http_request.client else "unknown"
    allowed, retry_after = _ai_limiter.is_allowed(
        f"generate-plan:{client_ip}", limit=_GENERATE_PLAN_LIMIT
    )
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"status": "error", "message": "Rate limit exceeded. Try again later."},
            headers={"Retry-After": str(retry_after)},
        )
    try:
        from services.gemini_service import generate_full_plan
        result = generate_full_plan(
            ticker=body.ticker,
            market=body.market,
            setup_type=body.setup_type,
            signal_data=body.signal_data,
            planned_entry_price=body.planned_entry_price,
            planned_stop_price=body.planned_stop_price,
            planned_quantity=body.planned_quantity,
            r_target=body.r_target,
        )
        return {"status": "ok", "data": result}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})

