"use client";

import { useEffect, useReducer, useState } from "react";

import { applyUpdate, emptyPriceState, type PriceState } from "@/lib/prices";
import type { ConnectionStatus, PriceUpdate } from "@/lib/types";

export const PRICE_STREAM_URL = "/api/stream/prices";

/**
 * Subscribe to the price SSE stream.
 *
 * EventSource retries on its own: readyState CONNECTING after an error means
 * reconnecting (yellow); CLOSED means the browser gave up (red).
 */
export function usePriceStream(url: string = PRICE_STREAM_URL): {
  prices: PriceState;
  status: ConnectionStatus;
} {
  const [prices, dispatch] = useReducer(applyUpdate, emptyPriceState);
  const [status, setStatus] = useState<ConnectionStatus>("reconnecting");

  useEffect(() => {
    const source = new EventSource(url);
    source.onopen = () => setStatus("connected");
    source.onerror = () =>
      setStatus(source.readyState === EventSource.CLOSED ? "disconnected" : "reconnecting");
    source.onmessage = (event) => dispatch(JSON.parse(event.data) as PriceUpdate);
    return () => source.close();
  }, [url]);

  return { prices, status };
}
