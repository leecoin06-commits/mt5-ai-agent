"""
MT5 Margin Risk Calculator
Computes margin call and stop-out levels for open positions.
Useful for grid/hedge strategies with many open trades.
"""

import os
import sys
from typing import Dict, Any, Optional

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


def calculate_margin_risk():
    if not connect():
        sys.exit(1)

    account = mt5.account_info()._asdict()
    balance = account['balance']
    equity = account['equity']
    margin = account['margin']
    free_margin = account['margin_free']
    leverage = account['leverage']

    positions = mt5.positions_get()
    if positions is None or len(positions) == 0:
        print("No open positions.")
        mt5.shutdown()
        return

    df = pd.DataFrame([p._asdict() for p in positions])
    df['type_str'] = df['type'].map({0: 'BUY', 1: 'SELL'})

    print("=" * 70)
    print("MARGIN RISK ANALYSIS")
    print("=" * 70)
    print(f"Account: {account['login']} | Balance: {balance:.2f} | Equity: {equity:.2f}")
    print(f"Used Margin: {margin:.2f} | Free Margin: {free_margin:.2f}")
    print(f"Current Margin Level: {account['margin_level']:.2f}%")
    print(f"Leverage: 1:{leverage}")
    print(f"Stop Out Level: 0% (Equity <= Used Margin)")
    print(f"Margin Call: 60%")
    print("=" * 70)

    # Net exposure by symbol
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

    print("\nNET EXPOSURE BY SYMBOL:")
    print("-" * 70)
    print(f"{'Symbol':<10} {'Buy Vol':<10} {'Sell Vol':<10} {'Net Vol':<10} {'Net P/L':<12}")
    print("-" * 70)

    total_net_vol = 0.0
    total_floating_pl = 0.0

    for sym, data in exposure.items():
        net_vol = data['buy_vol'] - data['sell_vol']
        net_pl = data['buy_pl'] + data['sell_pl']
        total_net_vol += abs(net_vol)
        total_floating_pl += net_pl
        print(f"{sym:<10} {data['buy_vol']:<10.2f} {data['sell_vol']:<10.2f} {net_vol:<10.2f} {net_pl:<12.2f}")

    print("-" * 70)
    print(f"{'TOTAL':<10} {'':<10} {'':<10} {total_net_vol:<10.2f} {total_floating_pl:<12.2f}")

    # Margin call / stop out calculation
    current_floating = equity - balance
    loss_to_stop_out = margin - equity

    print("\n" + "=" * 70)
    print("MARGIN CALL / STOP OUT CALCULATION")
    print("=" * 70)
    print(f"Current Floating P/L: {current_floating:.2f}")
    print(f"Used Margin: {margin:.2f}")
    print(f"Stop Out Condition: Equity <= {margin:.2f}")
    print(f"Current Equity: {equity:.2f}")

    if equity <= margin:
        print("\nALERT: ACCOUNT IS AT OR BELOW STOP OUT LEVEL!")
    else:
        loss_to_zero = equity - margin
        print(f"\nLoss capacity to Stop Out (0%): {loss_to_zero:.2f}")
        print(f"In percentage of equity: {(loss_to_zero/equity)*100:.2f}%")

        equity_at_margin_call = 0.60 * margin
        loss_to_margin_call = equity - equity_at_margin_call
        print(f"\nLoss capacity to Margin Call (60%): {loss_to_margin_call:.2f}")
        print(f"In percentage of equity: {(loss_to_margin_call/equity)*100:.2f}%")

        # Price movement estimate
        print("\n" + "-" * 70)
        print("ESTIMATED PRICE MOVEMENT TO HIT MARGIN CALL / STOP OUT")
        print("-" * 70)
        print("(Assuming all pairs move against positions proportionally)")
        print("-" * 70)

        for sym, data in exposure.items():
            tick = mt5.symbol_info(sym)
            if tick is None:
                continue
            net_vol = data['buy_vol'] - data['sell_vol']
            if net_vol == 0:
                continue
            pip_value_per_lot = tick.trade_tick_value
            if pip_value_per_lot > 0 and abs(net_vol) > 0:
                pips_to_stop_out = loss_to_zero / (pip_value_per_lot * abs(net_vol))
                pips_to_margin_call = loss_to_margin_call / (pip_value_per_lot * abs(net_vol))
                direction = "DOWN" if net_vol > 0 else "UP"
                print(f"{sym}: {abs(pips_to_stop_out):.1f} pips {direction} to Stop Out | {abs(pips_to_margin_call):.1f} pips to Margin Call")

    print("\n" + "=" * 70)
    print("RISK SUMMARY")
    print("=" * 70)
    print(f"Current Margin Level: {account['margin_level']:.2f}%")
    print(f"Distance to Margin Call (60%): {(account['margin_level'] - 60):.2f} percentage points")
    print(f"Distance to Stop Out (0%): {account['margin_level']:.2f} percentage points")

    if account['margin_level'] > 1000:
        print("\nSAFE: Very high margin level. Multiple safety buffers.")
    elif account['margin_level'] > 200:
        print("\nCAUTION: Comfortable but monitor closely.")
    elif account['margin_level'] > 100:
        print("\nWARNING: Limited buffer. Reduce exposure.")
    else:
        print("\nDANGER: Near margin call. Immediate action required.")

    mt5.shutdown()


if __name__ == "__main__":
    calculate_margin_risk()
