"""
MT5 AI Agent - Core Controller
Connects an AI agent to MetaTrader 5 for automated trading and analysis.

Supports:
- Windows: Native Python with MetaTrader5 package
- Linux/Wine: Python inside Wine environment

Usage:
    from mt5_controller import MT5Controller
    controller = MT5Controller()
    controller.connect()
    positions = controller.get_open_positions()
    controller.buy_market('EURUSD', 0.1)
"""

import os
import sys
import platform
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

import MetaTrader5 as mt5
import pandas as pd
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class MT5Controller:
    """
    Core controller for MetaTrader 5 integration.

    Provides methods to:
    - Connect/disconnect from MT5 terminal
    - Read account, position, and order data
    - Execute market and pending orders
    - Modify and close positions
    - Retrieve real-time ticks and historical rates
    """

    def __init__(self):
        self.connected = False
        self.login = None
        self.password = None
        self.server = None
        self.terminal_path = None
        self._load_config()

    def _load_config(self):
        """Load credentials from environment variables."""
        self.login = int(os.getenv('MT5_LOGIN', 0))
        self.password = os.getenv('MT5_PASSWORD', '')
        self.server = os.getenv('MT5_SERVER', '')
        self.terminal_path = os.getenv('MT5_TERMINAL_PATH', '')

        if not self.terminal_path:
            # Auto-detect terminal path
            if platform.system() == 'Windows':
                self.terminal_path = r"C:\Program Files\MetaTrader 5\terminal64.exe"
            else:
                # Assume Wine/Linux
                self.terminal_path = r"C:\MetaTrader5\terminal64.exe"

    def connect(self, login: Optional[int] = None,
                password: Optional[str] = None,
                server: Optional[str] = None,
                terminal_path: Optional[str] = None) -> bool:
        """
        Initialize connection to MT5 terminal and login.

        Args:
            login: Account number (overrides env var)
            password: Account password (overrides env var)
            server: Broker server name (overrides env var)
            terminal_path: Path to terminal64.exe (overrides env var)

        Returns:
            True if connected successfully, False otherwise.
        """
        self.login = login or self.login
        self.password = password or self.password
        self.server = server or self.server
        self.terminal_path = terminal_path or self.terminal_path

        kwargs = {}
        if self.terminal_path:
            kwargs['path'] = self.terminal_path

        if not mt5.initialize(**kwargs):
            print(f"MT5 Initialize failed, error code = {mt5.last_error()}")
            return False

        # Check if already logged in
        acc = mt5.account_info()
        if acc is not None and acc.login == self.login:
            self.connected = True
            print(f"Connected to {self.server}, Account: {self.login}")
            return True

        # Perform login
        authorized = mt5.login(self.login, password=self.password, server=self.server)
        if not authorized:
            print(f"MT5 Login failed, error code = {mt5.last_error()}")
            mt5.shutdown()
            return False

        self.connected = True
        print(f"Connected to {self.server}, Account: {self.login}")
        return True

    # ───────────────────────────────────────────────
    # Account & Data Reading
    # ───────────────────────────────────────────────

    def get_account_info(self) -> Optional[Dict[str, Any]]:
        """Return account info as a dictionary."""
        if not self.connected:
            return None
        info = mt5.account_info()
        return info._asdict() if info else None

    def get_open_positions(self, symbol: Optional[str] = None) -> pd.DataFrame:
        """
        Return all open positions as a DataFrame.

        Args:
            symbol: Filter by symbol (optional).
        """
        if not self.connected:
            return pd.DataFrame()
        positions = mt5.positions_get(symbol=symbol) if symbol else mt5.positions_get()
        if not positions:
            return pd.DataFrame()
        df = pd.DataFrame(list(positions), columns=positions[0]._asdict().keys())
        df['type_str'] = df['type'].map({0: 'BUY', 1: 'SELL'})
        return df

    def get_pending_orders(self, symbol: Optional[str] = None) -> pd.DataFrame:
        """Return all pending orders as a DataFrame."""
        if not self.connected:
            return pd.DataFrame()
        orders = mt5.orders_get(symbol=symbol) if symbol else mt5.orders_get()
        if not orders:
            return pd.DataFrame()
        df = pd.DataFrame(list(orders), columns=orders[0]._asdict().keys())
        return df

    def get_history_deals(self, days: int = 30) -> pd.DataFrame:
        """Return closed deals history as a DataFrame."""
        if not self.connected:
            return pd.DataFrame()
        from_date = datetime.now() - timedelta(days=days)
        to_date = datetime.now()
        deals = mt5.history_deals_get(from_date, to_date)
        if not deals:
            return pd.DataFrame()
        df = pd.DataFrame(list(deals), columns=deals[0]._asdict().keys())
        df['time'] = pd.to_datetime(df['time'], unit='s')
        return df

    def get_tick(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Return latest tick for a symbol."""
        if not self.connected:
            return None
        tick = mt5.symbol_info_tick(symbol)
        return tick._asdict() if tick else None

    def get_rates(self, symbol: str, timeframe: int = mt5.TIMEFRAME_H1,
                  count: int = 100) -> pd.DataFrame:
        """Return historical OHLCV rates."""
        if not self.connected:
            return pd.DataFrame()
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
        if rates is None:
            return pd.DataFrame()
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        return df

    def get_symbols(self, group: Optional[str] = None) -> List[str]:
        """Return list of available trading symbols."""
        if not self.connected:
            return []
        symbols = mt5.symbols_get(group)
        return [s.name for s in symbols] if symbols else []

    # ───────────────────────────────────────────────
    # Order Execution
    # ───────────────────────────────────────────────

    def _send_order(self, request: Dict[str, Any]) -> Any:
        """Internal helper to send an order."""
        if not self.connected:
            return None
        result = mt5.order_send(request)
        return result

    def buy_market(self, symbol: str, volume: float,
                   sl: Optional[float] = None,
                   tp: Optional[float] = None,
                   comment: str = "AI Buy") -> Any:
        """Execute a BUY market order."""
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return None
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_BUY,
            "price": tick.ask,
            "deviation": 10,
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)
        return self._send_order(request)

    def sell_market(self, symbol: str, volume: float,
                    sl: Optional[float] = None,
                    tp: Optional[float] = None,
                    comment: str = "AI Sell") -> Any:
        """Execute a SELL market order."""
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return None
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_SELL,
            "price": tick.bid,
            "deviation": 10,
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)
        return self._send_order(request)

    def buy_limit(self, symbol: str, volume: float, price: float,
                  sl: Optional[float] = None,
                  tp: Optional[float] = None,
                  comment: str = "AI BuyLimit") -> Any:
        """Place a BUY LIMIT pending order."""
        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_BUY_LIMIT,
            "price": float(price),
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_RETURN,
        }
        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)
        return self._send_order(request)

    def sell_limit(self, symbol: str, volume: float, price: float,
                   sl: Optional[float] = None,
                   tp: Optional[float] = None,
                   comment: str = "AI SellLimit") -> Any:
        """Place a SELL LIMIT pending order."""
        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_SELL_LIMIT,
            "price": float(price),
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_RETURN,
        }
        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)
        return self._send_order(request)

    def buy_stop(self, symbol: str, volume: float, price: float,
                 sl: Optional[float] = None,
                 tp: Optional[float] = None,
                 comment: str = "AI BuyStop") -> Any:
        """Place a BUY STOP pending order."""
        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_BUY_STOP,
            "price": float(price),
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_RETURN,
        }
        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)
        return self._send_order(request)

    def sell_stop(self, symbol: str, volume: float, price: float,
                  sl: Optional[float] = None,
                  tp: Optional[float] = None,
                  comment: str = "AI SellStop") -> Any:
        """Place a SELL STOP pending order."""
        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": symbol,
            "volume": float(volume),
            "type": mt5.ORDER_TYPE_SELL_STOP,
            "price": float(price),
            "magic": 234000,
            "comment": comment,
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_RETURN,
        }
        if sl: request["sl"] = float(sl)
        if tp: request["tp"] = float(tp)
        return self._send_order(request)

    # ───────────────────────────────────────────────
    # Position Management
    # ───────────────────────────────────────────────

    def close_position(self, ticket: int) -> Any:
        """Close a specific position by ticket."""
        if not self.connected:
            return None
        position = mt5.positions_get(ticket=ticket)
        if not position:
            print(f"Position {ticket} not found")
            return None
        pos = position[0]
        symbol = pos.symbol
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return None
        if pos.type == mt5.ORDER_TYPE_BUY:
            price = tick.bid
            order_type = mt5.ORDER_TYPE_SELL
        else:
            price = tick.ask
            order_type = mt5.ORDER_TYPE_BUY
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "position": ticket,
            "symbol": symbol,
            "volume": pos.volume,
            "type": order_type,
            "price": price,
            "deviation": 10,
            "magic": 234000,
            "comment": "AI Close",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return self._send_order(request)

    def close_all_positions(self, symbol: Optional[str] = None) -> List[Any]:
        """Close all open positions (optionally filtered by symbol)."""
        results = []
        positions = self.get_open_positions(symbol=symbol)
        if positions.empty:
            return results
        for ticket in positions['ticket']:
            res = self.close_position(ticket)
            results.append(res)
        return results

    def modify_position(self, ticket: int,
                        sl: Optional[float] = None,
                        tp: Optional[float] = None) -> Any:
        """Modify SL/TP of an open position."""
        if not self.connected:
            return None
        position = mt5.positions_get(ticket=ticket)
        if not position:
            return None
        pos = position[0]
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "position": ticket,
            "symbol": pos.symbol,
            "sl": float(sl) if sl is not None else pos.sl,
            "tp": float(tp) if tp is not None else pos.tp,
        }
        return self._send_order(request)

    def cancel_order(self, ticket: int) -> Any:
        """Cancel a pending order."""
        if not self.connected:
            return None
        request = {
            "action": mt5.TRADE_ACTION_REMOVE,
            "order": ticket,
        }
        return self._send_order(request)

    # ───────────────────────────────────────────────
    # Lifecycle
    # ───────────────────────────────────────────────

    def shutdown(self):
        """Disconnect from MT5 terminal."""
        mt5.shutdown()
        self.connected = False
        print("MT5 connection shutdown.")


if __name__ == "__main__":
    # Quick test
    controller = MT5Controller()
    if controller.connect():
        print("Account Info:", controller.get_account_info())
        print("Open Positions:", len(controller.get_open_positions()))
        controller.shutdown()
    else:
        print("Connection failed. Check your .env file.")
        sys.exit(1)
