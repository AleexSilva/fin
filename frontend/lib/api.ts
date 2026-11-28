/** Typed client for the same-origin /api/* endpoints. */

import type {
  ChatResponse,
  Portfolio,
  PortfolioSnapshot,
  TradeRequest,
  WatchlistItem,
} from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(`${response.status} ${path}: ${detail}`);
  }
  return response.json() as Promise<T>;
}

function post<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, { method: "POST", body: JSON.stringify(body) });
}

export const api = {
  health: () => request<{ status: string }>("/api/health"),
  portfolio: () => request<Portfolio>("/api/portfolio"),
  trade: (trade: TradeRequest) => post<Portfolio>("/api/portfolio/trade", trade),
  history: () => request<PortfolioSnapshot[]>("/api/portfolio/history"),
  watchlist: () => request<WatchlistItem[]>("/api/watchlist"),
  addTicker: (ticker: string) => post<{ ticker: string }>("/api/watchlist", { ticker }),
  removeTicker: (ticker: string) =>
    request<{ ticker: string }>(`/api/watchlist/${encodeURIComponent(ticker)}`, {
      method: "DELETE",
    }),
  chat: (message: string) => post<ChatResponse>("/api/chat", { message }),
};
