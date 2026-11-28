"use client";

import { formatUsd } from "@/lib/format";
import type { PortfolioSnapshot } from "@/lib/types";

const WIDTH = 300;
const HEIGHT = 120;
const PAD = 4;

/** SVG polyline points for the values, scaled to fit with padding. */
export function chartPoints(values: number[], width = WIDTH, height = HEIGHT): string {
  const min = Math.min(...values);
  const span = Math.max(...values) - min || 1;
  const step = values.length > 1 ? (width - 2 * PAD) / (values.length - 1) : 0;
  return values
    .map((v, i) => {
      const x = PAD + i * step;
      const y = height - PAD - ((v - min) / span) * (height - 2 * PAD);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

/** Line chart of total portfolio value over time from portfolio snapshots. */
export function PnlChart({ history }: { history: PortfolioSnapshot[] }) {
  if (history.length < 2) {
    return <p className="text-xs text-muted">Collecting portfolio history...</p>;
  }
  const values = history.map((s) => s.total_value);
  const first = values[0];
  const last = values[values.length - 1];
  return (
    <div className="flex h-full flex-col">
      <div className="flex justify-between font-mono text-xs">
        <span data-testid="pnl-latest">{formatUsd(last)}</span>
        <span className={last >= first ? "text-up" : "text-down"} data-testid="pnl-change">
          {formatUsd(last - first)}
        </span>
      </div>
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        preserveAspectRatio="none"
        className="min-h-0 w-full flex-1"
        role="img"
        aria-label="Portfolio value over time"
      >
        <polyline
          data-testid="pnl-line"
          points={chartPoints(values)}
          fill="none"
          stroke="var(--color-primary)"
          strokeWidth={2}
          vectorEffect="non-scaling-stroke"
        />
      </svg>
    </div>
  );
}
