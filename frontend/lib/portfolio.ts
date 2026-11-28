/** Portfolio calculations: live-marked positions, weights and P&L colors. */

import type { PriceState } from "./prices";
import type { Portfolio } from "./types";

export interface LivePosition {
  ticker: string;
  quantity: number;
  avgCost: number;
  price: number;
  marketValue: number;
  pnl: number;
  pnlPercent: number;
  /** Share of total position market value, 0 to 1. */
  weight: number;
}

/** Mark each position to the latest streamed price (API price as fallback). */
export function livePositions(portfolio: Portfolio, prices: PriceState): LivePosition[] {
  const marked = portfolio.positions.map((p) => {
    const price = prices.latest[p.ticker]?.price ?? p.current_price;
    const cost = p.quantity * p.avg_cost;
    const marketValue = p.quantity * price;
    const pnl = marketValue - cost;
    return {
      ticker: p.ticker,
      quantity: p.quantity,
      avgCost: p.avg_cost,
      price,
      marketValue,
      pnl,
      pnlPercent: cost ? (pnl / cost) * 100 : 0,
    };
  });
  const total = marked.reduce((sum, p) => sum + p.marketValue, 0);
  return marked.map((p) => ({ ...p, weight: total ? p.marketValue / total : 0 }));
}

/** P&L percent that maps to full color intensity. */
export const FULL_INTENSITY_PERCENT = 5;

/** Green for profit, red for loss; opacity grows with the size of the move. */
export function pnlColor(pnlPercent: number): string {
  const strength = Math.min(Math.abs(pnlPercent) / FULL_INTENSITY_PERCENT, 1);
  const alpha = 0.25 + 0.65 * strength;
  const rgb = pnlPercent < 0 ? "248 81 73" : "63 185 80";
  return `rgb(${rgb} / ${alpha.toFixed(2)})`;
}
