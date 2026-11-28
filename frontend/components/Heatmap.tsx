"use client";

import { formatPercent } from "@/lib/format";
import { pnlColor, type LivePosition } from "@/lib/portfolio";
import { treemap } from "@/lib/treemap";

/** Layout space; rects are rendered as percentages so the map fills its panel. */
const WIDTH = 100;
const HEIGHT = 60;

/** Treemap of positions: area by portfolio weight, color by P&L percent. */
export function Heatmap({ positions }: { positions: LivePosition[] }) {
  if (positions.length === 0) {
    return <p className="text-xs text-muted">No positions yet.</p>;
  }
  const rects = treemap(
    positions.map((p) => ({ id: p.ticker, value: p.marketValue })),
    WIDTH,
    HEIGHT,
  );
  const byTicker = Object.fromEntries(positions.map((p) => [p.ticker, p]));
  return (
    <div className="relative h-full min-h-24 w-full" data-testid="heatmap">
      {rects.map((r) => {
        const p = byTicker[r.id];
        return (
          <div
            key={r.id}
            data-testid={`heat-${r.id}`}
            className="absolute flex flex-col items-center justify-center overflow-hidden border border-background text-xs"
            style={{
              left: `${(r.x / WIDTH) * 100}%`,
              top: `${(r.y / HEIGHT) * 100}%`,
              width: `${(r.width / WIDTH) * 100}%`,
              height: `${(r.height / HEIGHT) * 100}%`,
              backgroundColor: pnlColor(p.pnlPercent),
            }}
          >
            <span className="font-semibold">{p.ticker}</span>
            <span className="font-mono text-[10px]">{formatPercent(p.pnlPercent)}</span>
          </div>
        );
      })}
    </div>
  );
}
