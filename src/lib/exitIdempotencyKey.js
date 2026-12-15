// ST-21 (BLG-BE-228, v9.19): the Exit dialog's idempotency_key
// (position_endpoints.md v2.26.0, POST /positions/{position_id}/exit).
//
// One key per dialog open, sent with every confirm from that open, so a retry
// after a lost response is recorded once: the backend replays a key it has
// already recorded (data_model.md DS-44). A new open gets a new key, so two
// genuine identical exits from separate opens are both recorded.

// crypto.randomUUID needs a secure context (the app is served over HTTPS);
// the fallback builds a version 4 UUID from getRandomValues.
export function newExitIdempotencyKey(cryptoImpl = typeof window !== "undefined" ? window.crypto : undefined) {
  const c = cryptoImpl;
  if (c && typeof c.randomUUID === "function") return c.randomUUID();
  const bytes = new Uint8Array(16);
  if (c && typeof c.getRandomValues === "function") {
    c.getRandomValues(bytes);
  } else {
    for (let i = 0; i < 16; i += 1) bytes[i] = Math.floor(Math.random() * 256);
  }
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

// The backend's detail for a confirm whose key already recorded a different
// exit (position_endpoints.md, 409).
const KEY_REUSED_PREFIX = "An exit was already recorded from this dialog";

// How a failed exit should be described:
//   "reused"    -- 409: this open's key already recorded a different exit
//   "certain"   -- any other 4xx: the backend wrote nothing for this request
//   "uncertain" -- a 5xx, a timeout or a dropped connection: it may have been recorded
export function exitFailureKind(error) {
  const status = error?.status;
  if (typeof status !== "number" || status < 400 || status >= 500) return "uncertain";
  const detail = error?.data?.detail;
  if (status === 409 && typeof detail === "string" && detail.startsWith(KEY_REUSED_PREFIX)) return "reused";
  return "certain";
}
