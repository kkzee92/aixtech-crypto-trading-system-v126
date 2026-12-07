# AIxTech Crypto Trading System v126

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class (RSI, MACD, Bollinger %B, Keltner %B, CCI, Stochastic, Williams %R, ADX proxy, MFI proxy, OBV proxy, Supertrend direction proxy, multi-horizon EMA 9/21/50/200 confirmation, enhanced volume delta and liquidity proxies, adaptive volatility and regime thresholds with volume/trend confirmation, funding bias for perps), advanced anomaly detection, and strengthened zero-trust cyber and data security architecture including differential privacy stubs, expanded redaction (exchanges, long secrets), and key rotation notes. Research and educational purposes only.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
Builds on previous versions (v11–v125) and AI coding-agent harness patterns from zeekiankok92. v126 enhancements include:

- Refined asset-class strategies with MFI, OBV, Supertrend proxies, dynamic regime-adaptive weighting, multi-horizon confirmation + Supertrend alignment, volume delta, liquidity proxy for DeFi, funding bias for perps
- Advanced risk gates with multi-stat, residual, correlation, autocorrelation, entropy, spectral, and ATR/Keltner-normalized anomaly vetoes + circuit-breaker stubs + new anomaly score helper
- Strengthened zero-trust security: expanded secret redaction (API keys, tokens, private keys, 0x/ETH/BTC/SOL patterns, JWTs, AWS/Google/Stripe/hex keys, mnemonics, Telegram bot tokens, Discord tokens, Binance/Bybit-style keys, long secrets), HMAC-signed Merkle audit logs with improved key rotation stubs, adaptive token-bucket rate limiting with burst, differential privacy noise stubs for sensitive outputs, input validation, optional encryption stubs, and circuit-breaker patterns
- Synthetic data mode by default for CI and safe agent development
- CI gates (tests, basic security checks)

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class mid_alt
PYTHONPATH=src python -m crypto_trading demo --asset-class perp
PYTHONPATH=src python -m crypto_trading demo --asset-class high_vol
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
