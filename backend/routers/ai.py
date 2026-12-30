"""
AI Router

POST /ai/journal-summary      — Summarise trade journal notes via external LLM API.
POST /ai/daily-briefing       — Plain-English portfolio briefing + ordered action list.
POST /ai/chat                 — Stateless per-request AI trade advisor.
GET  /ai/claude-audit-log     — Query the immutable Claude API call audit trail.
GET  /ai/monthly-cost         — Current calendar month's Claude API spend total.
GET  /ai/monthly-cost-by-feature — Same, broken down by feature tag.

AI output is display-only and must NOT feed into any signal, scoring,
or recommendation pipeline. SRB-v1.7 CONDITIONALLY COMPLIANT.

Contract: docs/specs/api_contracts/ai_endpoints.md v1.7
"""

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Literal, Optional, List, Any
from datetime import date
from uuid import UUID
from database import fetch_journal_notes
from services.ai_service import summarise_journal_notes
from services.ai_audit_service import log_ai_summary_run, query_audit_log
from services.rate_limiter import _ai_limiter
from config import AI_DAILY_COST_THRESHOLD

# Per-endpoint rate limits (requests per minute per IP)
_DAILY_BRIEFING_LIMIT = 10
_CHAT_LIMIT = 30
_JOURNAL_SUMMARY_LIMIT = 10  # ST-08 (EPIC-08, v7.8, BLG-SEC-21) — calls Claude directly, was previously unlimited

router = APIRouter(prefix="/ai", tags=["AI"])


class JournalSummaryRequest(BaseModel):
    # ST-01 (BLG-BE-162, v9.12): trade_history.id is a UUID. Typed as int,
    # every request from Trade History failed with 422 before reaching the AI.
    # Integer IDs are now the ones rejected with 422.
    trade_ids: Optional[list[UUID]] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None


class JournalSummaryResponse(BaseModel):
    summary: Optional[str]
    trade_count: int
    model: Optional[str]
    cached: bool
    message: Optional[str]


@router.post("/journal-summary", response_model=JournalSummaryResponse)
def journal_summary(body: JournalSummaryRequest, request: Request):
    """
    Summarise entry/exit journal notes from closed trades.
    Accepts trade_ids or date_from/date_to range.
    Returns LLM-generated plain-text summary.
    AI output is display-only — not used in any calculation.

    Rate limit: 10 requests/minute/IP (ST-08, EPIC-08, v7.8, BLG-SEC-21) —
    calls Claude directly via services.ai_service; was previously unlimited.
    """
    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = _ai_limiter.is_allowed(
        f"journal-summary:{client_ip}", limit=_JOURNAL_SUMMARY_LIMIT
    )
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"status": "error", "message": "Rate limit exceeded. Try again later."},
            headers={"Retry-After": str(retry_after)},
        )
    if not body.trade_ids and not body.date_from and not body.date_to:
        return JSONResponse(
            status_code=422,
            content={"status": "error", "message": "Provide trade_ids or at least one of date_from / date_to."},
        )

    trade_ids = [str(t) for t in body.trade_ids] if body.trade_ids else None
    rows = fetch_journal_notes(
        trade_ids=trade_ids, date_from=body.date_from, date_to=body.date_to
    )

    notes = []
    for row in rows:
        if row.get("entry_note") and str(row["entry_note"]).strip():
            notes.append(str(row["entry_note"]).strip())
        if row.get("exit_note") and str(row["exit_note"]).strip():
            notes.append(str(row["exit_note"]).strip())

    result = summarise_journal_notes(notes)

    # Audit log — record every invocation (BLG-AI-01)
    try:
        log_ai_summary_run(
            trade_ids=trade_ids,
            date_from=body.date_from,
            date_to=body.date_to,
            trade_count=len(rows),
            model_version=result.get("model"),
            summary_text=result.get("summary"),
        )
    except Exception:
        pass  # Audit log failure must not block the summary response

    return JournalSummaryResponse(
        summary=result["summary"],
        trade_count=len(rows),
        model=result["model"],
        cached=False,
        message=result["message"],
    )


@router.get("/journal-summary/history")
def journal_summary_history(
    trade_id: Optional[UUID] = Query(default=None, description="Filter by trade ID (UUID)"),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
):
    """
    Query the AI journal summary audit log.

    Supports filtering by trade_id (array contains) and invoked_at date range.
    Returns audit records newest first — no summary text stored, only metadata.
    """
    records = query_audit_log(
        trade_id=str(trade_id) if trade_id else None,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
    )
    return {"ok": True, "data": {"records": records, "count": len(records)}}


