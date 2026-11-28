/** Shared price state: latest update per ticker plus a capped history. */

import type { PriceUpdate } from "./types";

export const MAX_HISTORY = 200;

/** One streamed price; time is epoch seconds. */
export interface PricePoint {
  time: number;
  price: number;
}

export interface PriceState {
  latest: Record<string, PriceUpdate>;
  history: Record<string, PricePoint[]>;
}

export const emptyPriceState: PriceState = { latest: {}, history: {} };

/** Apply one SSE update, returning a new state. */
export function applyUpdate(state: PriceState, update: PriceUpdate): PriceState {
  const past = state.history[update.ticker] ?? [];
  const point = { time: update.timestamp, price: update.price };
  return {
    latest: { ...state.latest, [update.ticker]: update },
    history: { ...state.history, [update.ticker]: [...past, point].slice(-MAX_HISTORY) },
  };
}

/** Percent change from the first to the last point; 0 with fewer than two points. */
export function changePercent(points: PricePoint[]): number {
  if (points.length < 2) return 0;
  const first = points[0].price;
  return ((points[points.length - 1].price - first) / first) * 100;
}

/** Chart-ready points: whole-second times, strictly ascending, last price per second. */
export function toChartData(points: PricePoint[]): { time: number; value: number }[] {
  const bySecond = new Map<number, number>();
  for (const { time, price } of points) bySecond.set(Math.floor(time), price);
  return [...bySecond].sort((a, b) => a[0] - b[0]).map(([time, value]) => ({ time, value }));
}
