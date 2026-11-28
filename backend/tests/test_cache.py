"""Price cache tests."""

from market.cache import PriceCache


def test_first_price_has_flat_direction():
    cache = PriceCache()
    update = cache.update("AAPL", 190.0, timestamp=1.0)
    assert (update.price, update.previous_price, update.direction) == (190.0, 190.0, "flat")


def test_second_price_tracks_previous_and_direction():
    cache = PriceCache()
    cache.update("AAPL", 190.0)
    up = cache.update("AAPL", 191.0)
    down = cache.update("AAPL", 190.5)
    assert (up.previous_price, up.direction) == (190.0, "up")
    assert (down.previous_price, down.direction) == (191.0, "down")


def test_get_unknown_ticker_is_none():
    assert PriceCache().get("AAPL") is None


def test_snapshot_sorted_and_serializable():
    cache = PriceCache()
    cache.update("MSFT", 400.0, timestamp=2.0)
    cache.update("AAPL", 190.0, timestamp=1.0)
    snap = cache.snapshot()
    assert [u.ticker for u in snap] == ["AAPL", "MSFT"]
    assert snap[0].to_dict() == {
        "ticker": "AAPL", "price": 190.0, "previous_price": 190.0,
        "timestamp": 1.0, "direction": "flat",
    }  # fmt: skip
