"""Which tickers need prices: the union of watchlist and held positions."""

from pathlib import Path

from db import connect


def watched_tickers(db_path: Path) -> list[str]:
    """Sorted tickers on the watchlist or held in positions."""
    conn = connect(db_path)
    rows = conn.execute(
        "SELECT ticker FROM watchlist UNION SELECT ticker FROM positions ORDER BY ticker"
    ).fetchall()
    conn.close()
    return [r["ticker"] for r in rows]
