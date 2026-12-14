import { useQuery } from "@tanstack/react-query";
import { api } from "../api/base44Client";

// ST-14 (BLG-FE-316, EPIC-02, v9.19): one query (key and fetch) per resource,
// so every Dashboard component reading GET /positions or GET /signals shares
// one request and one cache entry. The Positions and Signals pages already use
// these keys for the same data, so their writes (which invalidate "positions"
// or "signals") also refresh the Dashboard. Freshness comes from the app-wide
// staleTime in src/lib/query-client.js.
//
// GET /positions returns open positions only (position_endpoints.md).
// GET /signals with no parameters is the Dashboard's list; the Signals page
// uses ["signals", topN, lookbackDays], a separate entry under the same prefix.
export const POSITIONS_QUERY_KEY = ["positions"];
export const SIGNALS_QUERY_KEY = ["signals"];

export function usePositionsQuery() {
  return useQuery({ queryKey: POSITIONS_QUERY_KEY, queryFn: () => api.positions.list() });
}

export function useSignalsQuery() {
  return useQuery({ queryKey: SIGNALS_QUERY_KEY, queryFn: () => api.signals.list() });
}
