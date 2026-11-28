/** Number formatting helpers. */

const usd = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});

export function formatUsd(value: number): string {
  return usd.format(value);
}

export function formatPercent(value: number): string {
  const sign = value > 0 ? "+" : "";
  return `${sign}${value.toFixed(2)}%`;
}

/** Share quantity with up to 4 decimals and no trailing zeros. */
export function formatQuantity(value: number): string {
  return Number(value.toFixed(4)).toString();
}
