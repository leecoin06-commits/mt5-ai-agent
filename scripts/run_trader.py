#!/usr/bin/env python3
"""
Example runner for MT5 AI Agent.
Demonstrates connecting, reading data, and executing trades.

WARNING: This script uses REAL money if connected to a live account.
Test thoroughly on a DEMO account before using on real funds.
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.mt5_controller import MT5Controller


def main():
    controller = MT5Controller()

    print("Connecting to MetaTrader 5...")
    if not controller.connect():
        print("Failed to connect. Check your .env file.")
        sys.exit(1)

    # ── Read Account Info ──
    print("\n" + "=" * 50)
    print("ACCOUNT INFO")
    print("=" * 50)
    acc = controller.get_account_info()
    if acc:
        print(f"Name: {acc['name']}")
        print(f"Login: {acc['login']}")
        print(f"Server: {acc['server']}")
        print(f"Balance: {acc['balance']:.2f}")
        print(f"Equity: {acc['equity']:.2f}")
        print(f"Margin Level: {acc['margin_level']:.2f}%")

    # ── Read Open Positions ──
    print("\n" + "=" * 50)
    print("OPEN POSITIONS")
    print("=" * 50)
    positions = controller.get_open_positions()
    if not positions.empty:
        print(f"Total: {len(positions)} positions")
        print(positions[['ticket', 'symbol', 'type_str', 'volume', 'profit']].to_string(index=False))
    else:
        print("No open positions.")

    # ── Read Tick Data ──
    print("\n" + "=" * 50)
    print("LATEST TICK")
    print("=" * 50)
    tick = controller.get_tick("EURUSD")
    if tick:
        print(f"EURUSD: Bid={tick['bid']:.5f} Ask={tick['ask']:.5f}")

    # ── Read Historical Rates ──
    print("\n" + "=" * 50)
    print("LAST 5 H1 CANDLES (EURUSD)")
    print("=" * 50)
    rates = controller.get_rates("EURUSD", count=5)
    if not rates.empty:
        print(rates[['time', 'open', 'high', 'low', 'close']].to_string(index=False))

    # ── Example: Place a trade (COMMENTED OUT FOR SAFETY) ──
    # Uncomment ONLY after testing on demo and understanding the risks.
    #
    # print("\nPlacing BUY market order...")
    # result = controller.buy_market("EURUSD", 0.1, sl=1.0500, tp=1.0700)
    # print(f"Order result: {result}")

    controller.shutdown()
    print("\nDone.")


if __name__ == "__main__":
    main()
