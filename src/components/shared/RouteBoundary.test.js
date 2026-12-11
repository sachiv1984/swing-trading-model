import { act, Component } from "react";
import { createRoot } from "react-dom/client";
import RouteBoundary, {
  ROUTE_FALLBACK_DELAY_MS,
  RouteFallback,
  RouteLoadErrorBoundary,
  isChunkLoadError,
  lazyPage,
} from "./RouteBoundary";

// ST-13 (BLG-FE-315, v9.19): navigation.md §Route Loading; polish-and-motion
// decision record §7 and the §9.3 timing table.

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

let container;
let root;

beforeEach(() => {
  container = document.createElement("div");
  document.body.appendChild(container);
  root = createRoot(container);
});

afterEach(() => {
  act(() => root.unmount());
  container.remove();
  jest.useRealTimers();
});

describe("isChunkLoadError", () => {
  const named = (name, message) => Object.assign(new Error(message), { name });
  test.each([
    ["webpack ChunkLoadError", named("ChunkLoadError", "Loading chunk 412 failed."), true],
    ["webpack named chunk", new Error("Loading chunk page-Positions failed.\n(error: http://x/static/js/page-Positions.1a2b.chunk.js)"), true],
    ["webpack CSS chunk", new Error("Loading CSS chunk 7 failed."), true],
    ["Chromium native import", new TypeError("Failed to fetch dynamically imported module: http://x/a.js"), true],
    ["Firefox native import", new TypeError("error loading dynamically imported module: http://x/a.js"), true],
    ["Safari native import", new TypeError("Importing a module script failed."), true],
    ["a page bug", new TypeError("Cannot read properties of undefined (reading 'map')"), false],
    ["an API error that mentions loading", new Error("Loading positions failed"), false],
    ["null", null, false],
    ["undefined", undefined, false],
    ["an error with no message", new Error(), false],
  ])("%s → %p", (_label, error, expected) => {
    expect(isChunkLoadError(error)).toBe(expected);
  });
});

describe("RouteFallback", () => {
  test("the delay is 200 ms (record §7)", () => {
    expect(ROUTE_FALLBACK_DELAY_MS).toBe(200);
  });

  test("renders nothing before 200 ms, then the skeleton", () => {
    jest.useFakeTimers();
    act(() => root.render(<RouteFallback />));
    expect(container.innerHTML).toBe("");

    act(() => jest.advanceTimersByTime(199));
    expect(container.innerHTML).toBe("");

    act(() => jest.advanceTimersByTime(1));
    const status = container.querySelector('[data-testid="route-fallback"]');
    expect(status).not.toBeNull();
    expect(status.getAttribute("role")).toBe("status");
    expect(status.getAttribute("aria-busy")).toBe("true");
    expect(status.getAttribute("aria-label")).toBe("Loading page");
  });

  test("page-shell shape: title bar, description line, three content blocks", () => {
    jest.useFakeTimers();
    act(() => root.render(<RouteFallback />));
    act(() => jest.advanceTimersByTime(ROUTE_FALLBACK_DELAY_MS));
    const blocks = [...container.querySelectorAll('[data-testid="route-fallback"] .animate-pulse')];
    expect(blocks.map((b) => b.className.match(/\bh-\d+\b/)[0])).toEqual(["h-8", "h-4", "h-32", "h-32", "h-32"]);
    expect(blocks[0].className).toMatch(/\bw-48\b/);
    expect(blocks[1].className).toMatch(/\bw-80\b/);
    // pulse stops under prefers-reduced-motion
    blocks.forEach((b) => expect(b.className).toMatch(/\bmotion-reduce:animate-none\b/));
  });

  test("unmounting before 200 ms (chunk arrived) never shows the skeleton and leaves no timer", () => {
    jest.useFakeTimers();
    act(() => root.render(<RouteFallback />));
    act(() => jest.advanceTimersByTime(150));
    act(() => root.render(<p>page</p>));
    expect(jest.getTimerCount()).toBe(0);
    act(() => jest.advanceTimersByTime(1000));
    expect(container.querySelector('[data-testid="route-fallback"]')).toBeNull();
  });
});

