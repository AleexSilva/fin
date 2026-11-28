import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { MainChart } from "@/components/MainChart";
import { PriceProvider } from "@/components/PriceProvider";
import { SelectionProvider } from "@/components/SelectionProvider";
import { Watchlist } from "@/components/Watchlist";

import { MockEventSource } from "./mock-event-source";

const chartMock = vi.hoisted(() => ({
  setData: vi.fn(),
  update: vi.fn(),
  fitContent: vi.fn(),
  remove: vi.fn(),
}));

vi.mock("lightweight-charts", () => ({
  ColorType: { Solid: "solid" },
  LineSeries: "line",
  createChart: () => ({
    addSeries: () => ({ setData: chartMock.setData, update: chartMock.update }),
    timeScale: () => ({ fitContent: chartMock.fitContent }),
    remove: chartMock.remove,
  }),
}));

const entry = (ticker: string) => ({
  ticker,
  price: null,
  previous_price: null,
  timestamp: null,
  direction: null,
});

let server: string[];
let calls: { method: string; path: string; body?: string }[];
let failNextPost: number | null;

/** In-memory stand-in for the /api/watchlist endpoints. */
async function fakeFetch(path: string, init?: RequestInit) {
  const method = init?.method ?? "GET";
  calls.push({ method, path, body: init?.body as string | undefined });
  if (method === "POST" && failNextPost) {
    const status = failNextPost;
    failNextPost = null;
    return new Response("already on the watchlist", { status });
  }
  if (method === "POST") server.push(JSON.parse(init!.body as string).ticker.toUpperCase());
  if (method === "DELETE") server = server.filter((t) => `/api/watchlist/${t}` !== path);
  return new Response(JSON.stringify(server.map(entry)));
}

const tick = (ticker: string, price: number, direction: string, timestamp: number) => ({
  ticker,
  price,
  previous_price: price,
  timestamp,
  direction,
});

function renderPanels() {
  return render(
    <PriceProvider>
      <SelectionProvider>
        <Watchlist />
        <MainChart />
      </SelectionProvider>
    </PriceProvider>,
  );
}

beforeEach(() => {
  MockEventSource.reset();
  Object.values(chartMock).forEach((m) => m.mockClear());
  server = ["AAPL", "MSFT"];
  calls = [];
  failNextPost = null;
  vi.stubGlobal("EventSource", MockEventSource);
  vi.stubGlobal("fetch", vi.fn(fakeFetch));
});

afterEach(() => vi.unstubAllGlobals());

describe("price flash", () => {
  it("applies flash-up, then flash-down, as the price moves", async () => {
    renderPanels();
    await screen.findByTestId("row-AAPL");
    act(() => MockEventSource.last.emit(tick("AAPL", 191, "up", 100)));
    expect(screen.getByTestId("price-AAPL")).toHaveClass("flash-up");
    act(() => MockEventSource.last.emit(tick("AAPL", 190, "down", 101)));
    expect(screen.getByTestId("price-AAPL")).toHaveClass("flash-down");
    expect(screen.getByTestId("price-AAPL")).not.toHaveClass("flash-up");
  });

  it("does not flash on an unchanged price", async () => {
    renderPanels();
    await screen.findByTestId("row-AAPL");
    act(() => MockEventSource.last.emit(tick("AAPL", 190, "flat", 100)));
    const cell = screen.getByTestId("price-AAPL");
    expect(cell).not.toHaveClass("flash-up");
    expect(cell).not.toHaveClass("flash-down");
  });

  it("remounts the price cell on every tick so the animation restarts", async () => {
    renderPanels();
    await screen.findByTestId("row-AAPL");
    act(() => MockEventSource.last.emit(tick("AAPL", 191, "up", 100)));
    const first = screen.getByTestId("price-AAPL");
    act(() => MockEventSource.last.emit(tick("AAPL", 192, "up", 101)));
    expect(screen.getByTestId("price-AAPL")).not.toBe(first);
  });
});

describe("sparkline and change", () => {
  it("fills in as updates arrive and shows change since load", async () => {
    renderPanels();
    await screen.findByTestId("row-AAPL");
    act(() => MockEventSource.last.emit(tick("AAPL", 100, "up", 100)));
    expect(screen.queryByTestId("sparkline")).not.toBeInTheDocument();
    act(() => MockEventSource.last.emit(tick("AAPL", 110, "up", 101)));
    expect(screen.getByTestId("sparkline")).toBeInTheDocument();
    expect(screen.getByTestId("change-AAPL")).toHaveTextContent("+10.00%");
  });
});

describe("watchlist CRUD", () => {
  it("lists the tickers from the API", async () => {
    renderPanels();
    expect(await screen.findByTestId("row-AAPL")).toBeInTheDocument();
    expect(screen.getByTestId("row-MSFT")).toBeInTheDocument();
  });

  it("adds a ticker", async () => {
    renderPanels();
    await screen.findByTestId("row-AAPL");
    await userEvent.type(screen.getByLabelText("Add ticker"), "pypl");
    await userEvent.click(screen.getByRole("button", { name: "Add" }));
    expect(await screen.findByTestId("row-PYPL")).toBeInTheDocument();
    expect(calls).toContainEqual({ method: "POST", path: "/api/watchlist", body: '{"ticker":"pypl"}' });
    expect(screen.getByLabelText("Add ticker")).toHaveValue("");
  });

  it("removes a ticker", async () => {
    renderPanels();
    await screen.findByTestId("row-MSFT");
    await userEvent.click(screen.getByRole("button", { name: "Remove MSFT" }));
    await waitFor(() => expect(screen.queryByTestId("row-MSFT")).not.toBeInTheDocument());
    expect(calls).toContainEqual({ method: "DELETE", path: "/api/watchlist/MSFT", body: undefined });
  });

  it("shows the server error when adding fails", async () => {
    renderPanels();
    await screen.findByTestId("row-AAPL");
    failNextPost = 409;
    await userEvent.type(screen.getByLabelText("Add ticker"), "AAPL");
    await userEvent.click(screen.getByRole("button", { name: "Add" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("409");
  });
});

describe("selected ticker chart", () => {
  it("selects the first ticker by default", async () => {
    renderPanels();
    await waitFor(() => expect(screen.getByTestId("chart-ticker")).toHaveTextContent("AAPL"));
  });

  it("loads the clicked ticker's history into the chart", async () => {
    renderPanels();
    await screen.findByTestId("row-MSFT");
    act(() => MockEventSource.last.emit(tick("AAPL", 190, "up", 100)));
    act(() => MockEventSource.last.emit(tick("MSFT", 420, "up", 100)));
    await userEvent.click(screen.getByTestId("row-MSFT"));
    expect(screen.getByTestId("chart-ticker")).toHaveTextContent("MSFT");
    expect(chartMock.setData).toHaveBeenLastCalledWith([{ time: 100, value: 420 }]);
  });

  it("appends live ticks for the selected ticker only", async () => {
    renderPanels();
    await waitFor(() => expect(screen.getByTestId("chart-ticker")).toHaveTextContent("AAPL"));
    chartMock.update.mockClear();
    act(() => MockEventSource.last.emit(tick("MSFT", 421, "up", 101)));
    expect(chartMock.update).not.toHaveBeenCalled();
    act(() => MockEventSource.last.emit(tick("AAPL", 191, "up", 102)));
    expect(chartMock.update).toHaveBeenLastCalledWith({ time: 102, value: 191 });
  });

  it("removes the chart on unmount", async () => {
    const { unmount } = renderPanels();
    await screen.findByTestId("row-AAPL");
    unmount();
    expect(chartMock.remove).toHaveBeenCalled();
  });
});
