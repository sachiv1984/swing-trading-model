import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "../api/base44Client";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

// ST-11 (BLG-SPEC-244, v9.22; positions.md §Warning Strip): a check that could not
// run must not read as "no warning". A response that is not 2xx, or whose `data` is
// not the expected kind, is a failure, so the query reports isError after its retry.
async function dataOf(request, kind, isKind) {
  const res = await request;
  if (!res.ok) throw new Error(`${res.url} returned ${res.status}`);
  const json = await res.json();
  const data = json?.data;
  if (!isKind(data)) throw new Error(`${res.url} returned no data ${kind}`);
  return data;
}

const limitStatusOf = (request) =>
  dataOf(request, "object", (d) => Boolean(d) && typeof d === "object" && !Array.isArray(d));

const STALE_TIME_MS = 2 * 60 * 1000;

// `failed`: the last answer was a failure. React Query puts a query with no data back
// to "pending" while it retries, so isError alone would drop the failed line, and look
// like "no warning", until the retry answers.
function withFailed(query) {
  return { ...query, failed: query.isError || (query.isPending && query.errorUpdateCount > 0) };
}

// One query for every reader of the drawdown check: the Positions page's review
// nudge and its warning strip share this key and this fetch.
export function useDrawdownStatus() {
  return withFailed(useQuery({
    queryKey: ["drawdown-status"],
    queryFn: () => limitStatusOf(apiFetch(`${API_BASE}/portfolio/drawdown-status`)),
    staleTime: STALE_TIME_MS,
  }));
}

export function useConcentrationStatus() {
  return withFailed(useQuery({
    queryKey: ["concentration-status"],
    queryFn: () => limitStatusOf(apiFetch(`${API_BASE}/portfolio/concentration-status`)),
    staleTime: STALE_TIME_MS,
  }));
}

// The trade plan summary of every in-grace position. ST-30 (BLG-BE-215, v9.20):
// ?all=true returns them all, not only those with 2 days or fewer, so GracePeriodView
// has the plan line for every row. It also stands in for GET /positions when that has
// no answer, so a failure of both is reported (ST-11, v9.22).
export function useGracePeriodAlerts() {
  return withFailed(useQuery({
    queryKey: ["gracePeriodAlerts", "all"],
    queryFn: () => dataOf(apiFetch(`${API_BASE}/positions/grace-period-alerts?all=true`), "array", Array.isArray),
    staleTime: 60000,
  }));
}
