import { MutationObserver, QueryObserver } from "@tanstack/react-query";
import { QUERY_STALE_TIME_MS, createQueryClient, queryClientInstance } from "./query-client";

// ST-14 (BLG-FE-316, v9.19; Head of Engineering ruling 2026-12-11): 30 s
// staleTime app-wide; a successful useMutation write marks every query stale
// without refetching anything itself.

const flush = () => new Promise((r) => setTimeout(r, 0));

describe("query client defaults", () => {
  test("staleTime is 30 s; retry 1; no refetch on window focus (unchanged)", () => {
    expect(QUERY_STALE_TIME_MS).toBe(30000);
    const q = queryClientInstance.getDefaultOptions().queries;
    expect(q.staleTime).toBe(30000);
    expect(q.retry).toBe(1);
    expect(q.refetchOnWindowFocus).toBe(false);
  });

  test.each([
    ["just fetched", 0, false],
    ["29 s old", 29000, false],
    ["30.001 s old", 30001, true],
    ["5 minutes old", 300000, true],
  ])("data %s (%i ms) → stale %p", (_label, ageMs, stale) => {
    const client = createQueryClient();
    client.setQueryData(["positions"], [{ id: "p1" }], { updatedAt: Date.now() - ageMs });
    const observer = new QueryObserver(client, { queryKey: ["positions"], queryFn: () => [] });
    expect(observer.getCurrentResult().isStale).toBe(stale);
  });
});

describe("a successful write marks every query stale", () => {
  async function runMutation(client, mutationFn) {
    const m = new MutationObserver(client, { mutationFn });
    await m.mutate().catch(() => {});
    await flush();
  }

  test.each([
    ["positions", ["positions"]],
    ["a parameterised key", ["signals", 10, 7]],
    ["another page's key", ["home-portfolio-heat"]],
  ])("success → %s is invalidated", async (_label, key) => {
    const client = createQueryClient();
    client.setQueryData(key, { v: 1 });
    expect(client.getQueryState(key).isInvalidated).toBe(false);
    await runMutation(client, async () => "ok");
    expect(client.getQueryState(key).isInvalidated).toBe(true);
  });

  test.each([
    ["5 min (earnings)", 5 * 60 * 1000, false],
    ["Infinity", Infinity, false],
    ["'static'", "static", false],
    ["a function", () => 1000, false],
    ["10 s (shorter)", 10000, true],
    ["the default (unset)", undefined, true],
  ])("a query with its own staleTime of %s → invalidated %p", async (_label, staleTime, invalidated) => {
    const client = createQueryClient();
    const observer = new QueryObserver(client, {
      queryKey: ["morning-earnings", "AAA", "US"],
      queryFn: async () => ({ v: 1 }),
      ...(staleTime === undefined ? {} : { staleTime }),
    });
    const unsubscribe = observer.subscribe(() => {});
    await flush();
    await runMutation(client, async () => "ok");
    expect(client.getQueryState(["morning-earnings", "AAA", "US"]).isInvalidated).toBe(invalidated);
    unsubscribe();
  });

  test("a failed write leaves the cache fresh", async () => {
    const client = createQueryClient();
    client.setQueryData(["positions"], []);
    await runMutation(client, async () => {
      throw new Error("422");
    });
    expect(client.getQueryState(["positions"]).isInvalidated).toBe(false);
  });

  test("the write itself triggers no refetch of a query on screen (refetchType 'none')", async () => {
    const client = createQueryClient();
    const queryFn = jest.fn(async () => [{ id: "p1" }]);
    const observer = new QueryObserver(client, { queryKey: ["positions"], queryFn });
    const unsubscribe = observer.subscribe(() => {});
    await flush();
    expect(queryFn).toHaveBeenCalledTimes(1);
    await runMutation(client, async () => "ok");
    expect(queryFn).toHaveBeenCalledTimes(1);
    expect(client.getQueryState(["positions"]).isInvalidated).toBe(true);
    unsubscribe();
    // The next page to show it refetches: a new observer on an invalidated query fetches on mount.
    const again = new QueryObserver(client, { queryKey: ["positions"], queryFn });
    const unsubscribe2 = again.subscribe(() => {});
    await flush();
    expect(queryFn).toHaveBeenCalledTimes(2);
    unsubscribe2();
  });
});
