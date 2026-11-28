/** Shared price state: latest update per ticker plus a capped history. */

import type { PriceUpdate } from "./types";

export const MAX_HISTORY = 200;

export interface PriceState {
  latest: Record<string, PriceUpdate>;
  history: Record<string, number[]>;
}

export const emptyPriceState: PriceState = { latest: {}, history: {} };

/** Apply one SSE update, returning a new state. */
export function applyUpdate(state: PriceState, update: PriceUpdate): PriceState {
  const past = state.history[update.ticker] ?? [];
  const history = [...past, update.price].slice(-MAX_HISTORY);
  return {
    latest: { ...state.latest, [update.ticker]: update },
    history: { ...state.history, [update.ticker]: history },
  };
}
