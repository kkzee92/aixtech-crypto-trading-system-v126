# Trading Strategies (v126)

## Multi-Factor Adaptive Framework
Each asset class receives a weighted combination of:
- RSI (relative strength)
- Bollinger %B (mean-reversion / breakout)
- Keltner Channel %B proxy
- MACD histogram (momentum)
- Stochastic Oscillator
- Williams %R
- CCI (Commodity Channel Index)
- ADX proxy (trend strength)
- MFI proxy (Money Flow Index)
- OBV proxy (On-Balance Volume)
- Supertrend direction proxy
- Multi-horizon EMA (9/21/50/200) trend filter + Supertrend alignment
- Volume delta proxy + volume confirmation
- Liquidity proxy (especially for DeFi)
- Funding bias (for perps)
- Adaptive threshold scaled by recent realized volatility, regime, ADX, volume, and trend strength

### Asset-Class Weights (illustrative)
| Asset Class | RSI | BB | MACD | Stoch | CCI | Will%R | ADX | MFI | Threshold Multiplier |
|-------------|-----|----|------|-------|-----|--------|-----|-----|----------------------|
| major       | 0.18|0.16| 0.18 | 0.12  | 0.08| 0.08   | 0.08| 0.12| 1.0                  |
| mid_alt     | 0.18|0.16| 0.18 | 0.12  | 0.08| 0.08   | 0.08| 0.12| 1.0                  |
| small_alt / high_vol | 0.18 | 0.14 | 0.10 | 0.18 | 0.10 | 0.10 | 0.08 | 0.12 | 1.3         |
| stable      | 0.14|0.38| 0.08 | 0.10  | 0.06| 0.08   | 0.04| 0.12| 0.6                  |
| perp        | 0.18|0.14| 0.22 | 0.10  | 0.08| 0.08   | 0.08| 0.12| 1.05                 |
| defi        | 0.16|0.16| 0.18 | 0.12  | 0.10| 0.08   | 0.08| 0.12| 1.1                  |

Strong multi-horizon trend + ADX > 22 + volume confirmation + Supertrend alignment reduces threshold. Weak ADX raises it. Signals are generated only when the composite score exceeds an adaptive threshold. All outputs are paper signals only.

## Risk Gates
- Volatility-scaled position sizing stubs
- Anomaly veto (residual, autocorrelation, entropy, spectral, Keltner-normalized) + compute_anomaly_score helper
- Rate limiter + circuit breaker on generation
- Differential privacy noise stubs on scores
- Audit of every demo run
