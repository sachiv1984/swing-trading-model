import { Component, Suspense, lazy, useEffect, useState } from "react";
import { Skeleton } from "../ui/skeleton";
import { Button } from "../ui/button";

// navigation.md §Route Loading (ST-13, BLG-FE-315, v9.19; polish-and-motion
// decision record §7, §9.3). Every routed page is a React.lazy chunk. One
// boundary sits around the routed content inside the Layout, so the sidebar
// and header are never suspended and the fallback is always in the same place.
//
// Navigations run as React transitions (HashRouter's default in React Router
// 7), so the previous page stays on screen while the next chunk loads and this
// fallback is not shown. It shows only where React has nothing else to show
// (first load or a deep link), and then only after ROUTE_FALLBACK_DELAY_MS, so
// a fast chunk never flashes a skeleton.

export const ROUTE_FALLBACK_DELAY_MS = 200;

export function RouteFallback({ delayMs = ROUTE_FALLBACK_DELAY_MS }) {
  const [visible, setVisible] = useState(delayMs <= 0);

  useEffect(() => {
    if (delayMs <= 0) return undefined;
    const id = setTimeout(() => setVisible(true), delayMs);
    return () => clearTimeout(id);
  }, [delayMs]);

  if (!visible) return null;

  // The pulse stops under prefers-reduced-motion (record §7).
  const block = "motion-reduce:animate-none";
  return (
    <div
      role="status"
      aria-busy="true"
      aria-label="Loading page"
      data-testid="route-fallback"
      className="space-y-6"
    >
      <div className="space-y-2">
        <Skeleton className={`h-8 w-48 ${block}`} />
        <Skeleton className={`h-4 w-80 max-w-full ${block}`} />
      </div>
      <Skeleton className={`h-32 w-full ${block}`} />
      <Skeleton className={`h-32 w-full ${block}`} />
      <Skeleton className={`h-32 w-full ${block}`} />
    </div>
  );
}

// webpack names a failed chunk request "ChunkLoadError" ("Loading chunk 123
// failed." / "Loading CSS chunk 123 failed.") in every browser. A native
// dynamic import (not used by this CRA build, kept for a future bundler)
// fails with "Failed to fetch dynamically imported module" (Chromium),
// "error loading dynamically imported module" (Firefox) or "Importing a
// module script failed" (Safari).
const CHUNK_ERROR_MESSAGE =
  /Loading (CSS )?chunk [\w-]+ failed|Failed to fetch dynamically imported module|error loading dynamically imported module|Importing a module script failed/i;

export function isChunkLoadError(error) {
  if (!error) return false;
  if (error.name === "ChunkLoadError") return true;
  return CHUNK_ERROR_MESSAGE.test(String(error.message ?? ""));
}

// Catches a page chunk that cannot load (offline, or a deploy removed it) and
// shows the record §7 line in the content area. Any other render error is
// rethrown to the next boundary up, so this boundary does not change how page
// bugs behave. The error clears when the route changes (resetKey differs from
// the key it was caught on), so the sidebar can still take the user to another
// page. The key is saved with the error, not compared with the previous
// props: a navigation that fails commits with a new resetKey, and comparing
// against the old one would clear the error on the same commit.
// Bumped each time a boundary clears a chunk failure on a route change.
// lazyPage retries a failed import only after a bump, so React's own
// immediate re-render of a failed page cannot start a retry loop.
let resetGeneration = 0;

export class RouteLoadErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { error: null, errorKey: null, caught: false };
  }

  static getDerivedStateFromError(error) {
    return { error, caught: true };
  }

  static getDerivedStateFromProps(props, state) {
    if (!state.error) return null;
    if (state.caught) return { caught: false, errorKey: props.resetKey };
    if (props.resetKey !== state.errorKey) return { error: null, errorKey: null };
    return null;
  }

  componentDidUpdate(prevProps, prevState) {
    if (prevState.error && !this.state.error) resetGeneration += 1;
  }

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;
    if (!isChunkLoadError(error)) throw error;
    return (
      <div
        role="alert"
        data-testid="route-load-error"
        className="flex flex-col items-start gap-3 py-12"
      >
        <p className="text-base text-app-fg">This page couldn't load.</p>
        <Button onClick={() => window.location.reload()}>Reload</Button>
      </div>
    );
  }
}

// React.lazy keeps a rejected import for good, so a page whose chunk failed
// once would stay broken until a reload even after the network is back.
// lazyPage makes a fresh lazy component once a boundary has cleared a failure
// (the user went to another route), so coming back requests the chunk again;
// webpack forgets a failed chunk, so the request is real. It never retries
// before that: React re-renders a failed page at once, and retrying there
// would loop while offline.
export function lazyPage(factory) {
  let failedAt = null;
  const load = () =>
    factory().catch((error) => {
      failedAt = resetGeneration;
      throw error;
    });
  let LazyComponent = lazy(load);
  function LazyPage(props) {
    if (failedAt !== null && resetGeneration > failedAt) {
      failedAt = null;
      LazyComponent = lazy(load);
    }
    return <LazyComponent {...props} />;
  }
  return LazyPage;
}

// resetKey is the route path (App.js passes useLocation().pathname). This file
// does not import the router itself so that Jest can load it (Jest 27 cannot
// resolve react-router-dom 7's package exports).
export default function RouteBoundary({ resetKey, children }) {
  return (
    <RouteLoadErrorBoundary resetKey={resetKey}>
      <Suspense fallback={<RouteFallback />}>{children}</Suspense>
    </RouteLoadErrorBoundary>
  );
}
