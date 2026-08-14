import yfinance as yf


def _get_from_statement(df, possible_row_names):
    """
    Tries multiple possible row label names to find a value in a
    financial statement DataFrame, using the most recent column (year).
    Returns None if not found.
    """
    if df is None or df.empty:
        return None
    for name in possible_row_names:
        if name in df.index:
            value = df.loc[name].iloc[0]  # most recent period
            if value is not None and not (isinstance(value, float) and value != value):  # NaN check
                return value
    return None


def get_fundamentals(ticker_symbol):
    """
    Retrieves fundamental data for a company and calculates
    P/E, P/B, ROE, and Debt-to-Equity ratios.
    """
    try:
        stock = yf.Ticker(ticker_symbol)
        info = stock.info

        # --- Reported ratios (directly from yfinance) ---
        reported_pe = info.get("trailingPE", "N/A")
        reported_pb = info.get("priceToBook", "N/A")
        reported_roe = info.get("returnOnEquity", "N/A")
        reported_de = info.get("debtToEquity", "N/A")

        # --- Raw figures for P/E and P/B ---
        market_price = info.get("currentPrice", None)
        eps = info.get("trailingEps", None)
        book_value_per_share = info.get("bookValue", None)

        calculated_pe = round(market_price / eps, 2) if market_price and eps else "N/A"
        calculated_pb = round(market_price / book_value_per_share, 2) if market_price and book_value_per_share else "N/A"

        # --- Raw figures for ROE and D/E, pulled from financial statements ---
        try:
            balance_sheet = stock.balance_sheet
        except Exception:
            balance_sheet = None
        try:
            income_stmt = stock.income_stmt
        except Exception:
            income_stmt = None

        net_income = _get_from_statement(income_stmt, ["Net Income", "Net Income Common Stockholders"])
        total_equity = _get_from_statement(balance_sheet, ["Stockholders Equity", "Total Stockholder Equity", "Common Stock Equity"])
        total_debt = _get_from_statement(balance_sheet, ["Total Debt"])

        if total_debt is None:
            short_debt = _get_from_statement(balance_sheet, ["Current Debt", "Short Long Term Debt"])
            long_debt = _get_from_statement(balance_sheet, ["Long Term Debt"])
            if short_debt is not None or long_debt is not None:
                total_debt = (short_debt or 0) + (long_debt or 0)

        calculated_roe = round((net_income / total_equity) * 100, 2) if net_income and total_equity else "N/A"
        calculated_de = round((total_debt / total_equity) * 100, 2) if total_debt and total_equity else "N/A"

        return {
            "Symbol": ticker_symbol.replace(".NS", ""),
            "P/E (reported)": reported_pe if reported_pe == "N/A" else round(reported_pe, 2),
            "P/E (calculated)": calculated_pe,
            "P/B (reported)": reported_pb if reported_pb == "N/A" else round(reported_pb, 2),
            "P/B (calculated)": calculated_pb,
            "ROE % (reported)": reported_roe if reported_roe == "N/A" else round(reported_roe * 100, 2),
            "ROE % (calculated)": calculated_roe,
            "Debt-to-Equity (reported)": reported_de if reported_de == "N/A" else round(reported_de, 2),
            "Debt-to-Equity (calculated)": calculated_de,
        }

    except Exception as e:
        print(f"  X Could not retrieve fundamentals for {ticker_symbol}: {e}")
        return {
            "Symbol": ticker_symbol.replace(".NS", ""),
            "P/E (reported)": "N/A", "P/E (calculated)": "N/A",
            "P/B (reported)": "N/A", "P/B (calculated)": "N/A",
            "ROE % (reported)": "N/A", "ROE % (calculated)": "N/A",
            "Debt-to-Equity (reported)": "N/A", "Debt-to-Equity (calculated)": "N/A",
        }


def get_fundamentals_all_companies(formatted_symbols):
    results = []
    for original_symbol, yf_symbol in formatted_symbols.items():
        print(f"Fetching fundamentals for {original_symbol}...")
        results.append(get_fundamentals(yf_symbol))
    return results


def print_fundamentals(results):
    print("\n=== Fundamental Analysis ===\n")
    for r in results:
        print(f"{r['Symbol']}")
        print(f"   P/E  : reported={r['P/E (reported)']}, calculated={r['P/E (calculated)']}")
        print(f"   P/B  : reported={r['P/B (reported)']}, calculated={r['P/B (calculated)']}")
        print(f"   ROE% : reported={r['ROE % (reported)']}, calculated={r['ROE % (calculated)']}")
        print(f"   D/E  : reported={r['Debt-to-Equity (reported)']}, calculated={r['Debt-to-Equity (calculated)']}")
        print()


if __name__ == "__main__":
    test_symbols = {"TCS": "TCS.NS", "RELIANCE": "RELIANCE.NS"}
    results = get_fundamentals_all_companies(test_symbols)
    print_fundamentals(results)