@router.post("/check-daily-cost")
def check_daily_cost():
    """
    Check the previous UTC day's final Claude API spend, then today's
    (claude_audit_log), against the configured threshold. Sends a Telegram
    alert for each day over it, at most once per day (previous day: ST-41,
    BLG-OPS-186, v9.14). Called every 6 hours by
    .github/workflows/ai-daily-cost-check.yml (ST-06, BLG-OPS-183, v9.12).

    A failed cost query returns 503 with status "error" so the workflow's
    curl -f step fails (ST-28, BLG-OPS-187, v9.13).
    """
    from services.gemini_service import check_and_alert_daily_cost
    result = check_and_alert_daily_cost(threshold_usd=AI_DAILY_COST_THRESHOLD)
    if result.get("status") == "error":
        return JSONResponse(status_code=503, content=result)
    return result


@router.post("/check-endpoint-anomalies")
def check_endpoint_anomalies():
    """
    Run the per-endpoint cost/latency anomaly check (ST-54/ai_endpoint_anomaly_service.py)
    across the 6 AI-invoking endpoints and send a Telegram alert if any fire.
    Intended to be called by a daily scheduler (GitHub Actions cron —
    .github/workflows/ai-endpoint-anomaly-check.yml).

    Cost and latency are both checked against real claude_audit_log data
    (recent 24h vs trailing 7-day baseline, per endpoint) — latency via the
    latency_ms column added in ST-13 (BLG-OPS-161, EPIC-02, v9.5);
    `latency_data_source` in the response reports which source was actually
    used. ST-09 (BLG-OPS-151, EPIC-03, v9.4).
    """
    from services.ai_endpoint_anomaly_service import run_scheduled_anomaly_check
    return run_scheduled_anomaly_check()


class AppNote(BaseModel):
    """Code-written text about an AI field (ST-08, BLG-UX-07, v9.21)."""
    kind: Literal["stop_time", "stop_breach", "ticker_outside_context", "withheld"]
    text: str


class DailyBriefingResponse(BaseModel):
    summary: Optional[str]
    summary_notes: List[AppNote] = []
    actions: List[Any]
    generated_at: str
    advisory: bool
    model: Optional[str] = None
    error: Optional[str] = None


@router.post("/daily-briefing", response_model=DailyBriefingResponse)
def daily_briefing(request: Request):
    """
    Assemble live portfolio context and call the briefing model (ai_models.CLAUDE_SONNET_4_6) to produce a
    plain-English daily briefing with an ordered action list.
    Advisory-only — SRB-v1.7. Not integrated with trade execution.
    Rate limit: 10 requests/minute/IP. Contract: docs/specs/api_contracts/ai_endpoints.md v1.5
    """
    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = _ai_limiter.is_allowed(
        f"daily-briefing:{client_ip}", limit=_DAILY_BRIEFING_LIMIT
    )
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"status": "error", "message": "Rate limit exceeded. Try again later."},
            headers={"Retry-After": str(retry_after)},
        )
    from services.ai_service import generate_daily_briefing
    return generate_daily_briefing()


class ChatRequest(BaseModel):
    question: str
    context: Optional[dict] = None


class ChatResponse(BaseModel):
    response: str
    response_notes: List[AppNote] = []
    advisory: bool
    model: Optional[str] = None
    # ST-22 (BLG-FE-208, v9.13): present only for a model answer that can be rated.
    answer_id: Optional[str] = None


class ChatRatingRequest(BaseModel):
    rating: Literal["useful", "not_useful"]


@router.post("/chat", response_model=ChatResponse)
def ai_chat_endpoint(body: ChatRequest, request: Request):
    """
    Stateless per-request AI trade advisor grounded in live portfolio and signal state.
    No session memory is stored or returned across calls.
    Advisory-only — SRB-v1.7. Not integrated with trade execution.
    Rate limit: 30 requests/minute/IP. Contract: docs/specs/api_contracts/ai_endpoints.md v1.5
    """
    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = _ai_limiter.is_allowed(
        f"chat:{client_ip}", limit=_CHAT_LIMIT
    )
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"status": "error", "message": "Rate limit exceeded. Try again later."},
            headers={"Retry-After": str(retry_after)},
        )
    from services.ai_service import ai_chat
    return ai_chat(question=body.question, context_opts=body.context)


@router.post("/chat/{answer_id}/rating", status_code=201)
def rate_chat_answer_endpoint(answer_id: UUID, body: ChatRatingRequest):
    """
    Rate one AI chat answer useful or not useful, once (ST-22, EPIC-03, v9.13,
    BLG-FE-208). 201 with the stored rating; 409 with the existing rating if
    the answer was already rated (not overwritten); 404 if no rateable chat
    answer has that id. Feeds the Response Acceptance Rate
    (metrics_definitions.md § AI Chat Engagement); changes nothing else.
    Contract: docs/specs/api_contracts/ai_endpoints.md §POST /ai/chat/{answer_id}/rating
    """
    from services.ai_service import rate_chat_answer
    result = rate_chat_answer(str(answer_id), body.rating)
    if result is None:
        return JSONResponse(status_code=404, content={"status": "error", "message": "Chat answer not found."})
    data = {k: result[k] for k in ("answer_id", "rating", "rated_at")}
    if not result["created"]:
        return JSONResponse(
            status_code=409,
            content={"status": "error", "message": "This answer has already been rated.", "data": data},
        )
    return {"status": "ok", "data": data}


