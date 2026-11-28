import { describe, expect, it } from "vitest";

import {
  applyUpdate,
  changePercent,
  emptyPriceState,
  MAX_HISTORY,
  toChartData,
} from "@/lib/prices";
import type { PriceUpdate } from "@/lib/types";

const update = (price: number, ticker = "AAPL"): PriceUpdate => ({
  ticker,
  price,
  previous_price: price - 1,
  timestamp: 1_700_000_000,
  direction: "up",
});

describe("applyUpdate", () => {
  it("stores the latest update per ticker", () => {
    const state = applyUpdate(applyUpdate(emptyPriceState, update(190)), update(191));
    expect(state.latest.AAPL.price).toBe(191);
    expect(state.history.AAPL.map((p) => p.price)).toEqual([190, 191]);
  });

  it("keeps tickers independent", () => {
    const state = applyUpdate(applyUpdate(emptyPriceState, update(190)), update(420, "MSFT"));
    expect(Object.keys(state.latest).sort()).toEqual(["AAPL", "MSFT"]);
  });

  it("caps history length", () => {
    let state = emptyPriceState;
    for (let i = 0; i < MAX_HISTORY + 10; i++) state = applyUpdate(state, update(i));
    expect(state.history.AAPL).toHaveLength(MAX_HISTORY);
    expect(state.history.AAPL.at(-1)?.price).toBe(MAX_HISTORY + 9);
  });
});

describe("changePercent", () => {
  it("is zero with fewer than two points", () => {
    expect(changePercent([])).toBe(0);
    expect(changePercent([{ time: 1, price: 100 }])).toBe(0);
  });

  it("measures first to last", () => {
    const points = [{ time: 1, price: 100 }, { time: 2, price: 90 }, { time: 3, price: 110 }];
    expect(changePercent(points)).toBeCloseTo(10);
  });
});

describe("toChartData", () => {
  it("keeps the last price per second, ascending", () => {
    const points = [
      { time: 10.2, price: 1 },
      { time: 10.7, price: 2 },
      { time: 11.1, price: 3 },
    ];
    expect(toChartData(points)).toEqual([
      { time: 10, value: 2 },
      { time: 11, value: 3 },
    ]);
  });
});
