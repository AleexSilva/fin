"use client";

import { useState, type FormEvent } from "react";

import { api, ApiError } from "@/lib/api";
import { formatQuantity, formatUsd } from "@/lib/format";
import type { TradeRequest } from "@/lib/types";

interface Notice {
  text: string;
  ok: boolean;
}

/** Ticker and quantity inputs with buy and sell buttons; orders fill instantly. */
export function TradeBar({ onTrade }: { onTrade: () => void }) {
  const [ticker, setTicker] = useState("");
  const [quantity, setQuantity] = useState("");
  const [notice, setNotice] = useState<Notice | null>(null);

  async function submit(side: TradeRequest["side"]) {
    const order = { ticker: ticker.trim().toUpperCase(), quantity: Number(quantity), side };
    try {
      const trade = await api.trade(order);
      const verb = side === "buy" ? "Bought" : "Sold";
      setNotice({
        ok: true,
        text: `${verb} ${formatQuantity(trade.quantity)} ${trade.ticker} @ ${formatUsd(trade.price)}`,
      });
      onTrade();
    } catch (err) {
      setNotice({ ok: false, text: err instanceof ApiError ? err.detail : "Trade failed" });
    }
  }

  const input = "w-28 rounded border border-border bg-background px-2 py-1 font-mono text-xs";
  const button = "rounded bg-secondary px-3 py-1 text-xs font-semibold text-foreground";
  const onSubmit = (e: FormEvent) => e.preventDefault();

  return (
    <form onSubmit={onSubmit} className="flex flex-wrap items-center gap-2">
      <input
        aria-label="Ticker"
        placeholder="Ticker"
        value={ticker}
        onChange={(e) => setTicker(e.target.value.toUpperCase())}
        className={input}
      />
      <input
        aria-label="Quantity"
        placeholder="Quantity"
        type="number"
        min="0"
        step="any"
        value={quantity}
        onChange={(e) => setQuantity(e.target.value)}
        className={input}
      />
      <button type="button" className={button} onClick={() => submit("buy")}>
        Buy
      </button>
      <button type="button" className={button} onClick={() => submit("sell")}>
        Sell
      </button>
      {notice && (
        <span
          role="status"
          data-testid="trade-notice"
          className={`text-xs ${notice.ok ? "text-up" : "text-down"}`}
        >
          {notice.text}
        </span>
      )}
    </form>
  );
}
