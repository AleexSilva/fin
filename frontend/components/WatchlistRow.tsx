import { formatPercent, formatUsd } from "@/lib/format";
import { changePercent, type PricePoint } from "@/lib/prices";
import type { PriceUpdate } from "@/lib/types";

import { Sparkline } from "./Sparkline";

const FLASH = { up: "flash-up", down: "flash-down", flat: "" } as const;

interface Props {
  ticker: string;
  update?: PriceUpdate;
  history: PricePoint[];
  selected: boolean;
  onSelect: () => void;
  onRemove: () => void;
}

/**
 * One watchlist line. The price cell is keyed by the update timestamp so each
 * new tick remounts it and restarts the CSS flash animation.
 */
export function WatchlistRow({ ticker, update, history, selected, onSelect, onRemove }: Props) {
  const change = changePercent(history);
  const rowStyle = selected ? "bg-border/60" : "hover:bg-border/30";
  return (
    <tr data-testid={`row-${ticker}`} onClick={onSelect} className={`cursor-pointer ${rowStyle}`}>
      <td className="px-2 py-1 font-semibold">{ticker}</td>
      <td className="px-2 py-1 text-right font-mono">
        <span
          key={update?.timestamp}
          data-testid={`price-${ticker}`}
          className={`rounded px-1 ${update ? FLASH[update.direction] : ""}`}
        >
          {update ? formatUsd(update.price) : "--"}
        </span>
      </td>
      <td
        data-testid={`change-${ticker}`}
        title="Change since page load"
        className={`px-2 py-1 text-right font-mono ${change >= 0 ? "text-up" : "text-down"}`}
      >
        {formatPercent(change)}
      </td>
      <td className="px-1 py-1">
        <Sparkline values={history.map((p) => p.price)} up={change >= 0} />
      </td>
      <td className="px-1 py-1 text-right">
        <button
          aria-label={`Remove ${ticker}`}
          onClick={(e) => {
            e.stopPropagation();
            onRemove();
          }}
          className="px-1 text-muted hover:text-down"
        >
          x
        </button>
      </td>
    </tr>
  );
}
