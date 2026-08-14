import numpy as np


def calculate_daily_returns(df):
    """
    Calculates daily percentage returns from closing prices.

    Returns:
        pandas Series of daily % returns (first day will be NaN, dropped)
    """
    daily_returns = df["Close"].pct_change().dropna()
    return daily_returns


def calculate_annualised_volatility(daily_returns, trading_days=252):
    """
    Annualised volatility = std dev of daily returns * sqrt(trading days).
    Expressed as a percentage.
    """
    volatility = daily_returns.std() * np.sqrt(trading_days)
    return volatility * 100


def calculate_max_drawdown(df):
    """
    Maximum drawdown = largest percentage drop from a running peak
    to a subsequent trough, over the whole period.
    """
    closes = df["Close"]
    running_max = closes.cummax()
    drawdown = (closes - running_max) / running_max
    max_drawdown = drawdown.min()  # most negative value
    return max_drawdown * 100


def analyse_risk(symbol, df):
    """
    Combines daily returns, volatility, and max drawdown for one company.
    """
    daily_returns = calculate_daily_returns(df)
    volatility = calculate_annualised_volatility(daily_returns)
    max_dd = calculate_max_drawdown(df)

    return {
        "Symbol": symbol,
        "Annualised Volatility %": round(volatility, 2),
        "Max Drawdown %": round(max_dd, 2),
    }


def analyse_risk_all_companies(all_data):
    """
    Runs analyse_risk() for every company.

    Returns:
        list of risk metric dicts, one per company
    """
    results = []
    for symbol, df in all_data.items():
        results.append(analyse_risk(symbol, df))
    return results


def print_risk_analysis(results):
    print("\n=== Risk Analysis ===\n")
    for r in results:
        print(f"{r['Symbol']}")
        print(f"   Annualised Volatility : {r['Annualised Volatility %']}%")
        print(f"   Maximum Drawdown      : {r['Max Drawdown %']}%")
        print()


if __name__ == "__main__":
    from data_fetcher import get_data_for_all_companies
    from analysis import analyse_all_companies, print_analysis

    test_symbols = {"TCS": "TCS.NS", "RELIANCE": "RELIANCE.NS"}
    all_data = get_data_for_all_companies(test_symbols)

    # Show return performance again for comparison
    return_results = analyse_all_companies(all_data)
    print_analysis(return_results)

    # Now show risk
    risk_results = analyse_risk_all_companies(all_data)
    print_risk_analysis(risk_results)
    