# Cyber and Data Security Architecture (v126 Zero-Trust)

## Threat Model
- API key or credential leakage
- Data exfiltration of signals, positions, or strategies
- Market data manipulation or anomalous regimes
- Strategy reverse engineering
- Supply-chain / dependency risks
- Insider or process-level privilege escalation
- Privacy leakage of signal scores via side channels

## Security Layers

### 1. Identity & Access
- No hard-coded secrets. Environment or encrypted vault only.
- Scoped, short-lived credentials (read-only for research).
- Principle of least privilege per module.
- Key rotation stubs noted in audit logs (dual-key ready).

### 2. Data Protection
- Expanded redaction of secrets in all logs and outputs (including 0x/ETH/BTC/SOL patterns, JWTs, cloud keys, Stripe, Google, hex private keys, mnemonics, Telegram bot tokens, Discord tokens, Binance/Bybit-style, long secrets).
- HMAC-signed audit entries.
- Merkle tree integrity for the audit log.
- Differential privacy noise stubs for sensitive numerical outputs (research).
- Optional encryption stubs for sensitive research data.
- No plaintext sensitive data persisted beyond necessity.

### 3. Runtime Protection
- Adaptive token-bucket rate limiting with burst capacity (enhanced capacity in v126).
- Multi-stat anomaly detection (volatility, residual, autocorrelation, entropy, spectral proxies, Keltner/ATR normalized) + dedicated anomaly score helper.
- Circuit-breaker pattern on extreme scores or data quality failures (with success reset).
- Strict input validation on synthetic and external feeds.

### 4. Monitoring & Response
- Immutable append-only audit log with hash chaining.
- Merkle root for integrity verification.
- Alerting stubs on rate-limit hits, anomaly vetoes, or circuit-breaker trips.
- Key rotation reminders in logs.

### 5. Secure Development
- Paper-only by default.
- CI includes basic secret scanning and unit tests.
- Dependency pinning recommended.

## Asset Class Considerations
- **Major / Large-alt**: Balanced multi-factor (RSI + BB + Keltner + MACD + Stochastic + Williams %R + CCI + ADX + MFI + OBV + Supertrend) with multi-horizon confirmation.
- **Mid / Small / High-vol**: Higher oscillator and CCI/Williams/MFI weight, wider adaptive thresholds, volume proxy + confirmation emphasis.
- **Stable**: Tighter thresholds, mean-reversion bias (higher BB/Keltner), lower volatility sensitivity.
- **Perp**: Funding-aware proxies and bias, moderate leverage awareness in sizing (paper only).
- **DeFi**: Liquidity proxy weighting + on-chain proxies.

All strategies remain paper-only. No live execution path is implemented.
