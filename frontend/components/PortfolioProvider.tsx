"use client";

import { createContext, useContext, type ReactNode } from "react";

import { usePortfolio } from "@/hooks/usePortfolio";
import type { Portfolio } from "@/lib/types";

interface PortfolioContextValue {
  portfolio: Portfolio | null;
  refresh: () => void;
}

const PortfolioContext = createContext<PortfolioContextValue>({
  portfolio: null,
  refresh: () => undefined,
});

/** Polls the portfolio once and shares it, so a trade refreshes every panel. */
export function PortfolioProvider({ children }: { children: ReactNode }) {
  const value = usePortfolio();
  return <PortfolioContext.Provider value={value}>{children}</PortfolioContext.Provider>;
}

export function useSharedPortfolio(): PortfolioContextValue {
  return useContext(PortfolioContext);
}
