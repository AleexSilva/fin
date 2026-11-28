"use client";

import { formatUsd } from "@/lib/format";
import type { PriceState } from "@/lib/prices";
import type { Portfolio } from "@/lib/types";

import { ConnectionDot } from "./ConnectionDot";
import { useSharedPortfolio } from "./PortfolioProvider";
import { usePrices } from "./PriceProvider";

/** Total value with positions marked to the latest streamed prices. */
export function liveTotal(portfolio: Portfolio, prices: PriceState): number {
  const positions = portfolio.positions.reduce((sum, p) => {
    const price = prices.latest[p.ticker]?.price ?? p.current_price;
    return sum + p.quantity * price;
  }, 0);
  return portfolio.cash_balance + positions;
}

function Stat({ label, value, testId }: { label: string; value: string; testId: string }) {
  return (
    <div className="flex flex-col leading-tight">
      <span className="text-[10px] uppercase tracking-wider text-muted">{label}</span>
      <span data-testid={testId} className="font-mono text-sm text-foreground">
        {value}
      </span>
    </div>
  );
}

/** Top bar: brand, live portfolio value, cash, connection indicator. */
export function Header() {
  const { portfolio } = useSharedPortfolio();
  const { prices, status } = usePrices();
  const total = portfolio ? formatUsd(liveTotal(portfolio, prices)) : "--";
  const cash = portfolio ? formatUsd(portfolio.cash_balance) : "--";

  return (
    <header className="flex items-center justify-between border-b border-border bg-panel px-4 py-2">
      <h1 className="text-lg font-bold tracking-tight text-accent">
        Fin<span className="text-primary">Ally</span>
      </h1>
      <div className="flex items-center gap-6">
        <Stat label="Portfolio" value={total} testId="total-value" />
        <Stat label="Cash" value={cash} testId="cash-balance" />
        <ConnectionDot status={status} />
      </div>
    </header>
  );
}
