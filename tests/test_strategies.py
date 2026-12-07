import pytest
from crypto_trading.strategies import generate_signals
from crypto_trading.data import generate_synthetic_candles

def test_generate_signals_major():
    df = generate_synthetic_candles(100, "major")
    signals = generate_signals(df, "major")
    assert len(signals) >= 1
    assert "side" in signals[-1]
    assert signals[-1]["side"] in ("buy", "sell", "hold")

def test_generate_signals_defi():
    df = generate_synthetic_candles(100, "defi")
    signals = generate_signals(df, "defi")
    assert len(signals) >= 1

def test_generate_signals_perp():
    df = generate_synthetic_candles(100, "perp")
    signals = generate_signals(df, "perp")
    assert len(signals) >= 1
