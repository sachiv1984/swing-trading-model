import { useEffect, useState } from "react";

// ST-08 (EPIC-01, v9.19, BLG-FE-314): true while the OS asks for reduced motion.
// Unlike framer-motion's useReducedMotion (read once at mount), this follows a
// change made while the app is open. False where matchMedia is unavailable.
const QUERY = "(prefers-reduced-motion: reduce)";

function query() {
  return typeof window !== "undefined" && typeof window.matchMedia === "function"
    ? window.matchMedia(QUERY)
    : null;
}

export function usePrefersReducedMotion() {
  const [reduce, setReduce] = useState(() => !!(query() && query().matches));
  useEffect(() => {
    const mql = query();
    if (!mql) return undefined;
    const onChange = () => setReduce(mql.matches);
    onChange();
    if (mql.addEventListener) mql.addEventListener("change", onChange);
    else mql.addListener(onChange);
    return () => {
      if (mql.removeEventListener) mql.removeEventListener("change", onChange);
      else mql.removeListener(onChange);
    };
  }, []);
  return reduce;
}
