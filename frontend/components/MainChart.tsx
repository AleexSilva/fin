"use client";

import {
  ColorType,
  createChart,
  LineSeries,
  type IChartApi,
  type ISeriesApi,
  type UTCTimestamp,
} from "lightweight-charts";
import { useEffect, useRef } from "react";

import { toChartData } from "@/lib/prices";

import { usePrices } from "./PriceProvider";
import { useSelection } from "./SelectionProvider";

const THEME = {
  layout: {
    background: { type: ColorType.Solid, color: "#161b22" },
    textColor: "#8b949e",
  },
  grid: { vertLines: { color: "#21262d" }, horzLines: { color: "#21262d" } },
  timeScale: { timeVisible: true, secondsVisible: true },
};

/** Line chart of the selected ticker's streamed prices (Lightweight Charts). */
export function MainChart() {
  const { selected } = useSelection();
  const { prices } = usePrices();
  const container = useRef<HTMLDivElement>(null);
  const chart = useRef<IChartApi | null>(null);
  const series = useRef<ISeriesApi<"Line"> | null>(null);

  useEffect(() => {
    const instance = createChart(container.current!, { ...THEME, autoSize: true });
    chart.current = instance;
    series.current = instance.addSeries(LineSeries, { color: "#209dd7", lineWidth: 2 });
    return () => instance.remove();
  }, []);

  const history = selected ? prices.history[selected] : undefined;
  const shown = useRef<string | null>(null);

  useEffect(() => {
    const data = toChartData(history ?? []).map((p) => ({
      time: p.time as UTCTimestamp,
      value: p.value,
    }));
    if (shown.current !== selected) {
      shown.current = selected;
      series.current!.setData(data);
      chart.current!.timeScale().fitContent();
    } else if (data.length > 0) {
      series.current!.update(data[data.length - 1]);
    }
  }, [selected, history]);

  return (
    <div className="flex h-full flex-col">
      <div className="px-1 pb-1 text-sm font-semibold" data-testid="chart-ticker">
        {selected ?? "Select a ticker"}
      </div>
      <div ref={container} className="min-h-0 flex-1" />
    </div>
  );
}
