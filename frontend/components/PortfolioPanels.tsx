"use client";

import { useMemo } from "react";

import { usePnlHistory } from "@/hooks/usePnlHistory";
import { livePositions } from "@/lib/portfolio";

import { Heatmap } from "./Heatmap";
import { PnlChart } from "./PnlChart";
import { useSharedPortfolio } from "./PortfolioProvider";
import { PositionsTable } from "./PositionsTable";
import { usePrices } from "./PriceProvider";
import { TradeBar } from "./TradeBar";

/** Positions marked to the live price stream. */
function useLivePositions() {
  const { portfolio } = useSharedPortfolio();
  const { prices } = usePrices();
  return useMemo(() => (portfolio ? livePositions(portfolio, prices) : []), [portfolio, prices]);
}

export function HeatmapContent() {
  return <Heatmap positions={useLivePositions()} />;
}

export function PositionsContent() {
  return <PositionsTable positions={useLivePositions()} />;
}

export function PnlContent() {
  return <PnlChart history={usePnlHistory()} />;
}

export function TradeContent() {
  return <TradeBar onTrade={useSharedPortfolio().refresh} />;
}
