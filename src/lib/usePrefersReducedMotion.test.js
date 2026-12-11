import React, { act } from "react";
import { createRoot } from "react-dom/client";

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

// Minimal renderHook: mounts a component that stores the hook's value.
function renderHook(hook) {
  const result = { current: undefined };
  function Probe() { result.current = hook(); return null; }
  const el = document.createElement("div");
  const root = createRoot(el);
  act(() => root.render(React.createElement(Probe)));
  return { result, unmount: () => act(() => root.unmount()) };
}
import { usePrefersReducedMotion } from "./usePrefersReducedMotion";

function fakeMatchMedia(initial, { legacy = false } = {}) {
  const listeners = new Set();
  const mql = { matches: initial };
  if (legacy) {
    mql.addListener = (fn) => listeners.add(fn);
    mql.removeListener = (fn) => listeners.delete(fn);
  } else {
    mql.addEventListener = (_t, fn) => listeners.add(fn);
    mql.removeEventListener = (_t, fn) => listeners.delete(fn);
  }
  window.matchMedia = jest.fn(() => mql);
  return {
    set(v) { mql.matches = v; listeners.forEach((fn) => fn()); },
    count: () => listeners.size,
  };
}

describe("usePrefersReducedMotion", () => {
  const original = window.matchMedia;
  afterEach(() => { window.matchMedia = original; });

  test.each([[true], [false]])("starts from the current setting (%s)", (v) => {
    fakeMatchMedia(v);
    expect(renderHook(() => usePrefersReducedMotion()).result.current).toBe(v);
  });

  test.each([[false], [true]])("follows a change while mounted (legacy listener API: %s)", (legacy) => {
    const mm = fakeMatchMedia(false, { legacy });
    const { result, unmount } = renderHook(() => usePrefersReducedMotion());
    act(() => mm.set(true));
    expect(result.current).toBe(true);
    act(() => mm.set(false));
    expect(result.current).toBe(false);
    unmount();
    expect(mm.count()).toBe(0);
  });

  test("is false where matchMedia is unavailable", () => {
    window.matchMedia = undefined;
    expect(renderHook(() => usePrefersReducedMotion()).result.current).toBe(false);
  });
});
