import { MutationCache, QueryClient } from '@tanstack/react-query';

// ST-14 (BLG-FE-316, EPIC-02, v9.19; Head of Engineering ruling 2026-12-11):
// a query's data counts as fresh for 30 s, so returning to a page within that
// window shows the cached data with no repeat request. Explicit refreshes
// (a page's Retry or Refresh, invalidateQueries after a write) still refetch.
export const QUERY_STALE_TIME_MS = 30 * 1000;

// After any successful useMutation write, every query on the default
// freshness is marked stale, so the
// next page to show it refetches instead of trusting the 30 s window (e.g. the
// Dashboard's heat after an exit on Positions). refetchType 'none' adds no
// request on the page that wrote: its own invalidateQueries calls still choose
// what refetches there. Writes made with a bare apiFetch, outside useMutation,
// keep their own invalidation.
// A query that sets a longer staleTime of its own (the Dashboard's per-ticker
// earnings, 5 min; the ATR preview; the command palette's lists) keeps it: its
// data does not change with a write, and invalidating it would undo the
// request savings it was set for.
export function keepsDefaultFreshness(query) {
	const staleTime = query.options?.staleTime;
	return staleTime === undefined || (typeof staleTime === 'number' && staleTime <= QUERY_STALE_TIME_MS);
}

export function markAllStale(client) {
	return client.invalidateQueries({ refetchType: 'none', predicate: keepsDefaultFreshness });
}

export function createQueryClient() {
	const client = new QueryClient({
		mutationCache: new MutationCache({
			onSuccess: () => markAllStale(client),
		}),
		defaultOptions: {
			queries: {
				refetchOnWindowFocus: false,
				retry: 1,
				staleTime: QUERY_STALE_TIME_MS,
			},
		},
	});
	return client;
}

export const queryClientInstance = createQueryClient();
