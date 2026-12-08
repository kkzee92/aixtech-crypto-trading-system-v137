"""Synthetic data helpers for paper-only research (v137)."""
import pandas as pd
import numpy as np

def generate_synthetic(n: int = 200, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    prices = 100 + np.cumsum(rng.normal(0, 1.5, n))
    high = prices + rng.uniform(0.5, 2.0, n)
    low = prices - rng.uniform(0.5, 2.0, n)
    volume = rng.uniform(1000, 5000, n)
    open_ = np.roll(prices, 1)
    open_[0] = prices[0]
    return pd.DataFrame({"open": open_, "close": prices, "high": high, "low": low, "volume": volume})
