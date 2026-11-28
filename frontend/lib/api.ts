/** Typed client for the same-origin /api/* endpoints. */

import type {
  ChatResponse,
  Portfolio,
  PortfolioSnapshot,
  Trade,
  TradeRequest,
  WatchlistItem,
} from "./types";

/** Failed API call; `detail` is the backend's message when it sent one. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly detail: string,
    path: string,
  ) {
    super(`${status} ${path}: ${detail}`);
  }
}

function detailOf(body: string): string {
  try {
    const detail = JSON.parse(body).detail;
    return typeof detail === "string" ? detail : body;
  } catch {
    return body;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    throw new ApiError(response.status, detailOf(await response.text()), path);
  }
  return response.json() as Promise<T>;
}

function post<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, { method: "POST", body: JSON.stringify(body) });
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),
  portfolio: () => request<Portfolio>("/api/portfolio"),
  trade: (trade: TradeRequest) => post<Trade>("/api/portfolio/trade", trade),
  history: () => request<PortfolioSnapshot[]>("/api/portfolio/history"),
  watchlist: () => request<WatchlistItem[]>("/api/watchlist"),
  addTicker: (ticker: string) => post<{ ticker: string }>("/api/watchlist", { ticker }),
  removeTicker: (ticker: string) =>
    request<{ ticker: string }>(`/api/watchlist/${encodeURIComponent(ticker)}`, {
      method: "DELETE",
    }),
  chat: (message: string) => post<ChatResponse>("/api/chat", { message }),
};
