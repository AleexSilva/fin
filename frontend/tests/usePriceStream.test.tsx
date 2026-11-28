import { act, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { usePriceStream } from "@/hooks/usePriceStream";

import { MockEventSource } from "./mock-event-source";

beforeEach(() => {
  MockEventSource.reset();
  vi.stubGlobal("EventSource", MockEventSource);
});

afterEach(() => vi.unstubAllGlobals());

describe("usePriceStream", () => {
  it("connects to the price stream and starts as reconnecting", () => {
    const { result } = renderHook(() => usePriceStream());
    expect(MockEventSource.last.url).toBe("/api/stream/prices");
    expect(result.current.status).toBe("reconnecting");
  });

  it("reports connected on open", () => {
    const { result } = renderHook(() => usePriceStream());
    act(() => MockEventSource.last.open());
    expect(result.current.status).toBe("connected");
  });

  it("reports reconnecting while the browser retries, disconnected once closed", () => {
    const { result } = renderHook(() => usePriceStream());
    act(() => MockEventSource.last.open());
    act(() => MockEventSource.last.fail(MockEventSource.CONNECTING));
    expect(result.current.status).toBe("reconnecting");
    act(() => MockEventSource.last.fail(MockEventSource.CLOSED));
    expect(result.current.status).toBe("disconnected");
  });

  it("accumulates price updates", () => {
    const { result } = renderHook(() => usePriceStream());
    const base = { ticker: "AAPL", previous_price: 190, timestamp: 1_700_000_000, direction: "up" };
    act(() => MockEventSource.last.emit({ ...base, price: 191 }));
    act(() => MockEventSource.last.emit({ ...base, price: 192 }));
    expect(result.current.prices.latest.AAPL.price).toBe(192);
    expect(result.current.prices.history.AAPL.map((p) => p.price)).toEqual([191, 192]);
  });

  it("closes the connection on unmount", () => {
    const { unmount } = renderHook(() => usePriceStream());
    const source = MockEventSource.last;
    unmount();
    expect(source.closed).toBe(true);
  });
});
