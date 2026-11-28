"use client";

import { useCallback, useEffect, useState } from "react";

import { api } from "@/lib/api";
import type { WatchlistItem } from "@/lib/types";

/** Watchlist from /api/watchlist with add and remove; failures set `error`. */
export function useWatchlist() {
  const [items, setItems] = useState<WatchlistItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(() => api.watchlist().then(setItems), []);

  useEffect(() => {
    api.watchlist().then(setItems, (e: Error) => setError(e.message));
  }, []);

  const mutate = useCallback(
    async (action: () => Promise<unknown>) => {
      try {
        await action();
        await reload();
        setError(null);
      } catch (e) {
        setError((e as Error).message);
      }
    },
    [reload],
  );

  return {
    items,
    error,
    add: (ticker: string) => mutate(() => api.addTicker(ticker)),
    remove: (ticker: string) => mutate(() => api.removeTicker(ticker)),
  };
}
