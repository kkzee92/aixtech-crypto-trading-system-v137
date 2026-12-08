# Trading Strategies (v137)

Paper-only multi-factor adaptive signals per asset class.

## Indicators Used
- RSI (14)
- MACD histogram
- Bollinger %B
- Donchian channel position (20)
- Supertrend proxy
- Enhanced Keltner channel position
- CCI (20)
- Stochastic (14)
- Williams %R (14)
- Momentum (10)
- Rate of Change (ROC, multi-period 6/12/24, volume-weighted)
- Money Flow Index (MFI, 14) proxy
- Chaikin Money Flow (CMF, 20) proxy
- ADX proxy
- Parabolic SAR direction proxy
- OBV proxy / volume confirmation
- Ichimoku cloud proxy
- VWAP deviation proxy
- Heikin-Ashi direction proxy
- Volume profile / VPOC concentration stub
- True Strength Index (TSI) proxy
- Vortex Indicator proxy
- Pivot Points proxy
- Elder Ray proxy
- Aroon Oscillator proxy
- Chaikin Oscillator proxy
- Stochastic RSI proxy
- Ultimate Oscillator proxy
- Force Index proxy
- Multi-horizon EMAs (9/21/50/200)
- Multi-timeframe alignment stub
- Returns entropy for regime weighting
- Hurst exponent proxy for trend vs mean-reversion
- ATR (Average True Range) for volatility adaptation
- Drawdown proxy
- Volume delta and confirmation
- Liquidity proxy (for DeFi/Meme)
- Volume-weighted regime scoring
- Adaptive multi-horizon weighting

## Asset Class Adaptation
Weights and thresholds adapt based on asset class (major, high_vol/small_alt/meme, stable, perp, defi) and detected regime (trend strength via ADX + multi-horizon + Supertrend/SAR/Ichimoku/Heikin-Ashi/Vortex/Pivot/Elder/Aroon/StochRSI/UO/Force alignment + volume/OBV/MFI/CMF/Chaikin confirmation + multi-TF + entropy + Hurst + ATR-normalized vol + drawdown + TSI).

## Risk Gates
Signals are subject to adaptive thresholds (scaled by ATR and drawdown) and can be vetoed by anomaly detection (volatility spikes, residual extremes, autocorrelation, entropy extremes, Hurst extremes, ATR extremes, drawdown extremes, TSI extremes, etc.). Circuit breakers protect against cascading issues.

## Output
Signals include side (buy/sell/hold), score, key indicator values (including MFI, TSI, Vortex, Pivot, Elder, Aroon, Chaikin, StochRSI, UO, Force, multi-ROC, Hurst, ATR, drawdown), and reason. All paper-only; no execution.
