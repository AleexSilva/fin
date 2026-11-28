"use client";

import { createContext, useContext, type ReactNode } from "react";

import { usePriceStream } from "@/hooks/usePriceStream";
import { emptyPriceState, type PriceState } from "@/lib/prices";
import type { ConnectionStatus } from "@/lib/types";

interface PriceContextValue {
  prices: PriceState;
  status: ConnectionStatus;
}

const PriceContext = createContext<PriceContextValue>({
  prices: emptyPriceState,
  status: "disconnected",
});

/** Opens one SSE connection and shares prices and status with all panels. */
export function PriceProvider({ children }: { children: ReactNode }) {
  const value = usePriceStream();
  return <PriceContext.Provider value={value}>{children}</PriceContext.Provider>;
}

export function usePrices(): PriceContextValue {
  return useContext(PriceContext);
}
