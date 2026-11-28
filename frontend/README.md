# FinAlly frontend

Next.js (TypeScript) static export, served by the FastAPI backend.

```bash
npm run dev     # dev server (proxy /api to the backend yourself)
npm test        # vitest component and hook tests
npm run build   # static export to out/
```

- `lib/` types, API client, price state reducer, portfolio math, treemap layout
- `hooks/` SSE price stream, portfolio polling
- `components/` dashboard shell (panel slots), header, connection dot, heatmap, P&L chart, positions table, trade bar
