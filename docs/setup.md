# Setup Guide

## Windows (Native)

1. Install Python 3.11+ from [python.org](https://python.org)
2. Install MetaTrader 5 from your broker
3. Open terminal and run:
   ```bash
   pip install -r requirements.txt
   ```
4. Create `.env` from `.env.example`
5. Run any script:
   ```bash
   python scripts/run_trader.py
   ```

---

## Linux via Wine (Headless VPS)

This is the setup used on headless Linux servers.

### Prerequisites

```bash
sudo apt-get update
sudo apt-get install -y wine xvfb
```

### Step 1: Install MetaTrader 5 under Wine

Download MT5 installer and run:

```bash
WINEPREFIX=/root/.wine-mt5-5 wine mt5setup.exe
```

Or copy an existing portable MT5 folder to `/root/.wine-mt5-5/drive_c/MetaTrader5/`.

### Step 2: Install Python inside Wine

Download the Windows embeddable Python (e.g., 3.11.9):

```bash
cd /tmp
wget https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip
unzip python-3.11.9-embed-amd64.zip -d /root/.wine-mt5-5/drive_c/python311
```

Enable site-packages:

```bash
sed -i 's/#import site/import site/' /root/.wine-mt5-5/drive_c/python311/python311._pth
```

Install pip:

```bash
wget https://bootstrap.pypa.io/get-pip.py -O /root/.wine-mt5-5/drive_c/python311/get-pip.py
wine /root/.wine-mt5-5/drive_c/python311/python.exe /root/.wine-mt5-5/drive_c/python311/get-pip.py
```

### Step 3: Install Python packages

```bash
wine /root/.wine-mt5-5/drive_c/python311/Scripts/pip.exe install MetaTrader5 pandas
```

**Known issue**: `numpy 2.x` may fail on Wine due to `ucrtbase.dll.crealf`. Downgrade:

```bash
wine /root/.wine-mt5-5/drive_c/python311/Scripts/pip.exe install numpy==1.26.4 --force-reinstall --no-deps
```

### Step 4: Start Xvfb (Virtual Display)

```bash
Xvfb :1 -screen 0 1280x800x24 -ac +extension GLX +render -noreset &
```

### Step 5: Start MT5 Terminal

```bash
DISPLAY=:1 WINEPREFIX=/root/.wine-mt5-5 wine /root/.wine-mt5-5/drive_c/MetaTrader5/terminal64.exe /portable &
```

Wait 60-90 seconds for MT5 to fully load.

### Step 6: Run Scripts

```bash
export DISPLAY=:1
export WINEPREFIX=/root/.wine-mt5-5
wine /root/.wine-mt5-5/drive_c/python311/python.exe scripts/run_trader.py
```

---

## Troubleshooting

### "Authorization failed"

- Ensure credentials in `.env` are correct
- Some brokers temporarily lock accounts after multiple failed logins
- Wait 5-10 minutes and retry

### "Unimplemented function ucrtbase.dll.crealf"

- Downgrade numpy to 1.26.4 as shown above

### MT5 GUI not appearing

- Ensure Xvfb is running: `ps aux | grep Xvfb`
- Use `DISPLAY=:1` when starting MT5

### Script cannot find terminal

- Set `MT5_TERMINAL_PATH` in `.env`
- For Wine: `MT5_TERMINAL_PATH=C:\MetaTrader5\terminal64.exe`

---

## Next Steps

- See `README.md` for usage examples
- See `src/` for module documentation
- Test on DEMO account before live trading
