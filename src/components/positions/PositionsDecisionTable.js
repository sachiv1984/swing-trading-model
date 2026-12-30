import { Fragment } from "react";
import { useIsMobile } from "../../hooks/use-mobile";
import { ChevronDown, ChevronRight } from "lucide-react";
import { currencyForMarket } from "../../lib/format";
import TrailingStopExplainerIcon from "./TrailingStopExplainerIcon";
import { DataTable, TableHeader, TableHead, TableBody, TableRow, TableCell } from "../ui/DataTable";
import { cn } from "../../lib/utils";
import OutsideRankingMarker from "./OutsideRankingMarker";
import OpenR from "./OpenR";
import {
  ActionNeeded,
  DetailItem,
  MarketPill,
  PnlPercent,
  PositionActions,
  PositionDetailGrid,
  PriceValue,
  StopDistance,
  StopValue,
} from "./PositionCells";

function ExpandChevron({ position, expanded, onToggle }) {
  return (
    <button
      type="button"
      onClick={() => onToggle(String(position.id))}
      aria-expanded={expanded}
      aria-controls={`position-detail-${position.id}`}
      aria-label={`Show details for ${position.ticker}`}
      data-testid="position-expand"
      className="inline-flex items-center justify-center h-8 w-8 rounded-lg text-app-muted hover:text-app-fg hover:bg-slate-100 dark:hover:bg-slate-800"
    >
      {expanded ? <ChevronDown className="w-4 h-4" aria-hidden="true" /> : <ChevronRight className="w-4 h-4" aria-hidden="true" />}
    </button>
  );
}

// ST-02 (BLG-FE-261, v9.17): the Table view below md (< 768 px) renders one
// decision card per position instead of the table, in the same urgency order
// and with the same leading fields (positions.md §Responsive Behavior; design
// record §4). Details opens the expanded row's grid (2 columns); the row's
// action buttons sit in the card footer, always visible, 44 × 44 px minimum.
function PositionDecisionCard({ position, expanded, highlighted, onToggle, drawdownActive, actionProps }) {
  const currency = currencyForMarket(position.market);
  const detailId = `position-detail-${position.id}`;
  return (
    <li
      data-position-id={position.id}
      data-testid="position-decision-card"
      data-highlighted={highlighted ? "true" : undefined}
      className={cn(
        "min-w-0 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50",
        highlighted && "ring-2 ring-cyan-500"
      )}
    >
      <div className="p-4 space-y-3">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-900 dark:text-white">{position.ticker}</span>
              <MarketPill market={position.market} />
            </div>
            <OutsideRankingMarker position={position} />
          </div>
          <ActionNeeded position={position} onConfirmSplit={actionProps?.onConfirmSplit} />
        </div>

        <dl className="grid grid-cols-3 gap-3">
          <DetailItem label="Price">
            <span className="text-slate-700 dark:text-slate-300">
              <PriceValue position={position} currency={currency} />
            </span>
          </DetailItem>
          <DetailItem label="Stop">
            <span className="text-app-negative font-medium">
              <StopValue position={position} currency={currency} />
            </span>
          </DetailItem>
          <DetailItem label="To stop">
            <StopDistance position={position} />
          </DetailItem>
        </dl>

        <div className="flex items-center justify-between gap-3">
          <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
            <div className="flex items-baseline gap-1.5">
              <span className="text-xs text-app-muted">P&amp;L</span>
              <PnlPercent position={position} />
            </div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xs text-app-muted">Open R</span>
              <OpenR position={position} />
            </div>
          </div>
          <button
            type="button"
            onClick={() => onToggle(String(position.id))}
            aria-expanded={expanded}
            aria-controls={detailId}
            aria-label={`Show details for ${position.ticker}`}
            data-testid="position-card-details"
            className="inline-flex items-center gap-1 min-h-[44px] px-3 rounded-lg text-sm text-app-muted hover:text-app-fg hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            {expanded ? <ChevronDown className="w-4 h-4" aria-hidden="true" /> : <ChevronRight className="w-4 h-4" aria-hidden="true" />}
            Details
          </button>
        </div>
      </div>

      {/* Details: the expanded row's grid, 2 columns; no animation (design record §3.2, §4) */}
      {expanded && (
        <div
          id={detailId}
          data-testid="position-detail"
          data-detail-for={position.ticker}
          className="border-t border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-800/20 px-4 py-3"
        >
          <PositionDetailGrid position={position} currency={currency} drawdownActive={drawdownActive} />
        </div>
      )}

      <div className="border-t border-slate-200 dark:border-slate-800 px-2 py-1" data-testid="position-card-actions">
        <PositionActions position={position} buttonClassName="h-11 w-11" {...actionProps} />
      </div>
    </li>
  );
}

