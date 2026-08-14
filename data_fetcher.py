import yfinance as yf
import pandas as pd


def get_historical_data(ticker_symbol, period="1y"):
    """
    Retrieves one year of historical daily data for a single stock.

    Parameters:
        ticker_symbol (str): yfinance-formatted ticker, e.g. "TCS.NS"
        period (str): how far back to fetch data, default 1 year

    Returns:
        pandas.DataFrame with Date, Open, High, Low, Close, Volume
        columns, or None if data could not be retrieved.
    """
    try:
        stock = yf.Ticker(ticker_symbol)
        data = stock.history(period=period)

        if data.empty:
            print(f"  ✗ No data found for {ticker_symbol}. It may be an invalid ticker.")
            return None

        # Keep only the columns we need
        data = data[["Open", "High", "Low", "Close", "Volume"]]
        data.reset_index(inplace=True)  # turns the Date index into a column

        return data

    except Exception as e:
        print(f"  ✗ Error retrieving data for {ticker_symbol}: {e}")
        return None


def get_data_for_all_companies(formatted_symbols):
    """
    Retrieves historical data for multiple companies.

    Parameters:
        formatted_symbols (dict): mapping of {original_symbol: yfinance_symbol}
                                   e.g. {"TCS": "TCS.NS"}

    Returns:
        dict of {original_symbol: DataFrame} for companies where data
        was successfully retrieved. Failed companies are skipped with
        a printed warning.
    """
    all_data = {}

    for original_symbol, yf_symbol in formatted_symbols.items():
        print(f"Fetching data for {original_symbol} ({yf_symbol})...")
        df = get_historical_data(yf_symbol)

        if df is not None:
            all_data[original_symbol] = df
            print(f"  ✓ Retrieved {len(df)} days of data for {original_symbol}")
        else:
            print(f"  ⚠ Skipping {original_symbol} due to data retrieval failure")

    return all_data


if __name__ == "__main__":
    # Quick standalone test using a couple of known tickers
    test_symbols = {"TCS": "TCS.NS", "RELIANCE": "RELIANCE.NS", "FAKESYM": "FAKESYM.NS"}
    results = get_data_for_all_companies(test_symbols)

    print("\n--- Summary ---")
    for symbol, df in results.items():
        print(f"\n{symbol} (first 5 rows):")
        print(df.head())
        