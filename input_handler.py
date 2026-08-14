def get_stock_symbols(required_count=5):
    """
    Prompts the user for NSE stock symbols, cleans and validates them,
    and returns a list of exactly `required_count` unique symbols.
    """
    symbols = []

    print(f"Enter {required_count} NSE stock symbols (e.g. RELIANCE, TCS, INFY).")
    print("Tip: try to pick companies from different industries.\n")

    while len(symbols) < required_count:
        raw = input(f"Symbol {len(symbols) + 1}/{required_count}: ")

        cleaned = raw.strip().upper()

        if not cleaned:
            print("  ✗ Empty input. Please enter a ticker symbol.")
            continue

        if not cleaned.replace("&", "").replace("-", "").isalnum():
            print("  ✗ That doesn't look like a valid ticker format. Try again.")
            continue

        if cleaned in symbols:
            print(f"  ✗ '{cleaned}' was already entered. Enter a different company.")
            continue

        symbols.append(cleaned)
        print(f"  ✓ Added {cleaned}")

    return symbols


def format_for_yfinance(symbols):
    """Appends the .NS suffix yfinance needs for NSE-listed tickers."""
    return {symbol: f"{symbol}.NS" for symbol in symbols}


if __name__ == "__main__":
    tickers = get_stock_symbols()
    formatted = format_for_yfinance(tickers)

    print("\nFinal list of symbols to analyse:")
    for original, formatted_symbol in formatted.items():
        print(f"  {original}  ->  {formatted_symbol}")

    