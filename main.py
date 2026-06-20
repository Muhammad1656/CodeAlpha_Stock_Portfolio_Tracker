"""
main.py
=======
Entry point for the Stock Portfolio Tracker CLI application.

Implements a continuous menu-driven loop allowing the user to view
available stocks, buy shares, review their current portfolio, and save
a final itemized bill to CSV on exit. All user input is validated with
robust error handling so malformed input never crashes the program.

Usage:
    python main.py

Author: Senior Python Development Team
Project: CodeAlpha_Stock_Portfolio_Tracker
"""

import sys

from colorama import Fore, Style, init

import config
from portfolio import PortfolioManager

# autoreset=True ensures each print() call's color resets automatically
# afterward, so we never need to manually append Style.RESET_ALL to every
# single string -- this avoids a common class of "color bleeding into
# the next line" bugs in colorama-based CLIs.
init(autoreset=True)


def print_header(title: str) -> None:
    """Print a styled section header to visually separate menu screens."""
    print(Fore.CYAN + Style.BRIGHT + "\n" + "=" * 50)
    print(Fore.CYAN + Style.BRIGHT + f"  {title}")
    print(Fore.CYAN + Style.BRIGHT + "=" * 50)


def print_main_menu() -> None:
    """Display the main menu options."""
    print_header(config.APP_TITLE)
    for key, label in config.MENU_OPTIONS.items():
        print(Fore.CYAN + f"  {key}. {label}")
    print(Fore.CYAN + "=" * 50)


def view_stocks() -> None:
    """Display the full catalog of available stocks and their prices."""
    print_header("Available Stocks")
    print(Fore.YELLOW + f"  {'Ticker':<10}{'Price Per Share':>20}")
    print(Fore.YELLOW + "  " + "-" * 30)
    for ticker, price in config.STOCK_PRICES.items():
        price_str = f"{config.CURRENCY_SYMBOL}{price:,.2f}"
        print(Fore.WHITE + f"  {ticker:<10}{price_str:>20}")
    print()


def prompt_for_ticker(portfolio: PortfolioManager) -> str | None:
    """
    Prompt the user for a stock ticker and validate it against the
    catalog before returning it.

    Args:
        portfolio: The active PortfolioManager, used to validate the
            ticker against the known stock catalog.

    Returns:
        The validated, uppercased ticker symbol, or None if the user
        entered an invalid ticker (an error message is printed in that
        case, and the caller is expected to simply return to the menu
        rather than retry in a tight loop).
    """
    raw_ticker = input(Fore.CYAN + "Enter stock ticker (e.g., AAPL): " + Style.RESET_ALL).strip()

    if not raw_ticker:
        print(Fore.RED + "[ERROR] Ticker cannot be empty.")
        return None

    if not portfolio.is_valid_ticker(raw_ticker):
        print(
            Fore.RED + f"[ERROR] '{raw_ticker}' is not a recognized stock ticker. "
            "Use option 1 to view available stocks."
        )
        return None

    return raw_ticker.upper()


def prompt_for_quantity() -> int | None:
    """
    Prompt the user for a quantity of shares and validate that it is a
    positive integer.

    Returns:
        The validated positive integer quantity, or None if the input
        was invalid (an error message is printed in that case).
    """
    raw_quantity = input(Fore.CYAN + "Enter quantity to buy: " + Style.RESET_ALL).strip()

    try:
        quantity = int(raw_quantity)
    except ValueError:
        print(Fore.RED + f"[ERROR] '{raw_quantity}' is not a valid whole number.")
        return None

    if quantity <= 0:
        print(Fore.RED + "[ERROR] Quantity must be greater than zero.")
        return None

    return quantity


def buy_stock(portfolio: PortfolioManager) -> None:
    """
    Interactive workflow for buying a stock: prompts for ticker and
    quantity, validates both, and updates the portfolio on success.

    Args:
        portfolio: The active PortfolioManager to update.
    """
    print_header("Buy Stock")

    ticker = prompt_for_ticker(portfolio)
    if ticker is None:
        return

    quantity = prompt_for_quantity()
    if quantity is None:
        return

    try:
        cost = portfolio.buy_stock(ticker, quantity)
        print(
            Fore.GREEN + f"[SUCCESS] Bought {quantity} share(s) of {ticker} "
            f"for {config.CURRENCY_SYMBOL}{cost:,.2f}."
        )
    except ValueError as exc:
        # Defensive: prompt_for_ticker/prompt_for_quantity already validate
        # inputs, but buy_stock() re-validates independently so it remains
        # safe to call directly (e.g., from tests) without going through
        # the CLI prompts at all.
        print(Fore.RED + f"[ERROR] {exc}")


