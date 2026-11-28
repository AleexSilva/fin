const WIDTH = 80;
const HEIGHT = 24;

/** Tiny SVG line of recent prices; empty until two points exist. */
export function Sparkline({ values, up }: { values: number[]; up: boolean }) {
  if (values.length < 2) return <svg width={WIDTH} height={HEIGHT} aria-hidden />;
  const min = Math.min(...values);
  const range = Math.max(...values) - min || 1;
  const points = values
    .map((v, i) => {
      const x = (i / (values.length - 1)) * WIDTH;
      const y = HEIGHT - 2 - ((v - min) / range) * (HEIGHT - 4);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
  return (
    <svg width={WIDTH} height={HEIGHT} data-testid="sparkline" aria-hidden>
      <polyline
        points={points}
        fill="none"
        strokeWidth={1.5}
        className={up ? "stroke-up" : "stroke-down"}
      />
    </svg>
  );
}
