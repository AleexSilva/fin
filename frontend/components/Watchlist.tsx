"use client";

import { useEffect, useState, type FormEvent } from "react";

import { useWatchlist } from "@/hooks/useWatchlist";

import { usePrices } from "./PriceProvider";
import { useSelection } from "./SelectionProvider";
import { WatchlistRow } from "./WatchlistRow";

/** Watchlist grid: live prices, sparklines, selection, add and remove. */
export function Watchlist() {
  const { items, error, add, remove } = useWatchlist();
  const { prices } = usePrices();
  const { selected, select } = useSelection();
  const [draft, setDraft] = useState("");

  useEffect(() => {
    const stillListed = items.some((i) => i.ticker === selected);
    if (!stillListed) select(items[0]?.ticker ?? null);
  }, [items, selected, select]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!draft.trim()) return;
    await add(draft.trim());
    setDraft("");
  }

  return (
    <div className="flex h-full flex-col gap-2">
      <table className="w-full text-sm">
        <tbody>
          {items.map((item) => (
            <WatchlistRow
              key={item.ticker}
              ticker={item.ticker}
              update={prices.latest[item.ticker]}
              history={prices.history[item.ticker] ?? []}
              selected={item.ticker === selected}
              onSelect={() => select(item.ticker)}
              onRemove={() => remove(item.ticker)}
            />
          ))}
        </tbody>
      </table>
      <form onSubmit={submit} className="mt-auto flex gap-1">
        <input
          aria-label="Add ticker"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Add ticker"
          className="min-w-0 flex-1 rounded border border-border bg-background px-2 py-1 text-sm uppercase"
        />
        <button type="submit" className="rounded bg-secondary px-3 py-1 text-sm text-foreground">
          Add
        </button>
      </form>
      {error && <p role="alert" className="text-xs text-down">{error}</p>}
    </div>
  );
}
