"""
portfolio.py
============
Core business logic for the Stock Portfolio Tracker.

Defines the PortfolioManager class, which encapsulates a user's "cart"
of purchased stocks and provides methods to buy shares, summarize the
current portfolio, and export the final bill to a timestamped CSV file.

Author: Senior Python Development Team
Project: CodeAlpha_Stock_Portfolio_Tracker
"""

import csv
import os
from datetime import datetime
from typing import Optional

import config


class PortfolioManager:
    """
    Manages a user's stock portfolio: buying shares, calculating totals,
    and exporting a final itemized bill to CSV.

    The portfolio is stored internally as a dict mapping ticker symbol
    to quantity held, e.g. {"AAPL": 10, "TSLA": 5}. Buying the same
    ticker more than once accumulates the quantity rather than
    overwriting it, mirroring how a real brokerage position would behave.
    """

    def __init__(self, stock_prices: Optional[dict[str, float]] = None) -> None:
        """
        Initialize an empty portfolio.

        Args:
            stock_prices: Mapping of ticker symbol -> price per share.
                Defaults to config.STOCK_PRICES if not provided, but can
                be overridden (e.g., for unit testing with custom prices).
        """
        self.stock_prices: dict[str, float] = (
            stock_prices if stock_prices is not None else config.STOCK_PRICES
        )
        self.holdings: dict[str, int] = {}

    def is_valid_ticker(self, ticker: str) -> bool:
        """
        Check whether a given ticker symbol exists in the stock catalog.

        Args:
            ticker: Stock ticker symbol (case-insensitive).

        Returns:
            True if the (uppercased) ticker exists in self.stock_prices.
        """
        return ticker.strip().upper() in self.stock_prices

    def buy_stock(self, ticker: str, quantity: int) -> float:
        """
        Buy a given quantity of a stock, adding it to the portfolio's
        holdings. If the stock is already held, the new quantity is
        added to the existing position rather than replacing it.

        Args:
            ticker: Stock ticker symbol (case-insensitive; normalized
                to uppercase internally).
            quantity: Number of shares to buy. Must be a positive integer.

        Returns:
            The cost of this specific purchase (quantity * price per share).

        Raises:
            ValueError: If the ticker is not in the stock catalog, or if
                quantity is not a positive integer.
        """
        normalized_ticker = ticker.strip().upper()

        if not self.is_valid_ticker(normalized_ticker):
            raise ValueError(
                f"'{ticker}' is not a recognized stock ticker. "
                f"Use 'View Stocks' to see the list of available tickers."
            )

        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError(
                f"Quantity must be a positive whole number, got: {quantity}"
            )

        price_per_share = self.stock_prices[normalized_ticker]
        purchase_cost = price_per_share * quantity

        # Accumulate if this ticker is already held, rather than overwrite.
        self.holdings[normalized_ticker] = self.holdings.get(normalized_ticker, 0) + quantity

        return purchase_cost

    def get_portfolio_summary(self) -> list[dict]:
        """
        Build a line-item summary of the current portfolio.

        Returns:
            A list of dicts, one per held stock, each with keys:
            'ticker', 'quantity', 'price_per_share', 'total_value'.
            Returns an empty list if no stocks have been purchased yet.
        """
        summary = []
        for ticker, quantity in self.holdings.items():
            price_per_share = self.stock_prices[ticker]
            total_value = price_per_share * quantity
            summary.append({
                "ticker": ticker,
                "quantity": quantity,
                "price_per_share": price_per_share,
                "total_value": total_value,
            })
        return summary

    def get_total_investment(self) -> float:
        """
        Calculate the total amount invested across all held stocks.

        Returns:
            Sum of (quantity * price_per_share) across all holdings.
            Returns 0.0 if the portfolio is empty.
        """
        return sum(
            self.stock_prices[ticker] * quantity
            for ticker, quantity in self.holdings.items()
        )

    def is_empty(self) -> bool:
        """Return True if no stocks have been purchased yet."""
        return len(self.holdings) == 0

    def export_to_csv(self, export_dir: Optional[str] = None) -> str:
        """
        Export the current portfolio as an itemized bill to a timestamped
        CSV file.

        Args:
            export_dir: Directory in which to save the CSV file. Defaults
                to config.EXPORT_DIR if not provided.

        Returns:
            The full path of the saved CSV file.

        Raises:
            ValueError: If the portfolio is empty (nothing to export).
            OSError: If the file cannot be written (e.g., permissions
                issue or invalid export directory).
        """
        if self.is_empty():
            raise ValueError(
                "Cannot export an empty portfolio. Buy at least one "
                "stock before saving & exiting."
            )

        target_dir = export_dir if export_dir is not None else config.EXPORT_DIR
        os.makedirs(target_dir, exist_ok=True)

        timestamp = datetime.now().strftime(config.EXPORT_TIMESTAMP_FORMAT)
        filename = f"{config.EXPORT_FILENAME_PREFIX}_{timestamp}.csv"
        filepath = os.path.join(target_dir, filename)

        try:
            with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(config.CSV_COLUMNS)

                for item in self.get_portfolio_summary():
                    writer.writerow([
                        item["ticker"],
                        item["quantity"],
                        f"{item['price_per_share']:.2f}",
                        f"{item['total_value']:.2f}",
                    ])

                # Append a trailing summary row for the grand total, making
                # the exported bill self-contained and easy to read without
                # needing a spreadsheet formula.
                writer.writerow([])
                writer.writerow(["", "", "Total Investment", f"{self.get_total_investment():.2f}"])

        except OSError as exc:
            raise OSError(
                f"Failed to write portfolio export to '{filepath}'. "
                f"Original error: {exc}"
            ) from exc

        return filepath
