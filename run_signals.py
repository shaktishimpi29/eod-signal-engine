"""Command-line interface for the EOD signal engine.

Examples
--------
    python run_signals.py --demo
    python run_signals.py -t SPY QQQ AAPL NVDA --out signals.csv
    python run_signals.py -t SPY --backtest --plot
    python run_signals.py --csv mydata.csv -t MYSTOCK --backtest
"""
from __future__ import annotations

import argparse
import sys

import pandas as pd

from eod_signals import DEFAULT_WEIGHTS, get_eod, latest_signal, walk_forward

DEFAULT_WATCHLIST = [
    "SPY", "QQQ", "AAPL", "MSFT", "NVDA",
    "AMZN", "META", "GOOGL", "TSLA", "AMD",
]


def rank_watchlist(tickers, demo, csv, period) -> pd.DataFrame:
    rows = []
    for t in tickers:
        try:
            df = get_eod(t, demo=demo, csv=csv, period=period)
            s = latest_signal(df)
        except Exception as exc:
            print(f"  ! {t}: {exc}", file=sys.stderr)
            continue
        row = {"ticker": t, "date": s["date"], "close": s["close"],
               "score": s["score"], "action": s["action"],
               "rsi14": s["rsi14"]}
        row.update({f"f_{k}": v for k, v in s["factors"].items()})
        rows.append(row)
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)


def run_backtest(ticker, demo, csv, period, plot):
    df = get_eod(ticker, demo=demo, csv=csv, period=period)
    res = walk_forward(df)
    tag = " [DEMO]" if demo else ""
    print(f"\nWalk-forward backtest — {ticker}{tag}\n" + "-" * 48)
    s, b = res["strategy"], res["buy_hold"]
    print(f"  {'':16}{'Strategy':>12}{'Buy&Hold':>12}")
    print(f"  {'total return':16}{s['total_return']:>11.1%}{b['total_return']:>12.1%}")
    print(f"  {'sharpe':16}{s['sharpe']:>12.2f}{b['sharpe']:>12.2f}")
    print(f"  {'max drawdown':16}{s['max_drawdown']:>11.1%}{b['max_drawdown']:>12.1%}")
    print(f"  {'exposure':16}{s['exposure']:>11.1%}{'100.0%':>12}")
    print(f"  {'num trades':16}{s['num_trades']:>12}")
    if plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        ax = res["equity"].plot(figsize=(10, 4), color=["#D4AF37", "#7B1E3A"], lw=1.6)
        ax.set_title(f"EOD signal strategy vs buy & hold — {ticker}{tag}")
        ax.set_ylabel("Growth of $1")
        ax.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig("signal_backtest.png", dpi=130)
        print("\nSaved: signal_backtest.png")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="EOD multi-factor signal engine.")
    p.add_argument("-t", "--tickers", nargs="+", default=DEFAULT_WATCHLIST)
    p.add_argument("--period", default="2y")
    p.add_argument("--demo", action="store_true", help="synthetic data, no network")
    p.add_argument("--csv", default=None, help="load EOD data from a CSV file")
    p.add_argument("--backtest", action="store_true", help="walk-forward test (first ticker)")
    p.add_argument("--plot", action="store_true", help="save backtest chart")
    p.add_argument("--out", default=None, help="save ranked signals to CSV")
    args = p.parse_args(argv)

    if args.backtest:
        run_backtest(args.tickers[0], args.demo, args.csv, args.period, args.plot)
        return 0

    tag = " [DEMO]" if args.demo else ""
    print(f"EOD signals{tag} — weights: " +
          ", ".join(f"{k} {v:.0%}" for k, v in DEFAULT_WEIGHTS.items()) + "\n")
    ranked = rank_watchlist(args.tickers, args.demo, args.csv, args.period)
    if ranked.empty:
        print("No signals produced.")
        return 0
    pd.set_option("display.width", 170)
    pd.set_option("display.max_columns", 25)
    print(ranked.to_string(index=False))
    if args.out:
        ranked.to_csv(args.out, index=False)
        print(f"\nSaved ranked signals -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
