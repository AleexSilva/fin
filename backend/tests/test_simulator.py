"""Simulator and GBM math tests."""

import math
import statistics

from market.profiles import SEED_PRICES
from market.simulator import SECONDS_PER_TRADING_YEAR, Simulator, gbm_step
from market.source import MarketDataSource

TICKERS = list(SEED_PRICES)


def test_gbm_step_zero_shock_applies_drift_minus_half_variance():
    result = gbm_step(100.0, drift=0.1, vol=0.2, dt=1.0, shock=0.0)
    assert math.isclose(result, 100.0 * math.exp(0.1 - 0.5 * 0.04))


def test_gbm_step_zero_vol_is_pure_drift():
    assert math.isclose(gbm_step(100.0, 0.1, 0.0, 1.0, shock=2.5), 100.0 * math.exp(0.1))


def test_gbm_step_shock_scales_with_vol_and_sqrt_dt():
    up = gbm_step(100.0, 0.0, 0.2, 0.25, shock=1.0)
    assert math.isclose(up, 100.0 * math.exp(-0.5 * 0.04 * 0.25 + 0.2 * 0.5))


def test_is_a_market_data_source():
    assert isinstance(Simulator(), MarketDataSource)
    assert Simulator().interval == 0.5


def test_first_step_starts_near_seed_prices():
    prices = Simulator(seed=1).step(TICKERS)
    for ticker, seed_price in SEED_PRICES.items():
        assert abs(prices[ticker] / seed_price - 1) < 0.1


def test_prices_stay_positive_and_rounded_over_many_steps():
    sim = Simulator(seed=2, event_prob=0.05)
    for _ in range(2000):
        prices = sim.step(TICKERS)
    assert all(p > 0 and p == round(p, 2) for p in prices.values())


def test_seeded_simulator_is_deterministic():
    assert Simulator(seed=7).step(TICKERS) == Simulator(seed=7).step(TICKERS)


def test_unknown_ticker_gets_a_price_and_keeps_moving():
    sim = Simulator(seed=3)
    first = sim.step(["PYPL"])["PYPL"]
    assert 40 < first < 320
    assert sim.step(["PYPL"])["PYPL"] != first


def test_events_produce_moves_of_two_to_five_percent():
    sim = Simulator(seed=4, event_prob=1.0, time_scale=0.0)
    before = sim.step(["AAPL"])["AAPL"]
    after = sim.step(["AAPL"])["AAPL"]
    assert 0.0199 <= abs(after / before - 1) <= 0.0501


def test_no_events_with_zero_probability_and_time():
    sim = Simulator(seed=4, event_prob=0.0, time_scale=0.0)
    assert sim.step(["AAPL"])["AAPL"] == sim.step(["AAPL"])["AAPL"] == 190.0


def test_log_return_volatility_matches_parameter():
    sim = Simulator(seed=5, event_prob=0.0)
    ticker, series = "PYPL", []
    for _ in range(5000):
        series.append(sim._next_price(ticker, {"tech": 0.0, "finance": 0.0}))
        sim._prices[ticker] = series[-1]
    returns = [math.log(b / a) for a, b in zip(series, series[1:])]
    expected = 0.28 * math.sqrt(0.5 * 100.0 / SECONDS_PER_TRADING_YEAR)
    assert math.isclose(statistics.stdev(returns), expected, rel_tol=0.1)


def test_same_group_tickers_are_correlated_more_than_cross_group():
    sim = Simulator(seed=6, event_prob=0.0)
    last, moves = sim.step(["AAPL", "MSFT", "JPM"]), {"AAPL": [], "MSFT": [], "JPM": []}
    for _ in range(3000):
        now = sim.step(list(moves))
        for t in moves:
            moves[t].append(math.log(now[t] / last[t]))
        last = now
    same = statistics.correlation(moves["AAPL"], moves["MSFT"])
    cross = statistics.correlation(moves["AAPL"], moves["JPM"])
    assert same > 0.4 and abs(cross) < 0.15
