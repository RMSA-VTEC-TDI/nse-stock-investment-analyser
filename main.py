from input_handler import get_stock_symbols, format_for_yfinance
from data_fetcher import get_data_for_all_companies
from analysis import analyse_all_companies, print_analysis
from risk_analysis import analyse_risk_all_companies, print_risk_analysis
from benchmark import get_benchmark_data, calculate_benchmark_return, compare_to_benchmark, print_benchmark_comparison
from fundamentals import get_fundamentals_all_companies, print_fundamentals
from report_builder import generate_excel_report


def main():
    print("=" * 60)
    print("  NSE STOCK INVESTMENT ANALYSER")
    print("=" * 60)

    # Milestone 1: Get symbols from the user
    symbols = get_stock_symbols(required_count=5)
    formatted_symbols = format_for_yfinance(symbols)

    print("\nSymbols to analyse:")
    for original, yf_symbol in formatted_symbols.items():
        print(f"  {original} -> {yf_symbol}")

    # Milestone 2: Fetch historical data
    print("\nRetrieving historical data...")
    all_data = get_data_for_all_companies(formatted_symbols)

    if not all_data:
        print("\nNo data could be retrieved for any company. Exiting.")
        return

    if len(all_data) < len(formatted_symbols):
        failed = set(formatted_symbols.keys()) - set(all_data.keys())
        print(f"\nNote: Continuing analysis without: {', '.join(failed)}")

    # Milestone 3: Performance analysis + investment simulation
    performance_results = analyse_all_companies(all_data)
    print_analysis(performance_results)

    # Milestone 4: Risk analysis
    risk_results = analyse_risk_all_companies(all_data)
    print_risk_analysis(risk_results)

    # Risk vs return quick check
    highest_return_company = performance_results[0]["Symbol"]
    risk_by_symbol = {r["Symbol"]: r for r in risk_results}
    highest_return_risk = risk_by_symbol.get(highest_return_company, {})
    highest_volatility_company = max(risk_results, key=lambda r: r["Annualised Volatility %"])["Symbol"]

    print(f"Highest return company: {highest_return_company}")
    print(f"Highest volatility company: {highest_volatility_company}")
    if highest_return_company == highest_volatility_company:
        print("-> The highest-return company was ALSO the highest-risk company.\n")
    else:
        print("-> The highest-return company was NOT the highest-risk company.\n")

    # Milestone 5: Benchmark comparison
    print("Retrieving benchmark data (Nifty 50)...")
    benchmark_df = get_benchmark_data()
    if benchmark_df is not None:
        benchmark_return = calculate_benchmark_return(benchmark_df)
        print(f"Benchmark (Nifty 50) return: {benchmark_return}%")
        comparison = compare_to_benchmark(performance_results, benchmark_return)
        print_benchmark_comparison(comparison)
    else:
        print("Could not retrieve benchmark data. Skipping comparison.\n")

    # Milestone 6: Fundamentals
    fundamentals_results = get_fundamentals_all_companies(formatted_symbols)
    print_fundamentals(fundamentals_results)

    # Milestone 7: Excel report
    generate_excel_report(all_data, performance_results, risk_results, fundamentals_results)

    print("\n" + "=" * 60)
    print("  ANALYSIS COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()