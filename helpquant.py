"""
Quant Club Recruitment Task 2025
Backtest: Moving Average strategy + RSI-based strategy
Run in Jupyter or save as backtest.py and run.
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from itertools import product

# --------------------------
# Helper functions / metrics
# --------------------------
def compute_sharpe(returns, trading_days=252):
    """
    Compute daily Sharpe (mean/std) and annualized Sharpe.
    returns: series of daily returns (PnL normalized by capital or price change * position)
    We'll compute daily mean/std and annualize assuming trading_days.
    """
    mean = returns.mean()
    std = returns.std(ddof=0)
    if std == 0:
        return np.nan, np.nan
    daily_sharpe = mean / std
    ann_sharpe = daily_sharpe * np.sqrt(trading_days)
    return daily_sharpe, ann_sharpe

def max_drawdown(cum_pnl):
    """
    Compute drawdown series and maximum drawdown (as positive number, e.g., 0.2 = 20%).
    cum_pnl: pd.Series index is dates
    """
    hwm = cum_pnl.cummax()
    drawdown = (cum_pnl - hwm) / hwm.replace(0, np.nan)
    # handle initial zero denom -> fill with 0
    drawdown = drawdown.fillna(0)
    max_dd = drawdown.min()  # negative number
    return drawdown, -max_dd  # return series and positive max drawdown

def simple_rsi(close, window=14):
    """
    Compute RSI (classic Wilder's RSI) without external libraries.
    """
    delta = close.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)
    # Wilder smoothing (exponential with alpha=1/window)
    ma_up = up.ewm(alpha=1/window, adjust=False).mean()
    ma_down = down.ewm(alpha=1/window, adjust=False).mean()
    rs = ma_up / ma_down
    rsi = 100 - (100 / (1 + rs))
    return rsi

# --------------------------
# Strategy implementations
# --------------------------
def ma_strategy(close, window):
    """
    Returns positions series: +1 or -1 for each day.
    Trading rule:
      Position_t = +1 if Close_t > MA_t
                 = -1 if Close_t < MA_t
    We'll define position at day t (used for next day's PnL) and we shift position forward for PnL calc.
    """
    ma = close.rolling(window=window, min_periods=1).mean()
    pos = pd.Series(np.where(close > ma, 1, -1), index=close.index)
    return pos

def rsi_mean_reversion_strategy(close, rsi_window=14, low=30, high=70):
    """
    Simple RSI mean-reversion strategy:
      If RSI < low  -> go LONG (+1)
      If RSI > high -> go SHORT (-1)
      Else keep previous position (carry last non-neutral position).
    To ensure we always have +/-1, we forward-fill the neutral days with previous position;
    initial neutral -> 0 -> set to -1 (or 0). For strict +/-1, we can default initial to -1.
    """
    rsi = simple_rsi(close, rsi_window)
    signal = pd.Series(index=close.index, dtype=int)
    signal[rsi < low] = 1
    signal[rsi > high] = -1
    # neutral days -> keep previous (carry forward)
    signal = signal.ffill().fillna(-1).astype(int)
    return signal

# --------------------------
# Backtesting engine
# --------------------------
def compute_pnl_from_positions(close, positions):
    """
    Compute daily PnL series given positions series.
    PnL_t = Position_{t-1} * (Close_t - Close_{t-1})
    We'll assume 1 share per position for simplicity.
    """
    # ensure aligned and sorted
    close = close.sort_index()
    positions = positions.reindex(close.index).ffill().fillna(0).astype(int)
    price_diff = close.diff().fillna(0)
    pnl = positions.shift(1).fillna(0) * price_diff
    cum_pnl = pnl.cumsum()
    return pnl, cum_pnl

# --------------------------
# Backtest + evaluation
# --------------------------
def evaluate_strategy(close, positions):
    pnl, cum_pnl = compute_pnl_from_positions(close, positions)
    daily_returns = pnl  # raw PnL per day (since position is number of shares, PnL is in price units)
    # For Sharpe we often use returns relative to capital. If we assume 1 share and entry price ~close.mean(),
    # we can normalize by a notional to get % returns. Here compute Sharpe on daily pnl (absolute) - it's fine
    # per assignment which defines Sharpe on R (series of daily returns).
    daily_sharpe, ann_sharpe = compute_sharpe(daily_returns)
    drawdown_series, max_dd = max_drawdown(cum_pnl)
    total_return = cum_pnl.iloc[-1]
    stats = {
        'daily_sharpe': daily_sharpe,
        'annual_sharpe': ann_sharpe,
        'max_drawdown': max_dd,
        'total_return': total_return,
        'cumulative_pnl': cum_pnl,
        'daily_pnl': pnl,
        'drawdown_series': drawdown_series
    }
    return stats

# --------------------------
# Walkthrough: download data
# --------------------------
def download_data(ticker='AAPL', start='2015-01-01', end=None):
    """
    Use yfinance to download OHLC daily. Returns DataFrame with ['Open','High','Low','Close','Adj Close','Volume'].
    """
    df = yf.download(ticker, start=start, end=end, progress=False)
    if df.empty:
        raise RuntimeError("Download failed or returned empty. Check ticker and internet.")
    df = df.rename(columns={'Adj Close': 'Adj_Close', 'Close': 'Close'})
    return df

# --------------------------
# Parameter search (in-sample)
# --------------------------
def param_search_ma(close, windows, in_sample_slice):
    """
    Brute force search for best MA window on in-sample data by maximizing daily Sharpe.
    """
    best = None
    results = []
    for w in windows:
        pos = ma_strategy(close.loc[in_sample_slice], w)
        stats = evaluate_strategy(close.loc[in_sample_slice], pos)
        results.append({'window': w, 'daily_sharpe': stats['daily_sharpe'], 'total_return': stats['total_return'], 'max_dd': stats['max_drawdown']})
        if best is None or (not np.isnan(stats['daily_sharpe']) and stats['daily_sharpe'] > best['daily_sharpe']):
            best = {'window': w, 'daily_sharpe': stats['daily_sharpe'], 'stats': stats}
    results_df = pd.DataFrame(results)
    return best, results_df

def param_search_rsi(close, rsi_windows, lows, highs, in_sample_slice):
    best = None
    results = []
    for rw, low, high in product(rsi_windows, lows, highs):
        if low >= high:
            continue
        pos = rsi_mean_reversion_strategy(close.loc[in_sample_slice], rsi_window=rw, low=low, high=high)
        stats = evaluate_strategy(close.loc[in_sample_slice], pos)
        results.append({'rsi_window': rw, 'low': low, 'high': high, 'daily_sharpe': stats['daily_sharpe'], 'total_return': stats['total_return']})
        if best is None or (not np.isnan(stats['daily_sharpe']) and stats['daily_sharpe'] > best['daily_sharpe']):
            best = {'rsi_window': rw, 'low': low, 'high': high, 'daily_sharpe': stats['daily_sharpe'], 'stats': stats}
    results_df = pd.DataFrame(results)
    return best, results_df

# --------------------------
# Main routine (example)
# --------------------------
def run_backtest_example(ticker='AAPL', start='2015-01-01', end=None, in_sample_frac=0.7):
    # 1) Download data
    df = download_data(ticker=ticker, start=start, end=end)
    close = df['Close']

    # 2) Split in-sample and out-of-sample
    split_idx = int(len(close) * in_sample_frac)
    in_sample_slice = slice(close.index[0], close.index[split_idx - 1])
    out_sample_slice = slice(close.index[split_idx], close.index[-1])

    print(f"Data length: {len(close)} days. In-sample: {close.index[0]} -> {close.index[split_idx-1]}, Out-of-sample: {close.index[split_idx]} -> {close.index[-1]}")

    # 3) MA param search on in-sample
    windows = list(range(5, 61, 5))  # try 5,10,...,60
    best_ma, ma_results = param_search_ma(close, windows, in_sample_slice)
    print("Best MA (in-sample) window:", best_ma['window'], "daily_sharpe:", best_ma['daily_sharpe'])

    # 4) RSI param search on in-sample
    rsi_windows = [7, 14, 21]
    lows = [20, 25, 30, 35]
    highs = [65, 70, 75, 80]
    best_rsi, rsi_results = param_search_rsi(close, rsi_windows, lows, highs, in_sample_slice)
    print("Best RSI (in-sample):", best_rsi['rsi_window'], "low/high:", best_rsi['low'], best_rsi['high'], "daily_sharpe:", best_rsi['daily_sharpe'])

    # 5) Evaluate best MA on out-of-sample
    pos_ma_oos = ma_strategy(close.loc[out_sample_slice], best_ma['window'])
    stats_ma_oos = evaluate_strategy(close.loc[out_sample_slice], pos_ma_oos)

    # 6) Evaluate best RSI on out-of-sample
    pos_rsi_oos = rsi_mean_reversion_strategy(close.loc[out_sample_slice], best_rsi['rsi_window'], best_rsi['low'], best_rsi['high'])
    stats_rsi_oos = evaluate_strategy(close.loc[out_sample_slice], pos_rsi_oos)

    # 7) Also evaluate MA when trained on entire dataset (for comparison)
    pos_ma_full = ma_strategy(close, best_ma['window'])
    stats_ma_full = evaluate_strategy(close, pos_ma_full)

    # 8) Summarize results
    summary = {
        'ma_in_sample_best_window': best_ma['window'],
        'ma_in_sample_sharpe': best_ma['daily_sharpe'],
        'rsi_in_sample': (best_rsi['rsi_window'], best_rsi['low'], best_rsi['high']),
        'rsi_in_sample_sharpe': best_rsi['daily_sharpe'],
        'ma_oos_stats': stats_ma_oos,
        'rsi_oos_stats': stats_rsi_oos,
        'ma_full_stats': stats_ma_full,
        'ma_results_df': ma_results,
        'rsi_results_df': rsi_results,
        'close': close
    }

    # 9) Plots
    # one plot: cumulative PnL (three series)
    plt.figure(figsize=(10,6))
    stats_ma_full['cumulative_pnl'].plot(label=f"MA full (w={best_ma['window']})")
    stats_ma_oos['cumulative_pnl'].plot(label="MA out-of-sample (oos period)")
    stats_rsi_oos['cumulative_pnl'].plot(label=f"RSI oos (w={best_rsi['rsi_window']}, low={best_rsi['low']}, high={best_rsi['high']})")
    plt.title(f"Cumulative PnL — {ticker}")
    plt.xlabel("Date")
    plt.ylabel("Cumulative PnL (price units)")
    plt.legend()
    plt.grid(True)
    plt.show()

    # second plot: drawdown for best MA full
    plt.figure(figsize=(10,4))
    stats_ma_full['drawdown_series'].plot()
    plt.title("Drawdown (MA strategy, full sample)")
    plt.xlabel("Date")
    plt.ylabel("Drawdown")
    plt.grid(True)
    plt.show()

    return summary

# --------------------------
# If run as script:
# --------------------------
if __name__ == "__main__":
    # Change ticker/start/end as needed:
    summary = run_backtest_example(ticker='AAPL', start='2015-01-01')
    # Print some statistics
    print("MA full total return:", summary['ma_full_stats']['total_return'])
    print("MA full annualized Sharpe:", summary['ma_full_stats']['annual_sharpe'])
    print("MA full max drawdown:", summary['ma_full_stats']['max_drawdown'])
    print("RSI OOS total return:", summary['rsi_oos_stats']['total_return'])
    print("RSI OOS annual Sharpe:", summary['rsi_oos_stats']['annual_sharpe'])
    print("RSI OOS max drawdown:", summary['rsi_oos_stats']['max_drawdown'])
