"""
MT5 Open Positions Hedge Analyzer
Analyzes open positions to detect hedged pairs and net exposure.

For accounts using Grid / Martingale strategies with many positions,
this tool reveals the true net directional risk after canceling out
hedged (BUY vs SELL) volume on the same symbol.
"""

import os
import sys
from typing import Dict, Any

import MetaTrader5 as mt5
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

LOGIN = int(os.getenv('MT5_LOGIN', 0))
PASSWORD = os.getenv('MT5_PASSWORD', '')
SERVER = os.getenv('MT5_SERVER', '')
TERMINAL_PATH = os.getenv('MT5_TERMINAL_PATH', r"C:\MetaTrader5\terminal64.exe")


def connect() -> bool:
    if not mt5.initialize(path=TERMINAL_PATH):
        print(f"Init failed: {mt5.last_error()}")
        return False
    acc = mt5.account_info()
    if acc is None or acc.login != LOGIN:
        if not mt5.login(LOGIN, password=PASSWORD, server=SERVER):
            print(f"Login failed: {mt5.last_error()}")
            mt5.shutdown()
            return False
    return True


def analyze_open_positions():
    if not connect():
        sys.exit(1)

    account = mt5.account_info()._asdict()
    positions = mt5.positions_get()
    if positions is None or len(positions) == 0:
        print("No open positions.")
        mt5.shutdown()
        return

    df = pd.DataFrame([p._asdict() for p in positions])
    df['type_str'] = df['type'].map({0: 'BUY', 1: 'SELL'})

    print("=" * 70)
    print("OPEN POSITIONS HEDGE ANALYSIS")
    print("=" * 70)
    print(f"Account: {account['login']} | Balance: {account['balance']:.2f} | Equity: {account['equity']:.2f}")
    print(f"Total Open Positions: {len(df)}")
    print(f"Total Floating P/L: {df['profit'].sum():.2f}")
    print("=" * 70)

    exposure = {}
    for _, row in df.iterrows():
        sym = row['symbol']
        vol = row['volume']
        typ = row['type']
        if sym not in exposure:
            exposure[sym] = {'buy_vol': 0.0, 'sell_vol': 0.0, 'buy_pl': 0.0, 'sell_pl': 0.0}
        if typ == 0:
            exposure[sym]['buy_vol'] += vol
            exposure[sym]['buy_pl'] += row['profit']
        else:
            exposure[sym]['sell_vol'] += vol
            exposure[sym]['sell_pl'] += row['profit']

    print("\nDETAILED ANALYSIS BY SYMBOL:")
    print("-" * 70)
    print(f"{'Symbol':<10} {'BUY Lots':<10} {'SELL Lots':<10} {'Net Lots':<10} {'BUY P/L':<10} {'SELL P/L':<10} {'Net P/L':<10} {'Status':<15}")
    print("-" * 70)

    total_hedge_pl = 0.0
    total_exposed_pl = 0.0
    total_hedge_count = 0
    total_exposed_count = 0

    for sym in sorted(exposure.keys()):
        data = exposure[sym]
        net_vol = data['buy_vol'] - data['sell_vol']
        net_pl = data['buy_pl'] + data['sell_pl']

        if abs(net_vol) < 0.01:
            status = "FULL HEDGE"
            total_hedge_pl += net_pl
            total_hedge_count += 1
        elif abs(net_vol) < 0.05:
            status = "NEAR HEDGE"
            total_hedge_pl += net_pl
            total_hedge_count += 1
        else:
            status = f"EXPOSED ({net_vol:+.2f})"
            total_exposed_pl += net_pl
            total_exposed_count += 1

        print(f"{sym:<10} {data['buy_vol']:<10.2f} {data['sell_vol']:<10.2f} {net_vol:<10.2f} {data['buy_pl']:<10.2f} {data['sell_pl']:<10.2f} {net_pl:<10.2f} {status:<15}")

    print("-" * 70)

    total_vol = df['volume'].sum()
    total_pl = df['profit'].sum()
    net_exposure = sum(abs(exposure[s]['buy_vol'] - exposure[s]['sell_vol']) for s in exposure)

    print("\n" + "=" * 70)
    print("PORTFOLIO SUMMARY")
    print("=" * 70)
    print(f"Total Gross Volume: {total_vol:.2f} lots")
    print(f"Total Net Volume (true exposure): {net_exposure:.2f} lots")
    print(f"Total Floating P/L: {total_pl:.2f}")
    print(f"Symbols in Full/Near Hedge: {total_hedge_count} | P/L from hedge: {total_hedge_pl:.2f}")
    print(f"Symbols with Net Exposure: {total_exposed_count} | P/L from exposure: {total_exposed_pl:.2f}")

    hedge_ratio = (total_hedge_count / len(exposure) * 100) if exposure else 0
    print(f"\nHedge Ratio: {hedge_ratio:.1f}% of symbols are hedged or near-hedged")

    if hedge_ratio > 80:
        print("STATUS: Primarily a HEDGE/GRID strategy with minimal net exposure")
    elif hedge_ratio > 50:
        print("STATUS: Mixed strategy - partial hedge with significant directional exposure")
    else:
        print("STATUS: Primarily directional strategy - high net exposure risk")

    # Best / Worst
    sym_pl = {s: exposure[s]['buy_pl'] + exposure[s]['sell_pl'] for s in exposure}
    best_sym = max(sym_pl, key=sym_pl.get)
    worst_sym = min(sym_pl, key=sym_pl.get)

    print(f"\nBest Performing Symbol: {best_sym} | Net P/L: {sym_pl[best_sym]:.2f}")
    print(f"Worst Performing Symbol: {worst_sym} | Net P/L: {sym_pl[worst_sym]:.2f}")

    print("\n" + "=" * 70)
    print("END OF ANALYSIS")
    print("=" * 70)

    mt5.shutdown()


if __name__ == "__main__":
    analyze_open_positions()
