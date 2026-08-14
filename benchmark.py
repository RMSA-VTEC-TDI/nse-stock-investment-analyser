from data_fetcher import get_historical_data


def get_benchmark_data(benchmark_symbol="^NSEI", period="1y"):
    """
    Retrieves historical data for a market benchmark (default: Nifty 50).
    Reuses the same get_historical_data function from data_fetcher.
    """
    return get_historical_data(benchmark_symbol, period)


def calculate_benchmark_return(benchmark_df):
    """
    Calculates the benchmark's overall percentage return over the period.
    """
    closes = benchmark_df["Close"]
    start_price = closes.iloc[0]
    end_price = closes.iloc[-1]
    return round(((end_price - start_price) / start_price) * 100, 2)


def compare_to_benchmark(company_results, benchmark_return):
    """
    Compares each company's Percentage Return against the benchmark return.

    Parameters:
        company_results (list): output from analyse_all_companies()
        benchmark_return (float): benchmark % return

    Returns:
        list of dicts with an added "vs Benchmark" outcome
    """
    comparison = []
    for r in company_results:
        difference = round(r["Percentage Return"] - benchmark_return, 2)
        outcome = "Outperformed" if difference > 0 else "Underperformed"
        comparison.append({
            "Symbol": r["Symbol"],
            "Company Return %": r["Percentage Return"],
            "Benchmark Return %": benchmark_return,
            "Difference %": difference,
            "Outcome": outcome,
        })
    return comparison


def print_benchmark_comparison(comparison, benchmark_name="Nifty 50"):
    print(f"\n=== Comparison vs {benchmark_name} ===\n")
    for c in comparison:
        print(f"{c['Symbol']}: {c['Company Return %']}% "
              f"vs Benchmark {c['Benchmark Return %']}% "
              f"-> {c['Outcome']} ({c['Difference %']:+.2f}%)")


if __name__ == "__main__":
    from data_fetcher import get_data_for_all_companies
    from analysis import analyse_all_companies

    test_symbols = {"TCS": "TCS.NS", "RELIANCE": "RELIANCE.NS"}
    all_data = get_data_for_all_companies(test_symbols)
    company_results = analyse_all_companies(all_data)

    print("Fetching benchmark data (Nifty 50)...")
    benchmark_df = get_benchmark_data()

    if benchmark_df is not None:
        benchmark_return = calculate_benchmark_return(benchmark_df)
        print(f"Benchmark (Nifty 50) return: {benchmark_return}%")

        comparison = compare_to_benchmark(company_results, benchmark_return)
        print_benchmark_comparison(comparison)
    else:
        print("Could not retrieve benchmark data.")
        