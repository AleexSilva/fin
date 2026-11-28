"use client";

import { formatPercent, formatQuantity, formatUsd } from "@/lib/format";
import type { LivePosition } from "@/lib/portfolio";

export function pnlClass(value: number): string {
  if (value > 0) return "text-up";
  if (value < 0) return "text-down";
  return "text-muted";
}

const COLUMNS = ["Ticker", "Qty", "Avg Cost", "Price", "P&L", "%"];

/** Positions with live price, unrealized P&L and percent change. */
export function PositionsTable({ positions }: { positions: LivePosition[] }) {
  if (positions.length === 0) {
    return <p className="text-xs text-muted">No positions yet.</p>;
  }
  return (
    <table className="w-full text-right font-mono text-xs">
      <thead className="text-[10px] uppercase tracking-wider text-muted">
        <tr>
          {COLUMNS.map((c, i) => (
            <th key={c} className={`pb-1 font-medium ${i === 0 ? "text-left" : ""}`}>
              {c}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {positions.map((p) => (
          <tr key={p.ticker} data-testid={`position-${p.ticker}`} className="border-t border-border">
            <td className="py-1 text-left font-semibold text-accent">{p.ticker}</td>
            <td>{formatQuantity(p.quantity)}</td>
            <td>{formatUsd(p.avgCost)}</td>
            <td>{formatUsd(p.price)}</td>
            <td className={pnlClass(p.pnl)}>{formatUsd(p.pnl)}</td>
            <td className={pnlClass(p.pnlPercent)}>{formatPercent(p.pnlPercent)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