@router.get("/claude-audit-log")
def get_claude_audit_log(
    limit: int = Query(default=50, ge=1, le=200),
    endpoint: str = Query(default=None, description="Filter to an exact endpoint value, e.g. 'POST /ai/daily-briefing'"),
    date_from: str = Query(default=None, description="Inclusive lower bound, YYYY-MM-DD, applied to generated_at"),
    date_to: str = Query(default=None, description="Inclusive upper bound, YYYY-MM-DD, applied to generated_at"),
):
    """
    Query the Claude API audit trail (claude_audit_log table).
    Returns the most recent Claude API call records, newest first.
    Intended for cost review and compliance monitoring.
    AI-generated content is NOT included — audit metadata only.

    ST-11 (BLG-BE-51, v7.0): optional `endpoint` and `date_from`/`date_to`
    filters — independently or combined with each other and with `limit`.
    Omitting all three preserves the original unfiltered behaviour.
    """
    from database import query_claude_audit_log
    records = query_claude_audit_log(limit=limit, endpoint=endpoint, date_from=date_from, date_to=date_to)
    return {"ok": True, "data": {"records": records, "count": len(records)}}


@router.get("/monthly-cost")
def get_monthly_cost():
    """
    Return the current calendar month's Claude API spend total.

    Read-only, no side effects (unlike POST /ai/check-daily-cost, which sends
    a Telegram alert as a side effect and is not suitable for a page-load
    fetch). Source: claude_audit_log, the immutable Claude API call audit
    trail. Claude is the only AI provider integrated in this codebase.

    ST-07 (EPIC-07, v7.6, BLG-FEAT-77 — reframed per ESC-EXEC-20260720-01).
    Contract: docs/specs/api_contracts/ai_endpoints.md#GET /ai/monthly-cost
    """
    from database import get_monthly_claude_cost
    result = get_monthly_claude_cost()
    return {"status": "ok", "data": result}


@router.get("/monthly-cost-by-feature")
def get_monthly_cost_by_feature():
    """
    Return the current calendar month's Claude API spend, broken down by
    feature (the claude_audit_log `endpoint` tag — e.g. "POST /ai/daily-briefing",
    "POST /ai/chat", "POST /trade-plans/generate-plan").

    Read-only, no side effects. Extends GET /ai/monthly-cost (single total)
    with a per-feature breakdown.

    ST-14 (BLG-OPS-96, EPIC-03, v9.3).
    Contract: docs/specs/api_contracts/ai_endpoints.md#GET /ai/monthly-cost-by-feature
    """
    from database import get_monthly_claude_cost_by_feature
    return {"status": "ok", "data": {"features": get_monthly_claude_cost_by_feature()}}


@router.get("/spend-trend")
def get_spend_trend():
    """
    Return Claude API spend for the last 6 release cycles, oldest to
    newest, for the Settings page's AI spend trend chart.

    Read-only. Source: claude_audit_log (existing data, no new collection),
    bucketed by release-cycle date windows parsed from
    docs/product/changelog.md's version headings. Renders whatever cycles
    exist if fewer than 6 are available -- no zero-padding.

    ST-06 (EPIC-06, v7.8, BLG-FEAT-82).
    Contract: docs/specs/api_contracts/ai_endpoints.md#GET /ai/spend-trend
    """
    from services.ai_spend_trend_service import get_ai_spend_trend
    return {"status": "ok", "data": get_ai_spend_trend()}


@router.get("/spend-trend-by-feature")
def get_spend_trend_by_feature():
    """
    Return Claude API spend for the last 6 release cycles, oldest to
    newest, broken down by feature within each cycle -- combines
    GET /ai/monthly-cost-by-feature's per-feature grouping with
    GET /ai/spend-trend's multi-cycle window, so "is feature X's spend
    trending up" is answerable without manually cross-referencing both.

    Read-only. Same data source and cycle-boundary parsing as
    GET /ai/spend-trend (claude_audit_log, docs/product/changelog.md).

    ST-06 (BLG-OPS-153, EPIC-02, v9.5).
    Contract: docs/specs/api_contracts/ai_endpoints.md#GET /ai/spend-trend-by-feature
    """
    from services.ai_spend_trend_service import get_ai_spend_trend_by_feature
    return {"status": "ok", "data": get_ai_spend_trend_by_feature()}
