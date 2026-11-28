"use client";

import { useEffect, useState } from "react";

import { api } from "@/lib/api";
import type { PortfolioSnapshot } from "@/lib/types";

const REFRESH_MS = 10000;

/** Portfolio value snapshots from GET /api/portfolio/history, refreshed periodically. */
export function usePnlHistory(): PortfolioSnapshot[] {
  const [history, setHistory] = useState<PortfolioSnapshot[]>([]);

  useEffect(() => {
    const load = () => api.history().then(setHistory, () => undefined);
    load();
    const timer = setInterval(load, REFRESH_MS);
    return () => clearInterval(timer);
  }, []);

  return history;
}