def view_portfolio(portfolio: PortfolioManager) -> None:
    """
    Display the current portfolio: each held stock's quantity, price,
    and total value, plus the grand total investment.

    Args:
        portfolio: The active PortfolioManager to summarize.
    """
    print_header("Your Portfolio")

    if portfolio.is_empty():
        print(Fore.YELLOW + "  Your portfolio is empty. Use option 2 to buy stocks.\n")
        return

    print(Fore.YELLOW + f"  {'Ticker':<10}{'Quantity':>10}{'Price/Share':>16}{'Total Value':>16}")
    print(Fore.YELLOW + "  " + "-" * 52)

    for item in portfolio.get_portfolio_summary():
        price_str = f"{config.CURRENCY_SYMBOL}{item['price_per_share']:,.2f}"
        total_str = f"{config.CURRENCY_SYMBOL}{item['total_value']:,.2f}"
        print(
            Fore.WHITE
            + f"  {item['ticker']:<10}{item['quantity']:>10}{price_str:>16}{total_str:>16}"
        )

    print(Fore.YELLOW + "  " + "-" * 52)
    total = portfolio.get_total_investment()
    total_label_str = f"{config.CURRENCY_SYMBOL}{total:,.2f}"
    print(Fore.GREEN + Style.BRIGHT + f"  {'TOTAL INVESTMENT':<36}{total_label_str:>16}\n")


def save_and_exit(portfolio: PortfolioManager) -> None:
    """
    Export the portfolio to CSV (if non-empty) and terminate the program.

    Args:
        portfolio: The active PortfolioManager to export.
    """
    print_header("Save & Exit")

    if portfolio.is_empty():
        print(
            Fore.YELLOW + "[INFO] Your portfolio is empty -- nothing to export. "
            "Exiting without saving a file."
        )
        sys.exit(0)

    try:
        filepath = portfolio.export_to_csv()
        print(Fore.GREEN + f"[SUCCESS] Portfolio bill saved to: {filepath}")
        print(Fore.GREEN + "Thank you for using the Stock Portfolio Tracker. Goodbye!")
    except (ValueError, OSError) as exc:
        print(Fore.RED + f"[ERROR] Failed to save portfolio: {exc}")
        print(Fore.RED + "Exiting without a saved export.")

    sys.exit(0)


def main() -> None:
    """Run the main interactive CLI loop."""
    portfolio = PortfolioManager()

    print(Fore.MAGENTA + Style.BRIGHT + f"\nWelcome to the {config.APP_TITLE}!\n")

    while True:
        try:
            print_main_menu()
            choice = input(Fore.CYAN + "Select an option (1-4): " + Style.RESET_ALL).strip()

            if choice == "1":
                view_stocks()
            elif choice == "2":
                buy_stock(portfolio)
            elif choice == "3":
                view_portfolio(portfolio)
            elif choice == "4":
                save_and_exit(portfolio)
            else:
                print(Fore.RED + f"[ERROR] '{choice}' is not a valid option. Please choose 1-4.")
        except KeyboardInterrupt:
            # Graceful handling of Ctrl+C -- never let an unhandled
            # KeyboardInterrupt produce an ugly traceback for the user.
            print(Fore.YELLOW + "\n[INFO] Interrupted by user. Exiting without saving.")
            sys.exit(130)
        except EOFError:
            # Raised when stdin is closed/exhausted (e.g., input piped from
            # a script that ran out, or a redirected file ending early).
            # Without this handler, the generic Exception branch below
            # would catch it, print an error, and loop straight back into
            # another input() call that immediately hits EOF again --
            # producing a tight infinite loop instead of exiting.
            print(Fore.YELLOW + "\n[INFO] Input stream closed unexpectedly. Exiting without saving.")
            sys.exit(1)
        except Exception as exc:  # noqa: BLE001 -- top-level safety net by design.
            # Catch-all so an unexpected bug in any menu branch never
            # crashes the entire application out from under the user.
            print(Fore.RED + f"[ERROR] An unexpected error occurred: {exc}")


if __name__ == "__main__":
    main()
