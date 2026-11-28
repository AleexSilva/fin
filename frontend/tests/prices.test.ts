import { describe, expect, it } from "vitest";

import { applyUpdate, emptyPriceState, MAX_HISTORY } from "@/lib/prices";
import type { PriceUpdate } from "@/lib/types";

const update = (price: number, ticker = "AAPL"): PriceUpdate => ({
  ticker,
  price,
  previous_price: price - 1,
  timestamp: "2026-01-01T00:00:00Z",
  direction: "up",
});

describe("applyUpdate", () => {
  it("stores the latest update per ticker", () => {
    const state = applyUpdate(applyUpdate(emptyPriceState, update(190)), update(191));
    expect(state.latest.AAPL.price).toBe(191);
    expect(state.history.AAPL).toEqual([190, 191]);
  });

  it("keeps tickers independent", () => {
    const state = applyUpdate(applyUpdate(emptyPriceState, update(190)), update(420, "MSFT"));
    expect(Object.keys(state.latest).sort()).toEqual(["AAPL", "MSFT"]);
  });

  it("caps history length", () => {
    let state = emptyPriceState;
    for (let i = 0; i < MAX_HISTORY + 10; i++) state = applyUpdate(state, update(i));
    expect(state.history.AAPL).toHaveLength(MAX_HISTORY);
    expect(state.history.AAPL.at(-1)).toBe(MAX_HISTORY + 9);
  });
});
