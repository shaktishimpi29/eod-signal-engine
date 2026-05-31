# EOD Signal Engine

![Python](https://img.shields.io/badge/Python-7B1E3A?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-7B1E3A?style=flat-square&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-7B1E3A?style=flat-square&logo=numpy&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-D4AF37?style=flat-square)

A **multi-factor end-of-day signal engine**. It ingests daily OHLCV data,
computes a panel of classic technical indicators, blends them into a single
composite score per ticker, and ranks a watchlist into **STRONG BUY → STRONG
SELL** each evening. A built-in walk-forward backtest checks that the signal has
edge versus buy-and-hold.

Designed to run on **EOD data** — perfect for a nightly routine: pull the day's
closes, regenerate signals, review the ranked list before the next open.

## Factors

| Factor | Weight | Idea |
|---|---|---|
| Trend | 30% | price vs 50/200 SMA, golden/death-cross regime |
| Momentum | 20% | 3- and 6-month total return (tanh-squashed) |
| Mean reversion | 15% | 20-day z-score + Bollinger %B (fade extremes) |
| MACD | 15% | histogram sign and whether it's expanding |
| Breakout | 10% | position within the 52-week high/low channel |
| RSI | 10% | oversold (<30) / overbought (>70) tilt |

Each factor outputs a score in `[-1, +1]`; the weighted blend is mapped to a
discrete action. Weights live in `eod_signals/signals.py` (`DEFAULT_WEIGHTS`) —
tune them to your style.

## Quick start

```bash
pip install -r requirements.txt

python run_signals.py --demo                       # offline synthetic run
python run_signals.py -t SPY QQQ AAPL NVDA AMD     # live EOD via yfinance
python run_signals.py -t SPY --backtest --plot      # walk-forward test + chart
python run_signals.py --csv mydata.csv -t MYSTOCK   # use your own EOD CSV
python run_signals.py -t SPY QQQ NVDA --out signals.csv
```

Sample ranked output:

```
ticker       date   close  score      action  rsi14  f_trend  f_momentum ...
 GOOGL 2026-05-29  194.62  0.611  STRONG BUY   57.2      1.0       0.916  ...
  MSFT 2026-05-29 1710.18  0.374         BUY   57.3      1.0       0.998  ...
   ...
   SPY 2026-05-29   54.65 -0.521 STRONG SELL   31.4     -1.0      -0.939  ...
```

## Using your own EOD data

Any provider works (EOD Historical Data, Stooq, Alpha Vantage, Norgate, your
broker's export). Save a CSV with a date column plus OHLCV:

```csv
date,open,high,low,close,volume
2026-05-27,184.10,186.40,183.55,185.90,28450000
2026-05-28,186.00,188.20,185.10,187.75,31010000
```

Then: `python run_signals.py --csv your_file.csv -t TICKER`
(`Adj Close` is accepted in place of `close`; volume is optional.)

## Walk-forward backtest

Goes long the next day when the score clears an entry threshold, exits to cash
when it drops below an exit threshold — signals computed on closed bars and
applied with a one-day lag, so there's no look-ahead. Reports total return,
Sharpe, max drawdown, exposure, and trade count against buy-and-hold. It's a
sanity check; for full options backtests see my
[options-strategy-backtester](https://github.com/shaktishimpi29/options-strategy-backtester).

## Layout

```
run_signals.py              # CLI: rank watchlist / run backtest
eod_signals/
  indicators.py             # SMA, EMA, RSI, MACD, ATR, Bollinger, z-score, ...
  signals.py                # per-factor signals + weighted composite score
  backtest.py               # walk-forward long/flat validation
  data.py                   # yfinance (live) + CSV + synthetic (--demo)
  __init__.py
```

## Notes

- Signals are a research aid, not trade instructions. Validate on your own data
  and timeframe before risking capital.
- For research and educational use only — **not financial advice**.

## License

MIT © 2026 Shaktiprasad Shimpi
