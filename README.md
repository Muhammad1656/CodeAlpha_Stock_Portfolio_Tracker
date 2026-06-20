# CodeAlpha_Stock_Portfolio_Tracker

> A colorized, menu-driven CLI application for tracking a simulated stock portfolio — buy shares from a predefined catalog, monitor your total investment in real time, and export a timestamped CSV bill on exit.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![colorama](https://img.shields.io/badge/colorama-0.4.6-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📌 Overview

This project is a fully offline, terminal-based **Stock Portfolio Tracker**. It simulates the experience of buying shares from a fixed catalog of popular stocks (Apple, Tesla, Microsoft, etc.), tracking running totals as you go, and producing a clean, itemized CSV "bill" of your session when you're done — all without requiring any external API or internet connection.

The application is built around a clean separation of concerns: a `PortfolioManager` class handles all business logic (buying shares, computing totals, exporting CSV), while `main.py` handles purely the interactive menu loop and user-facing presentation (including colorized output via `colorama`). This makes the core logic independently testable and reusable outside of the CLI context.

### Key Features

- 🎨 **Colorized terminal output** — green for success, red for errors, cyan for prompts/menus, yellow for warnings.
- 🛒 **Stateful "cart" logic** — buying the same stock twice accumulates your position rather than overwriting it, just like a real brokerage account.
- 🔁 **Continuous menu loop** that never crashes — every category of bad input (invalid ticker, non-numeric quantity, negative/zero quantity, invalid menu choice) is caught and reported with a clear message, then returns you to the menu.
- 🧮 **Live total investment calculation** as you build your portfolio.
- 📄 **Automatic timestamped CSV export** on exit, with a clean itemized breakdown and grand total.
- 🛑 **Graceful interrupt handling** — `Ctrl+C` and unexpected end-of-input both exit cleanly instead of crashing or hanging.

---

## 🏗️ Architecture

### Project Structure

```
CodeAlpha_Stock_Portfolio_Tracker/
├── config.py              # Stock catalog, file paths, CSV schema, display settings
├── portfolio.py            # PortfolioManager class -- core business logic
├── main.py                  # Interactive CLI menu loop + colorama presentation
├── requirements.txt          # Python dependencies
├── README.md                # This file
└── exports/                   # Timestamped CSV bills -- created at runtime
```

### Design Notes

- **`config.py`** is the single source of truth for the stock catalog (`STOCK_PRICES`), export paths, and CSV column headers. Nothing is hard-coded redundantly in `portfolio.py` or `main.py`.
- **`portfolio.py`**'s `PortfolioManager` class has no knowledge of the CLI at all — it raises plain `ValueError`/`OSError` exceptions on invalid input, which `main.py` catches and translates into user-friendly colored messages. This means `PortfolioManager` could be reused as-is in a web backend or test suite without any changes.
- **`main.py`** never lets an exception escape unhandled: the entire menu loop body is wrapped in a `try/except` covering `KeyboardInterrupt` (Ctrl+C), `EOFError` (stdin closed/exhausted), and a catch-all `Exception` — so the application always exits cleanly rather than crashing with a traceback or hanging in an unexpected infinite loop.

---

## 🚀 Installation

### Prerequisites
- Python 3.10 or higher (for the `dict[str, float]` style type hints used throughout)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/Muhammad1656/CodeAlpha_Stock_Portfolio_Tracker.git
cd CodeAlpha_Stock_Portfolio_Tracker

# 2. (Recommended) Create a virtual environment
python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 🎯 Usage

Run the application:

```bash
python main.py
```

You'll be greeted with the main menu:

```
==================================================
  CodeAlpha Stock Portfolio Tracker
==================================================
  1. View Stocks
  2. Buy Stock
  3. View Portfolio
  4. Save & Exit
==================================================
Select an option (1-4):
```

### Menu Guide

| Option | What it does |
|---|---|
| **1. View Stocks** | Lists every available ticker and its current price per share. |
| **2. Buy Stock** | Prompts for a ticker (e.g., `AAPL`) and a quantity, validates both, and adds the purchase to your portfolio. Buying a ticker you already hold adds to your existing position. |
| **3. View Portfolio** | Shows every stock you currently hold, with quantity, price per share, total value per line, and your overall total investment. |
| **4. Save & Exit** | Exports your full portfolio to a timestamped CSV file in the `exports/` folder, then exits. If your portfolio is empty, it exits without creating a file. |

### Example Session

```
Select an option (1-4): 2
==================================================
  Buy Stock
==================================================
Enter stock ticker (e.g., AAPL): AAPL
Enter quantity to buy: 10
[SUCCESS] Bought 10 share(s) of AAPL for $1,805.00.
```

```
Select an option (1-4): 3
==================================================
  Your Portfolio
==================================================
  Ticker      Quantity     Price/Share     Total Value
  ----------------------------------------------------
  AAPL              10         $180.50       $1,805.00
  ----------------------------------------------------
  TOTAL INVESTMENT                           $1,805.00
```

```
Select an option (1-4): 4
==================================================
  Save & Exit
==================================================
[SUCCESS] Portfolio bill saved to: exports/portfolio_bill_20260619_233528.csv
Thank you for using the Stock Portfolio Tracker. Goodbye!
```

The exported CSV looks like:

```csv
Stock Name,Quantity,Price Per Share,Total Value
AAPL,10,180.50,1805.00

,,Total Investment,1805.00
```

### Available Stocks

| Ticker | Company | Price Per Share |
|---|---|---|
| AAPL | Apple Inc. | $180.50 |
| TSLA | Tesla, Inc. | $250.00 |
| GOOGL | Alphabet Inc. (Class A) | $140.25 |
| AMZN | Amazon.com, Inc. | $145.80 |
| MSFT | Microsoft Corporation | $410.30 |
| NVDA | NVIDIA Corporation | $880.75 |
| META | Meta Platforms, Inc. | $480.10 |
| NFLX | Netflix, Inc. | $600.45 |

> Prices are static and hardcoded in `config.py` for demonstration purposes — no live market data is fetched.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| **Python 3.10+** | Core application logic, type-hinted throughout |
| **colorama** | Cross-platform colorized terminal output (works correctly on Windows, macOS, and Linux) |
| **csv (stdlib)** | Writing the exported portfolio bill |
| **datetime (stdlib)** | Generating the export filename timestamp |

---

## 🧩 Troubleshooting

- **Colors don't show up on Windows Command Prompt** — Make sure you're running a reasonably modern terminal (Windows Terminal, or `cmd`/PowerShell on Windows 10+); `colorama.init()` handles ANSI translation automatically, but extremely old terminals may not support it at all.
- **`'XYZ' is not a recognized stock ticker`** — Use option 1 to see the exact list of supported tickers; ticker input is case-insensitive (`aapl` and `AAPL` both work).
- **Nothing was exported after Save & Exit** — This is expected if your portfolio was empty; buy at least one stock first.

---

## 📄 License

This project is released under the MIT License.
