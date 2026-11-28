import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { Heatmap } from "@/components/Heatmap";
import { PnlChart, chartPoints } from "@/components/PnlChart";
import { PortfolioProvider } from "@/components/PortfolioProvider";
import { HeatmapContent, PositionsContent } from "@/components/PortfolioPanels";
import { PositionsTable } from "@/components/PositionsTable";
import { PriceProvider } from "@/components/PriceProvider";
import { TradeBar } from "@/components/TradeBar";
import { livePositions } from "@/lib/portfolio";
import { emptyPriceState } from "@/lib/prices";
import type { Portfolio } from "@/lib/types";

import { MockEventSource } from "./mock-event-source";

const portfolio: Portfolio = {
  cash_balance: 5000,
  total_value: 7000,
  unrealized_pnl: 150,
  positions: [
    { ticker: "AAPL", quantity: 10, avg_cost: 180, current_price: 200, unrealized_pnl: 200, pnl_percent: 11.11 },
    { ticker: "TSLA", quantity: 2.5, avg_cost: 200, current_price: 180, unrealized_pnl: -50, pnl_percent: -10 },
  ],
};
const positions = livePositions(portfolio, emptyPriceState);

afterEach(() => vi.unstubAllGlobals());

describe("PositionsTable", () => {
  it("shows every column for each position", () => {
    render(<PositionsTable positions={positions} />);
    const row = screen.getByTestId("position-AAPL");
    expect(row).toHaveTextContent("AAPL");
    expect(row).toHaveTextContent("10");
    expect(row).toHaveTextContent("$180.00");
    expect(row).toHaveTextContent("$200.00");
    expect(row).toHaveTextContent("$200.00");
    expect(row).toHaveTextContent("+11.11%");
  });

  it("colors profit green and loss red", () => {
    render(<PositionsTable positions={positions} />);
    expect(screen.getByTestId("position-AAPL").querySelector("td:last-child")).toHaveClass("text-up");
    expect(screen.getByTestId("position-TSLA").querySelector("td:last-child")).toHaveClass("text-down");
    expect(screen.getByTestId("position-TSLA")).toHaveTextContent("2.5");
  });

  it("shows an empty state", () => {
    render(<PositionsTable positions={[]} />);
    expect(screen.getByText("No positions yet.")).toBeInTheDocument();
  });
});

describe("Heatmap", () => {
  it("renders a tile per position sized by weight and colored by P&L", () => {
    render(<Heatmap positions={positions} />);
    const aapl = screen.getByTestId("heat-AAPL");
    const tsla = screen.getByTestId("heat-TSLA");
    expect(aapl).toHaveTextContent("+11.11%");
    expect(aapl.style.backgroundColor).toContain("63, 185, 80");
    expect(tsla.style.backgroundColor).toContain("248, 81, 73");
    const area = (el: HTMLElement) => parseFloat(el.style.width) * parseFloat(el.style.height);
    expect(area(aapl) / area(tsla)).toBeCloseTo(2000 / 450, 1);
  });

  it("shows an empty state", () => {
    render(<Heatmap positions={[]} />);
    expect(screen.getByText("No positions yet.")).toBeInTheDocument();
  });
});

describe("PnlChart", () => {
  const history = [
    { total_value: 10000, recorded_at: "2026-11-28T10:00:00Z" },
    { total_value: 10200, recorded_at: "2026-11-28T10:00:30Z" },
    { total_value: 10100, recorded_at: "2026-11-28T10:01:00Z" },
  ];

  it("draws one point per snapshot and shows the change", () => {
    render(<PnlChart history={history} />);
    expect(screen.getByTestId("pnl-line").getAttribute("points")!.split(" ")).toHaveLength(3);
    expect(screen.getByTestId("pnl-latest")).toHaveTextContent("$10,100.00");
    expect(screen.getByTestId("pnl-change")).toHaveTextContent("$100.00");
    expect(screen.getByTestId("pnl-change")).toHaveClass("text-up");
  });

  it("marks a drop in red", () => {
    render(<PnlChart history={[history[1], history[0]]} />);
    expect(screen.getByTestId("pnl-change")).toHaveClass("text-down");
  });

  it("waits for at least two snapshots", () => {
    render(<PnlChart history={history.slice(0, 1)} />);
    expect(screen.getByText(/Collecting/)).toBeInTheDocument();
  });

  it("maps the lowest value to the bottom and the highest to the top", () => {
    const [low, high] = chartPoints([1, 2], 100, 50).split(" ");
    expect(low).toBe("4.0,46.0");
    expect(high).toBe("96.0,4.0");
  });

  it("draws a flat series without dividing by zero", () => {
    expect(chartPoints([5, 5, 5])).not.toContain("NaN");
  });
});

