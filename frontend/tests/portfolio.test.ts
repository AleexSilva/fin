import { describe, expect, it } from "vitest";

import { applyUpdate, emptyPriceState } from "@/lib/prices";
import { livePositions, pnlColor } from "@/lib/portfolio";
import type { Portfolio } from "@/lib/types";
import { treemap } from "@/lib/treemap";

const portfolio: Portfolio = {
  cash_balance: 1000,
  total_value: 4000,
  unrealized_pnl: 100,
  positions: [
    { ticker: "AAPL", quantity: 10, avg_cost: 100, current_price: 110, unrealized_pnl: 100, pnl_percent: 10 },
    { ticker: "MSFT", quantity: 5, avg_cost: 400, current_price: 400, unrealized_pnl: 0, pnl_percent: 0 },
  ],
};

const tick = (ticker: string, price: number) => ({
  ticker,
  price,
  previous_price: price,
  timestamp: 1_700_000_000,
  direction: "flat" as const,
});

describe("livePositions", () => {
  it("uses the API price without a stream update", () => {
    const [aapl] = livePositions(portfolio, emptyPriceState);
    expect(aapl).toMatchObject({ price: 110, marketValue: 1100, pnl: 100, pnlPercent: 10 });
  });

  it("marks to the streamed price", () => {
    const prices = applyUpdate(emptyPriceState, tick("AAPL", 90));
    const [aapl] = livePositions(portfolio, prices);
    expect(aapl).toMatchObject({ price: 90, marketValue: 900, pnl: -100, pnlPercent: -10 });
  });

  it("weights positions by market value", () => {
    const [aapl, msft] = livePositions(portfolio, emptyPriceState);
    expect(aapl.weight).toBeCloseTo(1100 / 3100);
    expect(aapl.weight + msft.weight).toBeCloseTo(1);
  });

  it("handles no positions and zero cost", () => {
    expect(livePositions({ ...portfolio, positions: [] }, emptyPriceState)).toEqual([]);
    const free = { ...portfolio.positions[0], avg_cost: 0 };
    expect(livePositions({ ...portfolio, positions: [free] }, emptyPriceState)[0].pnlPercent).toBe(0);
  });
});

describe("pnlColor", () => {
  it("is green for profit and red for loss", () => {
    expect(pnlColor(2)).toContain("63 185 80");
    expect(pnlColor(-2)).toContain("248 81 73");
  });

  it("grows stronger with the size of the move and caps out", () => {
    const alpha = (c: string) => Number(c.match(/\/ ([\d.]+)\)/)![1]);
    expect(alpha(pnlColor(1))).toBeLessThan(alpha(pnlColor(4)));
    expect(pnlColor(5)).toBe(pnlColor(50));
  });
});

describe("treemap", () => {
  const items = [
    { id: "a", value: 6 },
    { id: "b", value: 3 },
    { id: "c", value: 2 },
    { id: "d", value: 1 },
  ];

  it("gives each item an area proportional to its value", () => {
    const rects = treemap(items, 100, 50);
    for (const r of rects) {
      const value = items.find((i) => i.id === r.id)!.value;
      expect(r.width * r.height).toBeCloseTo((value / 12) * 5000);
    }
  });

  it("stays inside the area and does not overlap", () => {
    const rects = treemap(items, 100, 50);
    expect(rects).toHaveLength(4);
    for (const r of rects) {
      expect(r.x).toBeGreaterThanOrEqual(-1e-9);
      expect(r.y).toBeGreaterThanOrEqual(-1e-9);
      expect(r.x + r.width).toBeLessThanOrEqual(100 + 1e-9);
      expect(r.y + r.height).toBeLessThanOrEqual(50 + 1e-9);
    }
    const area = rects.reduce((sum, r) => sum + r.width * r.height, 0);
    expect(area).toBeCloseTo(5000);
  });

  it("fills the whole area for a single item and drops empty ones", () => {
    expect(treemap([{ id: "a", value: 1 }], 100, 50)).toEqual([
      { id: "a", x: 0, y: 0, width: 100, height: 50 },
    ]);
    expect(treemap([{ id: "a", value: 0 }], 100, 50)).toEqual([]);
  });
});
