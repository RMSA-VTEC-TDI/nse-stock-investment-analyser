def analyse_company(symbol, df, investment_amount=10000):
    """
    Calculates price performance metrics and an investment simulation
    for a single company's historical data.

    Parameters:
        symbol (str): company ticker symbol, e.g. "TCS"
        df (DataFrame): historical data with a "Close" column
        investment_amount (float): hypothetical amount invested at day 1

    Returns:
        dict of calculated metrics for this company
    """
    closes = df["Close"]

    starting_price = closes.iloc[0]
    latest_price = closes.iloc[-1]
    highest_price = closes.max()
    lowest_price = closes.min()
    average_price = closes.mean()

    absolute_change = latest_price - starting_price
    percentage_return = (absolute_change / starting_price) * 100

    # Investment simulation
    shares_bought = investment_amount / starting_price
    current_value = shares_bought * latest_price
    profit_or_loss = current_value - investment_amount
    investment_return_pct = (profit_or_loss / investment_amount) * 100

    return {
        "Symbol": symbol,
        "Starting Close": round(starting_price, 2),
        "Latest Close": round(latest_price, 2),
        "Highest Close": round(highest_price, 2),
        "Lowest Close": round(lowest_price, 2),
        "Average Close": round(average_price, 2),
        "Absolute Change": round(absolute_change, 2),
        "Percentage Return": round(percentage_return, 2),
        "Shares Bought": round(shares_bought, 4),
        "Current Value": round(current_value, 2),
        "Profit/Loss": round(profit_or_loss, 2),
        "Investment Return %": round(investment_return_pct, 2),
    }


def analyse_all_companies(all_data, investment_amount=10000):
    """
    Runs analyse_company() for every company and ranks them by return.

    Parameters:
        all_data (dict): {symbol: DataFrame} from data_fetcher
        investment_amount (float): amount invested per company

    Returns:
        list of result dicts, sorted from highest to lowest
        Investment Return %
    """
    results = []

    for symbol, df in all_data.items():
        result = analyse_company(symbol, df, investment_amount)
        results.append(result)

    # Rank: highest return first
    results.sort(key=lambda r: r["Investment Return %"], reverse=True)

    return results


def print_analysis(results):
    """Nicely prints the ranked analysis results to the console."""
    print("\n=== Stock Performance Analysis (Ranked by Return) ===\n")
    for rank, r in enumerate(results, start=1):
        print(f"#{rank} {r['Symbol']}")
        print(f"   Starting Close : Rs.{r['Starting Close']}")
        print(f"   Latest Close   : Rs.{r['Latest Close']}")
        print(f"   Highest Close  : Rs.{r['Highest Close']}")
        print(f"   Lowest Close   : Rs.{r['Lowest Close']}")
        print(f"   Average Close  : Rs.{r['Average Close']}")
        print(f"   Price Return   : {r['Percentage Return']}%")
        print(f"   Rs.10,000 investment -> Rs.{r['Current Value']} "
              f"(P/L: Rs.{r['Profit/Loss']}, {r['Investment Return %']}%)")
        print()


if __name__ == "__main__":
    # Quick standalone test using data_fetcher
    from data_fetcher import get_data_for_all_companies

    test_symbols = {"TCS": "TCS.NS", "RELIANCE": "RELIANCE.NS"}
    all_data = get_data_for_all_companies(test_symbols)

    results = analyse_all_companies(all_data)
    print_analysis(results)
    