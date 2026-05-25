"""
MT5 Account Analyzer
Reads full account history and computes professional performance metrics.

Metrics:
- Net Profit / Gross Profit / Gross Loss
- Profit Factor
- Win Rate
- Risk/Reward Ratio
- Expectancy per trade
- Max Drawdown (approximate)
- Sharpe Ratio (approximate)
- Symbol-level profitability
- Time-based analysis (hour, month)
- Buy vs Sell performance
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from dotenv import load_dotenv

load_dotenv()

LOGIN = int(os.getenv('MT5_LOGIN', 0))
PASSWORD = os.getenv('MT5_PASSWORD', '')
SERVER = os.getenv('MT5_SERVER', '')
TERMINAL_PATH = os.getenv('MT5_TERMINAL_PATH', r"C:\MetaTrader5\terminal64.exe")


class MT5AccountAnalyzer:
    def __init__(self):
        self.df_open = pd.DataFrame()
        self.df_closed = pd.DataFrame()
        self.account = None

    def connect(self) -> bool:
        if not mt5.initialize(path=TERMINAL_PATH):
            print(f"Init failed: {mt5.last_error()}")
            return False
        acc = mt5.account_info()
        if acc is None or acc.login != LOGIN:
            if not mt5.login(LOGIN, password=PASSWORD, server=SERVER):
                print(f"Login failed: {mt5.last_error()}")
                mt5.shutdown()
                return False
        self.account = mt5.account_info()._asdict()
        print(f"Connected: {self.account['name']} | Balance: {self.account['balance']:.2f}")
        return True

    def fetch_open(self):
        positions = mt5.positions_get()
        if not positions:
            self.df_open = pd.DataFrame()
            return
        df = pd.DataFrame([p._asdict() for p in positions])
        df['type_str'] = df['type'].map({0: 'BUY', 1: 'SELL'})
        self.df_open = df

    def fetch_closed(self, start_year: int = 2023):
        from_date = datetime(start_year, 1, 1)
        to_date = datetime.now() + timedelta(days=1)
        deals = mt5.history_deals_get(from_date, to_date)
        if not deals:
            self.df_closed = pd.DataFrame()
            return
        df = pd.DataFrame([d._asdict() for d in deals])
        df['type_str'] = df['type'].map({0: 'BUY', 1: 'SELL'})
        df['time'] = pd.to_datetime(df['time'], unit='s')
        self.df_closed = df[df['type'].isin([0, 1])].copy()

    def analyze(self):
        print("=" * 60)
        print("ACCOUNT PERFORMANCE ANALYSIS REPORT")
        print("=" * 60)
        print(f"Account: {self.account['login']} | Server: {self.account['server']}")
        print(f"Balance: {self.account['balance']:.2f} | Equity: {self.account['equity']:.2f} | Free Margin: {self.account['margin_free']:.2f}")
        print(f"Margin Level: {self.account['margin_level']:.2f}% | Leverage: 1:{self.account['leverage']}")

        # Open positions
        print("\n" + "-" * 60)
        print(f"OPEN POSITIONS: {len(self.df_open)}")
        if not self.df_open.empty:
            vol_total = self.df_open['volume'].sum()
            profit_total = self.df_open['profit'].sum()
            print(f"Total Volume: {vol_total:.2f} | Total Floating P/L: {profit_total:.2f}")
            by_sym = self.df_open.groupby('symbol').agg({'volume': 'sum', 'profit': 'sum', 'ticket': 'count'}).rename(columns={'ticket': 'count'})
            print("By Symbol:")
            for sym, row in by_sym.iterrows():
                print(f"  {sym}: {row['count']} trades | Vol {row['volume']:.2f} | P/L {row['profit']:.2f}")

        # Closed trades
        print("\n" + "-" * 60)
        print(f"CLOSED TRADES: {len(self.df_closed)}")
        if self.df_closed.empty:
            print("No closed trade data available.")
            return

        profits = self.df_closed['profit']
        wins = profits[profits > 0]
        losses = profits[profits < 0]

        total_profit = profits.sum()
        total_wins = wins.sum() if len(wins) > 0 else 0
        total_losses = abs(losses.sum()) if len(losses) > 0 else 0
        profit_factor = total_wins / total_losses if total_losses != 0 else float('inf')
        win_rate = (len(wins) / len(profits) * 100) if len(profits) > 0 else 0
        avg_win = wins.mean() if len(wins) > 0 else 0
        avg_loss = abs(losses.mean()) if len(losses) > 0 else 0
        expectancy = (avg_win * (win_rate/100)) - (avg_loss * (1 - win_rate/100))
        rr_ratio = avg_win / avg_loss if avg_loss != 0 else 0

        # Drawdown
        equity_curve = profits.cumsum()
        running_max = equity_curve.cummax()
        drawdowns = equity_curve - running_max
        max_dd = drawdowns.min()
        max_dd_pct = (max_dd / running_max.max() * 100) if running_max.max() != 0 else 0

        # Sharpe
        returns = profits
        sharpe = (returns.mean() / returns.std()) * np.sqrt(len(returns)) if returns.std() != 0 else 0

        print(f"Net Profit: {total_profit:.2f}")
        print(f"Gross Profit: {total_wins:.2f} | Gross Loss: {total_losses:.2f}")
        print(f"Profit Factor: {profit_factor:.2f}")
        print(f"Win Rate: {win_rate:.2f}%")
        print(f"Avg Win: {avg_win:.2f} | Avg Loss: {avg_loss:.2f}")
        print(f"Risk/Reward Ratio (avg): 1:{rr_ratio:.2f}")
        print(f"Expectancy per trade: {expectancy:.2f}")
        print(f"Max Drawdown (approx): {max_dd:.2f} ({max_dd_pct:.2f}%)")
        print(f"Sharpe Ratio (approx): {sharpe:.2f}")

        # By Symbol
        print("\n  Closed Trades by Symbol:")
        sym_stats = self.df_closed.groupby('symbol').agg({'profit': ['count', 'sum', 'mean']}).round(2)
        sym_stats.columns = ['Count', 'Total', 'Avg']
        sym_stats = sym_stats.sort_values('Total', ascending=False)
        for sym, row in sym_stats.iterrows():
            print(f"    {sym}: {row['Count']} trades | Net {row['Total']:.2f} | Avg {row['Avg']:.2f}")

        # Best / Worst
        best = self.df_closed.loc[profits.idxmax()]
        worst = self.df_closed.loc[profits.idxmin()]
        print(f"\n  Best Trade: {best['symbol']} | Profit {best['profit']:.2f} | {best['type_str']}")
        print(f"  Worst Trade: {worst['symbol']} | Loss {worst['profit']:.2f} | {worst['type_str']}")

        # Time analysis
        self.df_closed['hour'] = self.df_closed['time'].dt.hour
        self.df_closed['month'] = self.df_closed['time'].dt.to_period('M')

        print("\n  Profit by Hour (Top 5):")
        hour_stats = self.df_closed.groupby('hour')['profit'].sum().sort_values(ascending=False)
        for h, p in hour_stats.head(5).items():
            print(f"    Hour {h:02d}:00 | Net {p:.2f}")

        print("\n  Best Months:")
        month_stats = self.df_closed.groupby('month')['profit'].sum().sort_values(ascending=False)
        for m, p in month_stats.head(5).items():
            print(f"    {m} | Net {p:.2f}")

        # Buy vs Sell
        buy_profit = self.df_closed[self.df_closed['type'] == 0]['profit'].sum()
        sell_profit = self.df_closed[self.df_closed['type'] == 1]['profit'].sum()
        print(f"\n  Direction Performance:")
        print(f"    BUY Net: {buy_profit:.2f}")
        print(f"    SELL Net: {sell_profit:.2f}")

        print("\n" + "=" * 60)
        print("END OF REPORT")
        print("=" * 60)

    def run(self):
        if not self.connect():
            sys.exit(1)
        self.fetch_open()
        self.fetch_closed()
        self.analyze()
        mt5.shutdown()


if __name__ == "__main__":
    analyzer = MT5AccountAnalyzer()
    analyzer.run()
