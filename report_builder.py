from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter


HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF")
HEADER_FILL = PatternFill(start_color="305496", end_color="305496", fill_type="solid")
BODY_FONT = Font(name="Arial")


def _write_table(ws, headers, rows, start_row=1):
    """Writes a header row + data rows starting at start_row, and
    auto-fits column widths."""
    for col_num, header in enumerate(headers, start=1):
        cell = ws.cell(row=start_row, column=col_num, value=header)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center")

    for row_offset, row_data in enumerate(rows, start=1):
        for col_num, value in enumerate(row_data, start=1):
            cell = ws.cell(row=start_row + row_offset, column=col_num, value=value)
            cell.font = BODY_FONT

    # Auto-fit column widths (rough estimate based on content length)
    for col_num, header in enumerate(headers, start=1):
        max_len = len(str(header))
        for row_data in rows:
            val_len = len(str(row_data[col_num - 1]))
            max_len = max(max_len, val_len)
        ws.column_dimensions[get_column_letter(col_num)].width = max_len + 4


def build_stock_summary_sheet(wb, performance_results, risk_results):
    """Sheet 1: Stock Summary"""
    ws = wb.active
    ws.title = "Stock Summary"

    # Merge risk data into performance results by symbol
    risk_by_symbol = {r["Symbol"]: r for r in risk_results}

    headers = ["Company", "Ticker", "Start Price", "Latest Price",
               "1-Year Return %", "High", "Low", "Volatility %", "Max Drawdown %"]

    rows = []
    for r in performance_results:
        symbol = r["Symbol"]
        risk = risk_by_symbol.get(symbol, {})
        rows.append([
            symbol,
            f"{symbol}.NS",
            r["Starting Close"],
            r["Latest Close"],
            r["Percentage Return"],
            r["Highest Close"],
            r["Lowest Close"],
            risk.get("Annualised Volatility %", "N/A"),
            risk.get("Max Drawdown %", "N/A"),
        ])

    _write_table(ws, headers, rows)


def build_fundamentals_sheet(wb, fundamentals_results):
    """Sheet 2: Fundamental Analysis"""
    ws = wb.create_sheet("Fundamental Analysis")

    headers = ["Company", "P/E", "P/B", "ROE %", "Debt-to-Equity"]
    rows = []
    for f in fundamentals_results:
        rows.append([
            f["Symbol"],
            f["P/E (reported)"],
            f["P/B (reported)"],
            f["ROE % (reported)"],
            f["Debt-to-Equity (reported)"],
        ])

    _write_table(ws, headers, rows)


def build_historical_data_sheet(wb, all_data):
    """Sheet 3: Historical Data (all companies, one after another)"""
    ws = wb.create_sheet("Historical Data")

    current_row = 1
    for symbol, df in all_data.items():
        # Company name header
        title_cell = ws.cell(row=current_row, column=1, value=f"{symbol} - Historical Daily Data")
        title_cell.font = Font(name="Arial", bold=True, size=12)
        current_row += 1

        headers = ["Date", "Open", "High", "Low", "Close", "Volume"]
        rows = []
        for _, record in df.iterrows():
            rows.append([
                record["Date"].strftime("%Y-%m-%d"),
                round(record["Open"], 2),
                round(record["High"], 2),
                round(record["Low"], 2),
                round(record["Close"], 2),
                int(record["Volume"]),
            ])

        _write_table(ws, headers, rows, start_row=current_row)
        current_row += len(rows) + 3  # gap before next company's table


def generate_excel_report(all_data, performance_results, risk_results,
                           fundamentals_results, output_path="Investment_Report.xlsx"):
    """
    Builds the full 3-sheet Excel workbook and saves it.
    """
    wb = Workbook()

    build_stock_summary_sheet(wb, performance_results, risk_results)
    build_fundamentals_sheet(wb, fundamentals_results)
    build_historical_data_sheet(wb, all_data)

    wb.save(output_path)
    print(f"\nExcel report saved as: {output_path}")


if __name__ == "__main__":
    from data_fetcher import get_data_for_all_companies
    from analysis import analyse_all_companies
    from risk_analysis import analyse_risk_all_companies
    from fundamentals import get_fundamentals_all_companies

    test_symbols = {"TCS": "TCS.NS", "RELIANCE": "RELIANCE.NS"}

    all_data = get_data_for_all_companies(test_symbols)
    performance_results = analyse_all_companies(all_data)
    risk_results = analyse_risk_all_companies(all_data)
    fundamentals_results = get_fundamentals_all_companies(test_symbols)

    generate_excel_report(all_data, performance_results, risk_results, fundamentals_results)