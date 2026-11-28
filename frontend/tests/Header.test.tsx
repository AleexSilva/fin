import { act, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { Header, liveTotal } from "@/components/Header";
import { PortfolioProvider } from "@/components/PortfolioProvider";
import { PriceProvider } from "@/components/PriceProvider";
import { applyUpdate, emptyPriceState } from "@/lib/prices";
import type { Portfolio } from "@/lib/types";

import { MockEventSource } from "./mock-event-source";

const portfolio: Portfolio = {
  cash_balance: 5000,
  total_value: 6900,
  unrealized_pnl: 100,
  positions: [
    {
      ticker: "AAPL",
      quantity: 10,
      avg_cost: 180,
      current_price: 190,
      unrealized_pnl: 100,
      pnl_percent: 5.5,
    },
  ],
};

beforeEach(() => {
  MockEventSource.reset();
  vi.stubGlobal("EventSource", MockEventSource);
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => new Response(JSON.stringify(portfolio))),
  );
});

afterEach(() => vi.unstubAllGlobals());

function renderHeader() {
  return render(
    <PriceProvider>
      <PortfolioProvider>
        <Header />
      </PortfolioProvider>
    </PriceProvider>,
  );
}

describe("liveTotal", () => {
  it("marks positions to streamed prices", () => {
    const prices = applyUpdate(emptyPriceState, {
      ticker: "AAPL",
      price: 200,
      previous_price: 190,
      timestamp: 1_700_000_000,
      direction: "up",
    });
    expect(liveTotal(portfolio, prices)).toBe(7000);
  });

  it("falls back to the API price without a stream update", () => {
    expect(liveTotal(portfolio, emptyPriceState)).toBe(6900);
  });
});

describe("Header", () => {
  it("shows portfolio value and cash from the API", async () => {
    renderHeader();
    await waitFor(() => expect(screen.getByTestId("total-value")).toHaveTextContent("$6,900.00"));
    expect(screen.getByTestId("cash-balance")).toHaveTextContent("$5,000.00");
  });

  it("updates the total live from the SSE stream", async () => {
    renderHeader();
    await waitFor(() => expect(screen.getByTestId("total-value")).toHaveTextContent("$6,900.00"));
    act(() =>
      MockEventSource.last.emit({
        ticker: "AAPL",
        price: 200,
        previous_price: 190,
        timestamp: 1_700_000_000,
        direction: "up",
      }),
    );
    expect(screen.getByTestId("total-value")).toHaveTextContent("$7,000.00");
  });

  it("drives the connection dot through yellow, green and red", () => {
    renderHeader();
    const dot = () => screen.getByRole("status");
    expect(dot()).toHaveAttribute("data-status", "reconnecting");
    act(() => MockEventSource.last.open());
    expect(dot()).toHaveAttribute("data-status", "connected");
    expect(dot()).toHaveClass("bg-up");
    act(() => MockEventSource.last.fail(MockEventSource.CLOSED));
    expect(dot()).toHaveAttribute("data-status", "disconnected");
    expect(dot()).toHaveClass("bg-down");
  });
});
