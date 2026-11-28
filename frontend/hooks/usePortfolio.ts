"use client";

import { useCallback, useEffect, useState } from "react";

import { api } from "@/lib/api";
import type { Portfolio } from "@/lib/types";

const REFRESH_MS = 5000;

/** Portfolio from GET /api/portfolio, refreshed periodically and on demand. */
export function usePortfolio(): { portfolio: Portfolio | null; refresh: () => void } {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);

  const refresh = useCallback(() => {
    api.portfolio().then(setPortfolio, () => undefined);
  }, []);

  useEffect(() => {
    refresh();
    const timer = setInterval(refresh, REFRESH_MS);
    return () => clearInterval(timer);
  }, [refresh]);

  return { portfolio, refresh };
}
