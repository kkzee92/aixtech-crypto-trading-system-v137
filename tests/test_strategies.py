import pandas as pd
from crypto_trading.strategies import generate_signals
from crypto_trading.data import generate_synthetic

def test_generate_signals():
    df = generate_synthetic(n=100)
    signals = generate_signals(df, "major")
    assert isinstance(signals, list)
    assert len(signals) >= 1
    assert "side" in signals[0]
    assert "stoch_rsi" in signals[0] or "score" in signals[0]
