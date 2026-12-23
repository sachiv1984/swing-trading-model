// Open R on Positions (ST-02, BLG-FEAT-106, v9.21). Specs: positions.md §Open R;
// metrics_definitions.md §Open R. The value is GET /positions `open_r`, computed on
// the server from unrounded native prices; this adds the reason when there is none.
import { isSplitPending } from "./exitCondition";

const unavailable = (reason) => ({ value: null, reason });

export function computeOpenR(position) {
  const { entry_price: entry, initial_stop: stop, open_r: openR } = position || {};
  if (isSplitPending(position)) return unavailable("Split to confirm");
  if (openR != null) return { value: openR, reason: null };
  if (!(stop > 0)) return unavailable("No initial stop");
  if (stop >= entry) return unavailable("Stop at or above entry");
  return unavailable("No price");
}