// The Table view's body: the decision-first table, or decision cards below md
// (positions.md §Decision-First Table, §Responsive Behavior).
export default function PositionsDecisionTable({
  positions, expandedIds, onToggle, highlightedPositionId, drawdownActive,
  onEdit, onExit, onTrail, onRecheck, onTradePlan, onConfirmSplit,
}) {
  // ST-02 (BLG-FE-261, v9.17): below md the Table view renders decision cards.
  const isNarrow = useIsMobile();

  if (isNarrow) {
    return (
      <ul className="space-y-3" data-testid="position-decision-cards">
        {positions.map((position) => {
          const id = String(position.id);
          return (
            <PositionDecisionCard
              key={position.id}
              position={position}
              expanded={expandedIds.has(id)}
              highlighted={highlightedPositionId === id}
              onToggle={onToggle}
              drawdownActive={drawdownActive}
              actionProps={{
                onEdit: onEdit,
                onExit: onExit,
                onTrail: onTrail,
                onRecheck: onRecheck,
                onTradePlan: onTradePlan,
                onConfirmSplit: onConfirmSplit,
              }}
            />
          );
        })}
      </ul>
    );
  }

  return (
    // Narrower cells than the shared table's: nine columns fit a 1280px page.
    <DataTable className="[&_th]:px-3 [&_td]:px-3">
      <TableHeader>
        <TableHead className="w-12 px-3"><span className="sr-only">Details</span></TableHead>
        <TableHead>Ticker</TableHead>
        <TableHead>Price</TableHead>
        <TableHead title="Current trailing stop (computed)">
          <span className="inline-flex items-center gap-1">
            Stop
            <TrailingStopExplainerIcon />
          </span>
        </TableHead>
        <TableHead title="Distance from the price to the trailing stop, in R and %">To stop</TableHead>
        <TableHead className="text-right">P&amp;L %</TableHead>
        <TableHead className="text-right" title="Profit or loss since entry as a multiple of the initial risk (entry to initial stop)">Open R</TableHead>
        <TableHead>Action needed</TableHead>
        <TableHead>Actions</TableHead>
      </TableHeader>

      <TableBody>
        {positions.map((position) => {
          // ST-06 (BLG-FE-182): all cells below format via src/lib/format.js
          const currency = currencyForMarket(position.market);
          const id = String(position.id);
          const expanded = expandedIds.has(id);
          const highlighted = highlightedPositionId === id;

          return (
            <Fragment key={position.id}>
              <TableRow
                data-position-id={position.id}
                data-testid="position-row"
                data-highlighted={highlighted ? "true" : undefined}
                className={highlighted ? "ring-2 ring-cyan-500" : undefined}
              >
                <TableCell className="w-12 px-3">
                  <ExpandChevron position={position} expanded={expanded} onToggle={onToggle} />
                </TableCell>

                <TableCell>
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-slate-900 dark:text-white">
                      {position.ticker}
                    </span>
                    <MarketPill market={position.market} />
                  </div>
                  <OutsideRankingMarker position={position} />
                </TableCell>

                <TableCell className="text-slate-700 dark:text-slate-300">
                  <PriceValue position={position} currency={currency} />
                </TableCell>

                <TableCell className="text-app-negative font-medium">
                  <StopValue position={position} currency={currency} />
                </TableCell>

                <TableCell>
                  <StopDistance position={position} />
                </TableCell>

                <TableCell className="text-right">
                  <PnlPercent position={position} />
                </TableCell>

                <TableCell className="text-right">
                  <OpenR position={position} />
                </TableCell>

                <TableCell>
                  <ActionNeeded position={position} onConfirmSplit={onConfirmSplit} />
                </TableCell>

                <TableCell>
                  <PositionActions
                    position={position}
                    onEdit={onEdit}
                    onExit={onExit}
                    onTrail={onTrail}
                    onRecheck={onRecheck}
                    onTradePlan={onTradePlan}
                  />
                </TableCell>
              </TableRow>
              {/* Expanded row: no animation (design record §3.2) */}
              {expanded && (
                <tr
                  id={`position-detail-${position.id}`}
                  data-testid="position-detail"
                  data-detail-for={position.ticker}
                  className="bg-slate-50/60 dark:bg-slate-800/20"
                >
                  <td colSpan={9} className="px-6 py-4">
                    <PositionDetailGrid position={position} currency={currency} drawdownActive={drawdownActive} />
                  </td>
                </tr>
              )}
            </Fragment>
          );
        })}
      </TableBody>
    </DataTable>
  );
}
