"""Multi-factor adaptive strategies per asset class (v126)."""
import pandas as pd
import numpy as np
from typing import List, Dict, Any

def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / (loss + 1e-8)
    return 100 - (100 / (1 + rs))

def _macd_hist(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    return macd - signal_line

def _bb_percent_b(series: pd.Series, period: int = 20, std_dev: float = 2.0) -> pd.Series:
    ma = series.rolling(period).mean()
    std = series.rolling(period).std()
    upper = ma + std_dev * std
    lower = ma - std_dev * std
    return (series - lower) / (upper - lower + 1e-8)

def _keltner_percent(series: pd.Series, high: pd.Series, low: pd.Series, period: int = 20, atr_mult: float = 2.0) -> pd.Series:
    ma = series.ewm(span=period, adjust=False).mean()
    tr = pd.concat([high - low, (high - series.shift()).abs(), (low - series.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    upper = ma + atr_mult * atr
    lower = ma - atr_mult * atr
    return (series - lower) / (upper - lower + 1e-8)

def _cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    tp = (high + low + close) / 3
    sma = tp.rolling(period).mean()
    mad = tp.rolling(period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    return (tp - sma) / (0.015 * mad + 1e-8)

def _stochastic(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    lowest_low = low.rolling(period).min()
    highest_high = high.rolling(period).max()
    return 100 * (close - lowest_low) / (highest_high - lowest_low + 1e-8)

def _williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    highest_high = high.rolling(period).max()
    lowest_low = low.rolling(period).min()
    return -100 * (highest_high - close) / (highest_high - lowest_low + 1e-8)

def _adx_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    plus_dm = high.diff().clip(lower=0)
    minus_dm = (-low.diff()).clip(lower=0)
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    plus_di = 100 * (plus_dm.rolling(period).mean() / (tr.rolling(period).mean() + 1e-8))
    minus_di = 100 * (minus_dm.rolling(period).mean() / (tr.rolling(period).mean() + 1e-8))
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-8)
    return float(dx.rolling(period).mean().iloc[-1] or 0)

def _mfi_proxy(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 14) -> float:
    """Simplified Money Flow Index proxy."""
    tp = (high + low + close) / 3
    mf = tp * volume
    pos_mf = mf.where(tp > tp.shift(1), 0).rolling(period).sum()
    neg_mf = mf.where(tp < tp.shift(1), 0).rolling(period).sum()
    mfr = pos_mf / (neg_mf + 1e-8)
    mfi = 100 - (100 / (1 + mfr))
    return float(mfi.iloc[-1] or 50)

def _obv_proxy(close: pd.Series, volume: pd.Series) -> float:
    """On-Balance Volume proxy normalized."""
    direction = np.sign(close.diff().fillna(0))
    obv = (direction * volume).cumsum()
    return float(obv.iloc[-1] / (volume.mean() + 1e-8) or 0)

def _supertrend_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 10, mult: float = 3.0) -> float:
    """Simple Supertrend-like direction proxy (1 up, -1 down)."""
    atr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1).rolling(period).mean()
    hl2 = (high + low) / 2
    upper = hl2 + mult * atr
    lower = hl2 - mult * atr
    # Simple trailing logic proxy on last bar
    if close.iloc[-1] > upper.iloc[-2] if len(upper) > 1 else 0:
        return 1.0
    elif close.iloc[-1] < lower.iloc[-2] if len(lower) > 1 else 0:
        return -1.0
    return 0.0

def generate_signals(df: pd.DataFrame, asset_class: str = "major") -> List[Dict[str, Any]]:
    if len(df) < 50:
        return []
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]
    vol = close.pct_change().rolling(20).std().iloc[-1] or 0.02
    adaptive_thresh = max(1.5, min(3.0, 2.0 + (vol - 0.02) * 20))

    rsi = _rsi(close).iloc[-1]
    macd_h = _macd_hist(close).iloc[-1]
    bb_b = _bb_percent_b(close).iloc[-1]
    keltner_b = _keltner_percent(close, high, low).iloc[-1]
    cci = _cci(high, low, close).iloc[-1]
    stoch = _stochastic(high, low, close).iloc[-1]
    will_r = _williams_r(high, low, close).iloc[-1]
    adx = _adx_proxy(high, low, close)
    mfi = _mfi_proxy(high, low, close, volume)
    obv = _obv_proxy(close, volume)
    st_dir = _supertrend_proxy(high, low, close)
    ema9 = close.ewm(span=9).mean().iloc[-1]
    ema21 = close.ewm(span=21).mean().iloc[-1]
    ema50 = close.ewm(span=50).mean().iloc[-1]
    ema200 = close.ewm(span=200).mean().iloc[-1] if len(close) > 200 else close.ewm(span=100).mean().iloc[-1]
    trend = 1 if (ema9 > ema21 > ema50 > ema200) else (-1 if (ema9 < ema21 < ema50 < ema200) else 0)

    vol_delta = (volume.diff().fillna(0) * np.sign(close.diff().fillna(0))).rolling(10).mean().iloc[-1]
    vol_ma = volume.rolling(20).mean().iloc[-1] or 1
    vol_confirm = volume.iloc[-1] > vol_ma * 1.2
    liquidity = df.get("liquidity_proxy", volume).iloc[-1] if "liquidity_proxy" in df.columns else vol_ma
    funding = df.get("funding_proxy", pd.Series([0])).iloc[-1] if "funding_proxy" in df.columns else 0

    # Base weights
    if asset_class in ("high_vol", "small_alt"):
        rsi_w, bb_w, macd_w, stoch_w, cci_w, will_w, adx_w, mfi_w = 0.18, 0.14, 0.10, 0.18, 0.10, 0.10, 0.08, 0.12
        thresh_mult = 1.3
    elif asset_class == "stable":
        rsi_w, bb_w, macd_w, stoch_w, cci_w, will_w, adx_w, mfi_w = 0.14, 0.38, 0.08, 0.10, 0.06, 0.08, 0.04, 0.12
        thresh_mult = 0.6
    elif asset_class == "perp":
        rsi_w, bb_w, macd_w, stoch_w, cci_w, will_w, adx_w, mfi_w = 0.18, 0.14, 0.22, 0.10, 0.08, 0.08, 0.08, 0.12
        thresh_mult = 1.05
    elif asset_class == "defi":
        rsi_w, bb_w, macd_w, stoch_w, cci_w, will_w, adx_w, mfi_w = 0.16, 0.16, 0.18, 0.12, 0.10, 0.08, 0.08, 0.12
        thresh_mult = 1.1
    else:
        rsi_w, bb_w, macd_w, stoch_w, cci_w, will_w, adx_w, mfi_w = 0.18, 0.16, 0.18, 0.12, 0.08, 0.08, 0.08, 0.12
        thresh_mult = 1.0

    # Dynamic regime adaptation
    if abs(trend) == 1 and adx > 22 and vol_confirm and st_dir == trend:
        thresh_mult *= 0.7
    elif adx < 12:
        thresh_mult *= 1.2

    # Funding bias for perps (paper)
    funding_bias = -np.tanh(funding * 1000) * 0.05 if asset_class == "perp" else 0

    score = (
        (50 - rsi) / 50 * rsi_w +
        (0.5 - bb_b) * 2 * bb_w +
        (0.5 - keltner_b) * 1.5 * 0.05 +
        np.tanh(macd_h / (close.iloc[-1] * 0.001 + 1e-8)) * macd_w +
        (50 - stoch) / 50 * stoch_w +
        np.tanh(cci / 100) * cci_w +
        (will_r / -100) * will_w +
        np.tanh(vol_delta / (vol_ma + 1e-8)) * 0.07 +
        (adx / 50) * adx_w * (1 if trend != 0 else 0.5) +
        (50 - mfi) / 50 * mfi_w +
        np.tanh(obv / 10) * 0.04 +
        st_dir * 0.06 +
        (np.log1p(liquidity) / 20) * 0.05 if asset_class == "defi" else 0 +
        funding_bias
    ) * (1 if trend >= 0 else -1)

    signals = []
    last_close = float(close.iloc[-1])
    if score > adaptive_thresh * thresh_mult * 0.22:
        signals.append({
            "side": "buy",
            "asset_class": asset_class,
            "price": last_close,
            "score": float(score),
            "rsi": float(rsi),
            "bb_percent_b": float(bb_b),
            "keltner_percent": float(keltner_b),
            "cci": float(cci),
            "macd_hist": float(macd_h),
            "stochastic": float(stoch),
            "williams_r": float(will_r),
            "adx_proxy": float(adx),
            "mfi": float(mfi),
            "obv_proxy": float(obv),
            "supertrend_dir": float(st_dir),
            "vol_confirm": bool(vol_confirm),
            "reason": "multi_factor_bullish_v126"
        })
    elif score < -adaptive_thresh * thresh_mult * 0.22:
        signals.append({
            "side": "sell",
            "asset_class": asset_class,
            "price": last_close,
            "score": float(score),
            "rsi": float(rsi),
            "bb_percent_b": float(bb_b),
            "keltner_percent": float(keltner_b),
            "cci": float(cci),
            "macd_hist": float(macd_h),
            "stochastic": float(stoch),
            "williams_r": float(will_r),
            "adx_proxy": float(adx),
            "mfi": float(mfi),
            "obv_proxy": float(obv),
            "supertrend_dir": float(st_dir),
            "vol_confirm": bool(vol_confirm),
            "reason": "multi_factor_bearish_v126"
        })
    else:
        signals.append({
            "side": "hold",
            "asset_class": asset_class,
            "price": last_close,
            "score": float(score),
            "adx_proxy": float(adx),
            "reason": "neutral"
        })
    return signals
