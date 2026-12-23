import { computeOpenR } from "../../lib/openR";
import { rColour } from "../../lib/tradeR";
import { formatR } from "../../lib/format";
import { cn } from "../../lib/utils";

// positions.md §Open R (ST-02, BLG-FEAT-106, v9.21): the value, or "—" with the
// reason it cannot be computed.
export default function OpenR({ position, className }) {
  const { value, reason } = computeOpenR(position);
  return (
    <span data-testid="open-r" className={cn("text-sm font-medium", rColour(value), className)}>
      {formatR(value)}
      {reason && <span className="block text-xs font-normal text-app-muted">{reason}</span>}
    </span>
  );
}
