/** Shared types for the /api/* contract (planning/PLAN.md sections 6 and 8). */

export type Direction = "up" | "down" | "flat";

/** One SSE message from GET /api/stream/prices. */
export interface PriceUpdate {
  ticker: string;
  price: number;
  previous_price: number;
  /** Unix epoch seconds (float). */
  timestamp: number;
  direction: Direction;
}

export type ConnectionStatus = "connected" | "reconnecting" | "disconnected";

export interface Position {
  ticker: string;
  quantity: number;
  avg_cost: number;
  current_price: number;
  unrealized_pnl: number;
  pnl_percent: number;
}

export interface Portfolio {
  cash_balance: number;
  total_value: number;
  unrealized_pnl: number;
  positions: Position[];
}

export interface TradeRequest {
  ticker: string;
  quantity: number;
  side: "buy" | "sell";
}

/** Filled order returned by POST /api/portfolio/trade. */
export interface Trade extends TradeRequest {
  id: string;
  price: number;
  executed_at: string;
  cash_balance: number;
}

export interface PortfolioSnapshot {
  total_value: number;
  recorded_at: string;
}

/** GET /api/watchlist entry; price fields are null until the feed prices it. */
export interface WatchlistItem {
  ticker: string;
  price: number | null;
  previous_price: number | null;
  timestamp: number | null;
  direction: Direction | null;
}

export interface ChatAction {
  type: "trade" | "watchlist";
  [key: string]: unknown;
}

export interface ChatResponse {
  message: string;
  trades: TradeRequest[];
  watchlist_changes: { ticker: string; action: "add" | "remove" }[];
  actions: ChatAction[];
}