describe("RouteLoadErrorBoundary", () => {
  // The outer boundary stands in for whatever sits above the route boundary.
  class Outer extends Component {
    constructor(props) {
      super(props);
      this.state = { error: null };
    }
    static getDerivedStateFromError(error) {
      return { error };
    }
    render() {
      return this.state.error ? <p data-testid="outer">{this.state.error.message}</p> : this.props.children;
    }
  }
  const Throws = ({ error }) => {
    throw error;
  };
  const chunkError = Object.assign(new Error("Loading chunk 9 failed."), { name: "ChunkLoadError" });

  let consoleError;
  beforeEach(() => {
    consoleError = jest.spyOn(console, "error").mockImplementation(() => {});
  });
  afterEach(() => consoleError.mockRestore());

  test("a chunk failure shows the line and a Reload button in place of the page", () => {
    act(() =>
      root.render(
        <Outer>
          <RouteLoadErrorBoundary resetKey="/Positions">
            <Throws error={chunkError} />
          </RouteLoadErrorBoundary>
        </Outer>
      )
    );
    const box = container.querySelector('[data-testid="route-load-error"]');
    expect(box).not.toBeNull();
    expect(box.textContent).toContain("This page couldn't load.");
    expect(box.querySelector("button").textContent).toBe("Reload");
    expect(container.querySelector('[data-testid="outer"]')).toBeNull();
  });

  test("any other render error goes to the boundary above, unchanged", () => {
    act(() =>
      root.render(
        <Outer>
          <RouteLoadErrorBoundary resetKey="/Positions">
            <Throws error={new TypeError("page bug")} />
          </RouteLoadErrorBoundary>
        </Outer>
      )
    );
    expect(container.querySelector('[data-testid="route-load-error"]')).toBeNull();
    expect(container.querySelector('[data-testid="outer"]').textContent).toBe("page bug");
  });

  test("changing route clears the error and renders the new page", () => {
    act(() =>
      root.render(
        <RouteLoadErrorBoundary resetKey="/Positions">
          <Throws error={chunkError} />
        </RouteLoadErrorBoundary>
      )
    );
    expect(container.querySelector('[data-testid="route-load-error"]')).not.toBeNull();
    act(() =>
      root.render(
        <RouteLoadErrorBoundary resetKey="/Signals">
          <p data-testid="next-page">Signals</p>
        </RouteLoadErrorBoundary>
      )
    );
    expect(container.querySelector('[data-testid="route-load-error"]')).toBeNull();
    expect(container.querySelector('[data-testid="next-page"]')).not.toBeNull();
  });

  test("a navigation whose chunk fails keeps the line, even if a later render would succeed", () => {
    // A child that fails for React's first three renders (React 19 renders a
    // throwing tree again before the boundary takes over), then renders, stands in
    // for an import that is not cached as failed. Clearing the error on the commit
    // that caught it (comparing with the previous route) would render it a fourth
    // time and hide the failure: the v9.19 ST-13 review finding.
    let renders = 0;
    const FailsOnce = () => {
      renders += 1;
      if (renders <= 3) throw chunkError;
      return <p data-testid="page">page</p>;
    };
    act(() =>
      root.render(
        <RouteLoadErrorBoundary resetKey="/Help">
          <p>help</p>
        </RouteLoadErrorBoundary>
      )
    );
    act(() =>
      root.render(
        <RouteLoadErrorBoundary resetKey="/SystemStatus">
          <FailsOnce />
        </RouteLoadErrorBoundary>
      )
    );
    expect(container.querySelector('[data-testid="route-load-error"]')).not.toBeNull();
    expect(container.querySelector('[data-testid="page"]')).toBeNull();
  });

  test("the same route keeps showing the line (no retry loop)", () => {
    act(() =>
      root.render(
        <RouteLoadErrorBoundary resetKey="/Positions">
          <Throws error={chunkError} />
        </RouteLoadErrorBoundary>
      )
    );
    act(() =>
      root.render(
        <RouteLoadErrorBoundary resetKey="/Positions">
          <Throws error={chunkError} />
        </RouteLoadErrorBoundary>
      )
    );
    expect(container.querySelector('[data-testid="route-load-error"]')).not.toBeNull();
  });
});

describe("lazyPage", () => {
  let consoleError;
  beforeEach(() => {
    consoleError = jest.spyOn(console, "error").mockImplementation(() => {});
  });
  afterEach(() => consoleError.mockRestore());

  const chunkError = Object.assign(new Error("Loading chunk page-SystemStatus failed."), { name: "ChunkLoadError" });
  const flushAsync = () => act(async () => {
    await new Promise((r) => setTimeout(r, 0));
  });

  test("a page whose chunk failed loads when the user comes back to it (no reload needed)", async () => {
    const factory = jest
      .fn()
      .mockRejectedValueOnce(chunkError)
      .mockResolvedValueOnce({ default: () => <p data-testid="status-page">System Status</p> });
    const Page = lazyPage(factory);

    act(() => root.render(<RouteBoundary resetKey="/SystemStatus"><Page /></RouteBoundary>));
    await flushAsync();
    expect(container.querySelector('[data-testid="route-load-error"]')).not.toBeNull();
    expect(factory).toHaveBeenCalledTimes(1);

    act(() => root.render(<RouteBoundary resetKey="/Help"><p data-testid="help">help</p></RouteBoundary>));
    expect(container.querySelector('[data-testid="help"]')).not.toBeNull();
    expect(factory).toHaveBeenCalledTimes(1); // nothing retried while away

    act(() => root.render(<RouteBoundary resetKey="/SystemStatus"><Page /></RouteBoundary>));
    await flushAsync();
    expect(factory).toHaveBeenCalledTimes(2);
    expect(container.querySelector('[data-testid="status-page"]')).not.toBeNull();
    expect(container.querySelector('[data-testid="route-load-error"]')).toBeNull();
  });

  test("a page that loaded is not imported again", async () => {
    const factory = jest.fn().mockResolvedValue({ default: () => <p data-testid="p">ok</p> });
    const Page = lazyPage(factory);
    act(() => root.render(<RouteBoundary resetKey="/a"><Page /></RouteBoundary>));
    await flushAsync();
    act(() => root.render(<RouteBoundary resetKey="/b"><p>b</p></RouteBoundary>));
    act(() => root.render(<RouteBoundary resetKey="/a"><Page /></RouteBoundary>));
    await flushAsync();
    expect(container.querySelector('[data-testid="p"]')).not.toBeNull();
    expect(factory).toHaveBeenCalledTimes(1);
  });
});
