import { Header } from "./Header";
import { Panel } from "./Panel";
import { HeatmapContent, PnlContent, PositionsContent, TradeContent } from "./PortfolioPanels";

/**
 * Terminal layout shell. Each Panel is a slot that later beads fill:
 * watchlist, chart, heatmap, pnl, positions, trade, chat.
 */
export function Dashboard() {
  return (
    <div className="flex h-screen flex-col">
      <Header />
      <main className="grid min-h-0 flex-1 grid-cols-[18rem_1fr_20rem] grid-rows-[2fr_1.2fr_1fr_auto] gap-px bg-border">
        <Panel id="watchlist" title="Watchlist" className="row-span-3" />
        <Panel id="chart" title="Chart" />
        <Panel id="chat" title="AI Assistant" className="row-span-4" />
        <div className="grid grid-cols-2 gap-px bg-border">
          <Panel id="heatmap" title="Portfolio Heatmap">
            <HeatmapContent />
          </Panel>
          <Panel id="pnl" title="P&L">
            <PnlContent />
          </Panel>
        </div>
        <Panel id="positions" title="Positions">
          <PositionsContent />
        </Panel>
        <Panel id="trade" title="Trade" className="col-span-2">
          <TradeContent />
        </Panel>
      </main>
    </div>
  );
}
