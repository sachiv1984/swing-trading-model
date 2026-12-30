import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "../api/base44Client";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

// ST-11 (BLG-SPEC-244, v9.22; positions.md §Warning Strip): a check that could not
// run must not read as "no warning". A response that is not 2xx, or that has no
// `data` object, is a failure, so the query reports isError after its retry.
async function limitStatusOf(request) {
  const res = await request;
  if (!res.ok) throw new Error(`${res.url} returned ${res.status}`);
  const json = await res.json();
  const data = json?.data;
  if (!data || typeof data !== "object" || Array.isArray(data)) throw new Error(`${res.url} returned no data object`);
  return data;
}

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
