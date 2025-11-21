import yfinance as yf
import numpy as np


class ValuationService:
    
    @staticmethod
    def get_valuation_analysis(ticker):
        """Get comprehensive valuation analysis"""
        stock = yf.Ticker(ticker)
        
        info = stock.info
        income_stmt = stock.income_stmt
        balance_sheet = stock.balance_sheet
        cashflow = stock.cashflow
        
        # Assumptions
        risk_free_rate = 0.0649
        equity_risk_premium = 0.0726
        beta = info.get("beta", 1.0)
        cost_of_equity = risk_free_rate + beta * equity_risk_premium
        
        # Calculate growth rate
        g = 0.03  # Default
        if not income_stmt.empty and "Diluted EPS" in income_stmt.index and income_stmt.shape[1] >= 3:
            eps_values = income_stmt.loc["Diluted EPS"].dropna()
            if len(eps_values) >= 2:
                eps_growth_rates = [
                    (eps_values[i] - eps_values[i+1]) / eps_values[i+1] * 100 
                    for i in range(len(eps_values)-1) 
                    if eps_values[i+1] != 0
                ]
                if eps_growth_rates:
                    g = min(np.mean(eps_growth_rates) / 100, cost_of_equity * 0.5)
        
        terminal_g = 0.02
        shares_outstanding = info.get("sharesOutstanding", 1)
        
        # Calculate components
        dps = info.get("trailingAnnualDividendRate", 0) if info.get("trailingAnnualDividendRate", 0) > 0 else 0
        
        # FCFE calculation
        net_income = income_stmt.loc["Net Income", income_stmt.columns[0]] if not income_stmt.empty and "Net Income" in income_stmt.index else 0
        depreciation = cashflow.loc["Depreciation", cashflow.columns[0]] if not cashflow.empty and "Depreciation" in cashflow.index else 0
        capex = cashflow.loc["Capital Expenditure", cashflow.columns[0]] if not cashflow.empty and "Capital Expenditure" in cashflow.index else 0
        working_capital_change = cashflow.loc["Change In Working Capital", cashflow.columns[0]] if not cashflow.empty and "Change In Working Capital" in cashflow.index else 0
        net_borrowing = cashflow.loc["Net Borrowings", cashflow.columns[0]] if not cashflow.empty and "Net Borrowings" in cashflow.index else 0
        
        fcfe = (net_income + depreciation - capex - working_capital_change + net_borrowing) / shares_outstanding if shares_outstanding != 0 else 0
        
        # FCFF calculation
        op_cash_flow = cashflow.loc["Operating Cash Flow", cashflow.columns[0]] if not cashflow.empty and "Operating Cash Flow" in cashflow.index else 0
        fcff = op_cash_flow - capex if op_cash_flow != 0 and capex != 0 else 0
        
        # WACC calculation
        debt = balance_sheet.loc["Total Debt", balance_sheet.columns[0]] if not balance_sheet.empty and "Total Debt" in balance_sheet.index else 0
        equity_val = balance_sheet.loc["Stockholders Equity", balance_sheet.columns[0]] if not balance_sheet.empty and "Stockholders Equity" in balance_sheet.index else 0
        total_value = debt + equity_val if (debt + equity_val) != 0 else 1
        
        interest_expense = income_stmt.loc["Interest Expense", income_stmt.columns[0]] if not income_stmt.empty and "Interest Expense" in income_stmt.index else 0
        cost_of_debt = abs(interest_expense / debt) if debt != 0 and interest_expense != 0 else risk_free_rate + 0.03
        
        tax_rate = 0.25
        after_tax_cost_of_debt = cost_of_debt * (1 - tax_rate)
        wacc = ((equity_val / total_value) * cost_of_equity) + ((debt / total_value) * after_tax_cost_of_debt) if total_value != 0 else cost_of_equity
        
        # Valuation models
        valuations = {}
        missing_data = []
        high_growth_years = 5
        
        # DDM (Two-Stage)
        if dps > 0 and (cost_of_equity - g) > 0:
            ddm_value = 0
            for t in range(1, high_growth_years + 1):
                ddm_value += dps * (1 + g) ** t / (1 + cost_of_equity) ** t
            terminal_value = (dps * (1 + g) ** high_growth_years * (1 + terminal_g)) / (cost_of_equity - terminal_g) / (1 + cost_of_equity) ** high_growth_years
            valuations["DDM"] = ddm_value + terminal_value
        else:
            missing_data.append("DDM: Invalid dividend or growth rate")
        
        # FCFE (Two-Stage)
        if fcfe > 0 and (cost_of_equity - g) > 0:
            fcfe_value = 0
            for t in range(1, high_growth_years + 1):
                fcfe_value += fcfe * (1 + g) ** t / (1 + cost_of_equity) ** t
            terminal_value = (fcfe * (1 + g) ** high_growth_years * (1 + terminal_g)) / (cost_of_equity - terminal_g) / (1 + cost_of_equity) ** high_growth_years
            valuations["FCFE"] = fcfe_value + terminal_value
        else:
            missing_data.append("FCFE: Negative or zero free cash flow to equity")
        
        # FCFF (Two-Stage)
        if fcff > 0 and (wacc - g) > 0:
            fcff_value = 0
            for t in range(1, high_growth_years + 1):
                fcff_value += fcff * (1 + g) ** t / (1 + wacc) ** t
            terminal_value = (fcff * (1 + g) ** high_growth_years * (1 + terminal_g)) / (wacc - terminal_g) / (1 + wacc) ** high_growth_years
            valuations["FCFF"] = (fcff_value + terminal_value) / shares_outstanding if shares_outstanding != 0 else 0
        else:
            missing_data.append("FCFF: Negative or zero free cash flow to firm")
        
        # Relative valuations
        eps = info.get("trailingEps", 0)
        sector_pe = 15.0
        if eps > 0:
            valuations["Relative P/E"] = eps * sector_pe
        else:
            missing_data.append("Relative P/E: Negative or zero EPS")
        
        book_value_per_share = equity_val / shares_outstanding if shares_outstanding != 0 else 0
        sector_pb = 2.0
        if book_value_per_share > 0:
            valuations["Relative P/B"] = book_value_per_share * sector_pb
            valuations["Book Value"] = book_value_per_share
            valuations["Liquidation Value"] = book_value_per_share * 0.8
        else:
            missing_data.append("Relative P/B: Negative or zero book value per share")
        
        # Assumptions dict
        assumptions = {
            "Risk-Free Rate": f"{risk_free_rate * 100:.2f}%",
            "Equity Risk Premium": f"{equity_risk_premium * 100:.2f}%",
            "Beta": f"{beta:.2f}",
            "Cost of Equity": f"{cost_of_equity * 100:.2f}%",
            "Cost of Debt": f"{cost_of_debt * 100:.2f}%",
            "WACC": f"{wacc * 100:.2f}%",
            "High-Growth Rate": f"{g * 100:.2f}%",
            "Terminal Growth Rate": f"{terminal_g * 100:.2f}%",
            "Sector P/E": f"{sector_pe:.2f}",
            "Sector P/B": f"{sector_pb:.2f}",
            "Tax Rate": f"{tax_rate * 100:.0f}%"
        }
        
        # Chart data
        valuation_chart = [
            {'model': k, 'value': v}
            for k, v in valuations.items()
            if not np.isnan(v) and v is not None and v > 0
        ]
        
        return {
            'ticker': ticker,
            'valuations': valuations,
            'assumptions': assumptions,
            'missing_data': missing_data,
            'current_price': info.get('currentPrice', 0),
            'valuation_chart': valuation_chart
        }

if __name__ == "__main__":
    # Example usage
    valuation = ValuationService.get_valuation_analysis("AAPL")
    print(valuation)