describe("TradeBar", () => {
  function stubTrade(response: Response) {
    const fetchMock = vi.fn(async () => response);
    vi.stubGlobal("fetch", fetchMock);
    return fetchMock;
  }

  async function fill(user: ReturnType<typeof userEvent.setup>, ticker: string, quantity: string) {
    await user.type(screen.getByLabelText("Ticker"), ticker);
    await user.type(screen.getByLabelText("Quantity"), quantity);
  }

  it("sends a buy order with no confirmation and reports the fill", async () => {
    const fetchMock = stubTrade(
      new Response(
        JSON.stringify({ id: "1", ticker: "AAPL", side: "buy", quantity: 5, price: 190, executed_at: "t", cash_balance: 4050 }),
      ),
    );
    const onTrade = vi.fn();
    const user = userEvent.setup();
    render(<TradeBar onTrade={onTrade} />);
    await fill(user, "aapl", "5");
    await user.click(screen.getByRole("button", { name: "Buy" }));

    const [path, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(path).toBe("/api/portfolio/trade");
    expect(JSON.parse(init.body as string)).toEqual({ ticker: "AAPL", quantity: 5, side: "buy" });
    expect(await screen.findByTestId("trade-notice")).toHaveTextContent("Bought 5 AAPL @ $190.00");
    expect(onTrade).toHaveBeenCalledOnce();
  });

  it("sends a sell order", async () => {
    const fetchMock = stubTrade(
      new Response(JSON.stringify({ id: "1", ticker: "AAPL", side: "sell", quantity: 1, price: 200, executed_at: "t", cash_balance: 1 })),
    );
    const user = userEvent.setup();
    render(<TradeBar onTrade={vi.fn()} />);
    await fill(user, "AAPL", "1");
    await user.click(screen.getByRole("button", { name: "Sell" }));
    const [, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(JSON.parse(init.body as string).side).toBe("sell");
    expect(await screen.findByTestId("trade-notice")).toHaveTextContent("Sold 1 AAPL");
  });

  it("shows the backend error and does not refresh", async () => {
    stubTrade(new Response(JSON.stringify({ detail: "Insufficient cash: need $950.00, have $10.00" }), { status: 400 }));
    const onTrade = vi.fn();
    const user = userEvent.setup();
    render(<TradeBar onTrade={onTrade} />);
    await fill(user, "AAPL", "5");
    await user.click(screen.getByRole("button", { name: "Buy" }));
    expect(await screen.findByTestId("trade-notice")).toHaveTextContent("Insufficient cash");
    expect(screen.getByTestId("trade-notice")).toHaveClass("text-down");
    expect(onTrade).not.toHaveBeenCalled();
  });
});

describe("portfolio panels with live data", () => {
  beforeEach(() => {
    MockEventSource.reset();
    vi.stubGlobal("EventSource", MockEventSource);
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(portfolio))));
  });

  it("re-marks positions and the heatmap when a price streams in", async () => {
    render(
      <PriceProvider>
        <PortfolioProvider>
          <PositionsContent />
          <HeatmapContent />
        </PortfolioProvider>
      </PriceProvider>,
    );
    await waitFor(() => expect(screen.getByTestId("position-AAPL")).toBeInTheDocument());
    act(() =>
      MockEventSource.last.emit({ ticker: "AAPL", price: 170, previous_price: 200, timestamp: 1_700_000_000, direction: "down" }),
    );
    expect(screen.getByTestId("position-AAPL")).toHaveTextContent("$170.00");
    expect(screen.getByTestId("position-AAPL")).toHaveTextContent("-5.56%");
    expect(screen.getByTestId("heat-AAPL")).toHaveTextContent("-5.56%");
  });
});
