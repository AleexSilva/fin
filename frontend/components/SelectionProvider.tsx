"use client";

import { createContext, useContext, useState, type ReactNode } from "react";

interface SelectionValue {
  selected: string | null;
  select: (ticker: string | null) => void;
}

const SelectionContext = createContext<SelectionValue>({ selected: null, select: () => {} });

/** Holds the ticker shown in the main chart; the watchlist sets it. */
export function SelectionProvider({ children }: { children: ReactNode }) {
  const [selected, select] = useState<string | null>(null);
  return <SelectionContext.Provider value={{ selected, select }}>{children}</SelectionContext.Provider>;
}

export function useSelection(): SelectionValue {
  return useContext(SelectionContext);
}
