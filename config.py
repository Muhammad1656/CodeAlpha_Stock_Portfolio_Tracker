"""
config.py
=========
Centralized configuration for the Stock Portfolio Tracker CLI application.

Every other module (portfolio.py, main.py) imports its constants from
here -- this is the SINGLE SOURCE OF TRUTH for the stock catalog, file
paths, and display settings.

Author: Senior Python Development Team
Project: CodeAlpha_Stock_Portfolio_Tracker
"""

import os


# --------------------------------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Directory where exported portfolio CSV files are saved.
EXPORT_DIR = os.path.join(BASE_DIR, "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

# Prefix and timestamp format used when naming exported CSV files.
# Final filename pattern: "{EXPORT_FILENAME_PREFIX}_{timestamp}.csv"
EXPORT_FILENAME_PREFIX = "portfolio_bill"
EXPORT_TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"


# --------------------------------------------------------------------------
# 2. STOCK CATALOG
# --------------------------------------------------------------------------
# Hardcoded dictionary of predefined stocks and their current price per
# share (in USD). No external API calls -- prices are static for this
# offline demo/tracker.
STOCK_PRICES: dict[str, float] = {
    "AAPL": 180.50,   # Apple Inc.
    "TSLA": 250.00,   # Tesla, Inc.
    "GOOGL": 140.25,  # Alphabet Inc. (Class A)
    "AMZN": 145.80,   # Amazon.com, Inc.
    "MSFT": 410.30,   # Microsoft Corporation
    "NVDA": 880.75,   # NVIDIA Corporation
    "META": 480.10,   # Meta Platforms, Inc.
    "NFLX": 600.45,   # Netflix, Inc.
}


# --------------------------------------------------------------------------
# 3. CSV EXPORT SCHEMA
# --------------------------------------------------------------------------
# Column headers for the exported portfolio bill, in display order.
CSV_COLUMNS = ["Stock Name", "Quantity", "Price Per Share", "Total Value"]


# --------------------------------------------------------------------------
# 4. CLI DISPLAY SETTINGS
# --------------------------------------------------------------------------
APP_TITLE = "CodeAlpha Stock Portfolio Tracker"

MENU_OPTIONS = {
    "1": "View Stocks",
    "2": "Buy Stock",
    "3": "View Portfolio",
    "4": "Save & Exit",
}

# Currency symbol used when formatting monetary values for display.
CURRENCY_SYMBOL = "$"
