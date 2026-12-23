import ExplainedMarker from "../ui/ExplainedMarker";
import { isOutsideRanking } from "../../lib/exitCondition";
import { outsideRankingExplanation } from "../../lib/monthEndRanking";

// positions.md §Month-End Ranking (ST-01, BLG-FEAT-105, v9.21). Display only.
export default function OutsideRankingMarker({ position }) {
  if (!isOutsideRanking(position)) return null;
  return (
    <ExplainedMarker
      description={outsideRankingExplanation(position)}
      testId={`outside-ranking-${position.ticker}`}
      className="min-h-[24px] text-xs font-medium text-app-warning whitespace-nowrap ring-amber-500"
    >
      Outside ranking
    </ExplainedMarker>
  );
}
