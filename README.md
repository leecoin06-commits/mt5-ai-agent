# MT5 AI Agent

Connect your AI agent to MetaTrader 5 for automated trading, real-time data streaming, and professional account analytics.

---

## Features

- **Real-time Data**: Read live ticks, OHLCV rates, and symbol info
- **Trade Execution**: Market orders, pending orders (limit/stop), position management
- **Account Analytics**: Profit factor, win rate, drawdown, Sharpe ratio, expectancy
- **Margin Risk**: Calculate margin call and stop-out levels
- **Hedge Analysis**: Detect hedged positions and true net exposure
- **Cross-platform**: Works on Windows (native) and Linux via Wine

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/mt5-ai-agent.git
cd mt5-ai-agent
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your account

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```ini
MT5_LOGIN=12345678
MT5_PASSWORD=your_password
MT5_SERVER=Exness-MT5Real35

# Optional: only needed for Wine/Linux
MT5_TERMINAL_PATH=C:\MetaTrader5\terminal64.exe
```

### 4. Run

```bash
python scripts/run_trader.py
```

---

## Installation

### Windows (Native)

1. Install Python 3.11+
2. Install MetaTrader 5 from your broker
3. Run `pip install -r requirements.txt`
4. Create `.env` file with your credentials
5. Run the scripts

### Linux (via Wine)

For headless VPS servers, follow our detailed [Wine Setup Guide](docs/setup.md).

Summary:
1. Install Wine and Xvfb
2. Install MetaTrader 5 under Wine
3. Install Python **inside** the Wine environment
4. Install the `MetaTrader5` package in Wine Python
5. Create `.env` and run scripts via `wine python.exe`

---

## Scripts

| Script | Description |
|--------|-------------|
| `scripts/run_trader.py` | Example: connect, read data, display account status |
| `src/mt5_controller.py` | Core class: connect, trade, read data, manage positions |
| `src/account_analyzer.py` | Full account history analysis with professional metrics |
| `src/margin_calculator.py` | Margin call / stop-out risk calculation |
| `src/open_positions_analyzer.py` | Hedge detection and net exposure analysis |

---

## Safety Warnings

> **WARNING**: This tool controls a REAL trading account with REAL money.
>
> - Test **extensively** on a **DEMO** account first
> - Never commit `.env` or credentials to Git
> - Use `close_all_positions()` with extreme caution
> - Grid/Martingale strategies can wipe out accounts quickly

---

## Configuration

All credentials and settings are read from environment variables (via `.env` file):

| Variable | Required | Description |
|----------|----------|-------------|
| `MT5_LOGIN` | Yes | Account number |
| `MT5_PASSWORD` | Yes | Account password |
| `MT5_SERVER` | Yes | Broker server name |
| `MT5_TERMINAL_PATH` | Linux only | Path to `terminal64.exe` inside Wine |

---

## License

MIT License — use at your own risk.

This software is provided for educational and research purposes. The authors are not responsible for any trading losses.
