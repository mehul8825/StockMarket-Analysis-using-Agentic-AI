import yfinance as yf
import pandas as pd
import numpy as np


# class FinancialAnalysisService:
    
#     @staticmethod
#     def get_financial_analysis(ticker):
#         """Get comprehensive financial analysis"""
#         stock = yf.Ticker(ticker)
        
#         info = stock.info
#         income_stmt = stock.income_stmt
#         balance_sheet = stock.balance_sheet
#         cashflow = stock.cashflow
        
#         # Calculate ratios
#         ratios = {
#             "Trailing P/E": info.get("trailingPE"),
#             "Forward P/E": info.get("forwardPE"),
#             "Price/Book Ratio": info.get("priceToBook"),
#             "Price/Sales Ratio": info.get("priceToSalesTrailing12Months"),
#             "EV/EBITDA": info.get("enterpriseToEbitda"),
#             "Return on Equity (ROE)": info.get("returnOnEquity"),
#             "Return on Assets (ROA)": info.get("returnOnAssets"),
#             "Debt-to-Equity": info.get("debtToEquity"),
#             "Current Ratio": info.get("currentRatio"),
#             "Dividend Yield": info.get("dividendYield"),
#             "PEG Ratio": info.get("pegRatio"),
#         }
        
#         # Calculate growth metrics
#         growth_metrics = {}
#         if not income_stmt.empty and income_stmt.shape[1] >= 2:
#             latest_col = income_stmt.columns[0]
#             prev_col = income_stmt.columns[1]
            
#             if "Total Revenue" in income_stmt.index:
#                 revenue_latest = income_stmt.loc["Total Revenue", latest_col]
#                 revenue_prev = income_stmt.loc["Total Revenue", prev_col]
#                 if revenue_prev != 0:
#                     growth_metrics["revenue_growth"] = ((revenue_latest - revenue_prev) / revenue_prev) * 100
            
#             if "Net Income" in income_stmt.index:
#                 ni_latest = income_stmt.loc["Net Income", latest_col]
#                 ni_prev = income_stmt.loc["Net Income", prev_col]
#                 if ni_prev != 0:
#                     growth_metrics["net_income_growth"] = ((ni_latest - ni_prev) / ni_prev) * 100
            
#             if "Diluted EPS" in income_stmt.index:
#                 eps_latest = income_stmt.loc["Diluted EPS", latest_col]
#                 eps_prev = income_stmt.loc["Diluted EPS", prev_col]
#                 if eps_prev != 0:
#                     growth_metrics["eps_growth"] = ((eps_latest - eps_prev) / eps_prev) * 100
            
#             if "Operating Income" in income_stmt.index and "Total Revenue" in income_stmt.index:
#                 op_income = income_stmt.loc["Operating Income", latest_col]
#                 revenue = income_stmt.loc["Total Revenue", latest_col]
#                 if revenue != 0:
#                     growth_metrics["operating_margin"] = (op_income / revenue) * 100
        
#         # Balance sheet metrics
#         balance_sheet_metrics = {}
#         if not balance_sheet.empty:
#             latest_bs = balance_sheet.iloc[:, 0]
#             balance_sheet_metrics = {
#                 "Total Equity": latest_bs.get("Stockholders Equity"),
#                 "Total Debt": latest_bs.get("Total Debt"),
#                 "Cash and Equivalents": latest_bs.get("Cash And Cash Equivalents"),
#             }
        
#         # Cash flow metrics
#         cash_flow_metrics = {}
#         if not cashflow.empty and cashflow.shape[1] >= 2:
#             latest_cf = cashflow.columns[0]
#             prev_cf = cashflow.columns[1]
            
#             if "Operating Cash Flow" in cashflow.index:
#                 ocf_latest = cashflow.loc["Operating Cash Flow", latest_cf]
#                 ocf_prev = cashflow.loc["Operating Cash Flow", prev_cf]
#                 if ocf_prev != 0:
#                     cash_flow_metrics["Operating Cash Flow Growth (%)"] = ((ocf_latest - ocf_prev) / ocf_prev) * 100
            
#             cash_flow_metrics["Capital Expenditure (Latest Period)"] = cashflow.loc["Capital Expenditure", latest_cf] if "Capital Expenditure" in cashflow.index else None
#             cash_flow_metrics["Free Cash Flow (Latest Period)"] = cashflow.loc["Free Cash Flow", latest_cf] if "Free Cash Flow" in cashflow.index else None
        
#         # Convert DataFrames to JSON-friendly format
#         income_statement_data = FinancialAnalysisService._df_to_dict(income_stmt)
#         balance_sheet_data = FinancialAnalysisService._df_to_dict(balance_sheet)
#         cash_flow_data = FinancialAnalysisService._df_to_dict(cashflow)
        
#         # Historical data
#         historical_data = FinancialAnalysisService._build_historical_data(
#             income_stmt, balance_sheet, cashflow
#         )
        
#         # Other fundamentals
#         other_fundamentals = {
#             "Dividend Yield": info.get("dividendYield"),
#             "Analyst Price Target High": info.get("targetHighPrice"),
#             "Analyst Price Target Low": info.get("targetLowPrice"),
#             "Analyst Price Target Mean": info.get("targetMeanPrice"),
#             "Number of Analyst Opinions": info.get("numberOfAnalystOpinions"),
#         }
        
#         # Prepare chart data
#         ratios_chart = [
#             {'name': k, 'value': v} 
#             for k, v in ratios.items() 
#             if v is not None
#         ]
        
#         growth_chart = [
#             {'name': k.replace('_', ' ').title(), 'value': v}
#             for k, v in growth_metrics.items()
#             if v is not None
#         ]
        
#         balance_pie_chart = [
#             {'name': k, 'value': v}
#             for k, v in balance_sheet_metrics.items()
#             if v is not None and v > 0
#         ]
        
#         return {
#             'ticker': ticker,
#             'ratios': ratios,
#             **growth_metrics,
#             'balance_sheet_metrics': balance_sheet_metrics,
#             'cash_flow_metrics': cash_flow_metrics,
#             'income_statement': income_statement_data,
#             'balance_sheet': balance_sheet_data,
#             'cash_flow': cash_flow_data,
#             'historical_data': historical_data,
#             'other_fundamentals': other_fundamentals,
#             'ratios_chart': ratios_chart,
#             'growth_chart': growth_chart,
#             'balance_pie_chart': balance_pie_chart,
#             'historical_trends': historical_data
#         }
    
#     @staticmethod
#     def _df_to_dict(df):
#         """Convert DataFrame to JSON-friendly dictionary"""
#         if df.empty:
#             return {}
        
#         result = {}
#         for col in df.columns:
#             col_data = {}
#             for idx in df.index:
#                 value = df.loc[idx, col]
#                 if pd.notna(value):
#                     col_data[str(idx)] = float(value) if isinstance(value, (int, float)) else str(value)
#             result[str(col)] = col_data
        
#         return result
    
#     @staticmethod
#     def _build_historical_data(income_stmt, balance_sheet, cashflow):
#         """Build historical trends data"""
#         historical = {}
        
#         years = income_stmt.columns.astype(str).tolist() if not income_stmt.empty else []
        
#         for year in years:
#             year_data = {}
            
#             if year in income_stmt.columns.astype(str):
#                 year_data["Revenue"] = income_stmt.loc["Total Revenue", year] if "Total Revenue" in income_stmt.index else None
#                 year_data["Net Income"] = income_stmt.loc["Net Income", year] if "Net Income" in income_stmt.index else None
#                 year_data["EPS"] = income_stmt.loc["Diluted EPS", year] if "Diluted EPS" in income_stmt.index else None
            
#             if year in balance_sheet.columns.astype(str):
#                 year_data["Total Equity"] = balance_sheet.loc["Stockholders Equity", year] if "Stockholders Equity" in balance_sheet.index else None
#                 year_data["Total Debt"] = balance_sheet.loc["Total Debt", year] if "Total Debt" in balance_sheet.index else None
            
#             if year in cashflow.columns.astype(str):
#                 year_data["Free Cash Flow"] = cashflow.loc["Free Cash Flow", year] if "Free Cash Flow" in cashflow.index else None
            
#             historical[year] = year_data
        
#         return historical

class FinancialAnalysisService:
    
    @staticmethod
    def get_financial_analysis(ticker):
        """Get comprehensive financial analysis"""
        stock = yf.Ticker(ticker)
        
        info = stock.info
        income_stmt = stock.income_stmt
        balance_sheet = stock.balance_sheet
        cashflow = stock.cashflow
        
        # Calculate ratios
        ratios = {
            "Trailing P/E": info.get("trailingPE"),
            "Forward P/E": info.get("forwardPE"),
            "Price/Book Ratio": info.get("priceToBook"),
            "Price/Sales Ratio": info.get("priceToSalesTrailing12Months"),
            "EV/EBITDA": info.get("enterpriseToEbitda"),
            "Return on Equity (ROE)": info.get("returnOnEquity"),
            "Return on Assets (ROA)": info.get("returnOnAssets"),
            "Debt-to-Equity": info.get("debtToEquity"),
            "Current Ratio": info.get("currentRatio"),
            "Dividend Yield": info.get("dividendYield"),
            "PEG Ratio": info.get("pegRatio"),
        }
        
        # Calculate growth metrics
        growth_metrics = {}
        if not income_stmt.empty and income_stmt.shape[1] >= 2:
            latest_col = income_stmt.columns[0]
            prev_col = income_stmt.columns[1]
            
            if "Total Revenue" in income_stmt.index:
                revenue_latest = income_stmt.loc["Total Revenue", latest_col]
                revenue_prev = income_stmt.loc["Total Revenue", prev_col]
                if revenue_prev != 0:
                    growth_metrics["revenue_growth"] = ((revenue_latest - revenue_prev) / revenue_prev) * 100
            
            if "Net Income" in income_stmt.index:
                ni_latest = income_stmt.loc["Net Income", latest_col]
                ni_prev = income_stmt.loc["Net Income", prev_col]
                if ni_prev != 0:
                    growth_metrics["net_income_growth"] = ((ni_latest - ni_prev) / ni_prev) * 100
            
            if "Diluted EPS" in income_stmt.index:
                eps_latest = income_stmt.loc["Diluted EPS", latest_col]
                eps_prev = income_stmt.loc["Diluted EPS", prev_col]
                if eps_prev != 0:
                    growth_metrics["eps_growth"] = ((eps_latest - eps_prev) / eps_prev) * 100
            
            if "Operating Income" in income_stmt.index and "Total Revenue" in income_stmt.index:
                op_income = income_stmt.loc["Operating Income", latest_col]
                revenue = income_stmt.loc["Total Revenue", latest_col]
                if revenue != 0:
                    growth_metrics["operating_margin"] = (op_income / revenue) * 100
        
        # Balance sheet metrics
        balance_sheet_metrics = {}
        if not balance_sheet.empty:
            latest_bs = balance_sheet.iloc[:, 0]
            balance_sheet_metrics = {
                "Total Equity": latest_bs.get("Stockholders Equity"),
                "Total Debt": latest_bs.get("Total Debt"),
                "Cash and Equivalents": latest_bs.get("Cash And Cash Equivalents"),
            }
        
        # Cash flow metrics
        cash_flow_metrics = {}
        if not cashflow.empty and cashflow.shape[1] >= 2:
            latest_cf = cashflow.columns[0]
            prev_cf = cashflow.columns[1]
            
            if "Operating Cash Flow" in cashflow.index:
                ocf_latest = cashflow.loc["Operating Cash Flow", latest_cf]
                ocf_prev = cashflow.loc["Operating Cash Flow", prev_cf]
                if ocf_prev != 0:
                    cash_flow_metrics["Operating Cash Flow Growth (%)"] = ((ocf_latest - ocf_prev) / ocf_prev) * 100
            
            cash_flow_metrics["Capital Expenditure (Latest Period)"] = cashflow.loc["Capital Expenditure", latest_cf] if "Capital Expenditure" in cashflow.index else None
            cash_flow_metrics["Free Cash Flow (Latest Period)"] = cashflow.loc["Free Cash Flow", latest_cf] if "Free Cash Flow" in cashflow.index else None
        
        # Convert DataFrames to JSON-friendly format
        income_statement_data = FinancialAnalysisService._df_to_dict(income_stmt)
        balance_sheet_data = FinancialAnalysisService._df_to_dict(balance_sheet)
        cash_flow_data = FinancialAnalysisService._df_to_dict(cashflow)
        
        # Historical data - FIXED VERSION
        historical_data = FinancialAnalysisService._build_historical_data(
            income_stmt, balance_sheet, cashflow
        )
        
        # Other fundamentals
        other_fundamentals = {
            "Dividend Yield": info.get("dividendYield"),
            "Analyst Price Target High": info.get("targetHighPrice"),
            "Analyst Price Target Low": info.get("targetLowPrice"),
            "Analyst Price Target Mean": info.get("targetMeanPrice"),
            "Number of Analyst Opinions": info.get("numberOfAnalystOpinions"),
        }
        
        # Prepare chart data
        ratios_chart = [
            {'name': k, 'value': v} 
            for k, v in ratios.items() 
            if v is not None
        ]
        
        growth_chart = [
            {'name': k.replace('_', ' ').title(), 'value': v}
            for k, v in growth_metrics.items()
            if v is not None
        ]
        
        balance_pie_chart = [
            {'name': k, 'value': v}
            for k, v in balance_sheet_metrics.items()
            if v is not None and v > 0
        ]
        
        return {
            'ticker': ticker,
            'ratios': ratios,
            **growth_metrics,
            'balance_sheet_metrics': balance_sheet_metrics,
            'cash_flow_metrics': cash_flow_metrics,
            'income_statement': income_statement_data,
            'balance_sheet': balance_sheet_data,
            'cash_flow': cash_flow_data,
            'historical_data': historical_data,
            'other_fundamentals': other_fundamentals,
            'ratios_chart': ratios_chart,
            'growth_chart': growth_chart,
            'balance_pie_chart': balance_pie_chart,
            'historical_trends': historical_data  # Use the same data for trends
        }
    
    @staticmethod
    def _df_to_dict(df):
        """Convert DataFrame to JSON-friendly dictionary"""
        if df.empty:
            return {}
        
        result = {}
        for col in df.columns:
            col_data = {}
            for idx in df.index:
                value = df.loc[idx, col]
                if pd.notna(value):
                    # Convert to float if numeric, otherwise string
                    if isinstance(value, (int, float, np.number)):
                        col_data[str(idx)] = float(value)
                    else:
                        col_data[str(idx)] = str(value)
            result[str(col)] = col_data
        
        return result
    
    @staticmethod
    def _build_historical_data(income_stmt, balance_sheet, cashflow):
        """Build historical trends data - FIXED VERSION"""
        historical = {}
        
        # Get all available years from income statement
        years = income_stmt.columns.astype(str).tolist() if not income_stmt.empty else []
        
        for year in years:
            year_data = {}
            
            # Income statement data
            if not income_stmt.empty and year in income_stmt.columns.astype(str):
                year_data["Revenue"] = float(income_stmt.loc["Total Revenue", year]) if "Total Revenue" in income_stmt.index and pd.notna(income_stmt.loc["Total Revenue", year]) else None
                year_data["Net Income"] = float(income_stmt.loc["Net Income", year]) if "Net Income" in income_stmt.index and pd.notna(income_stmt.loc["Net Income", year]) else None
                year_data["EPS"] = float(income_stmt.loc["Diluted EPS", year]) if "Diluted EPS" in income_stmt.index and pd.notna(income_stmt.loc["Diluted EPS", year]) else None
            
            # Balance sheet data
            if not balance_sheet.empty and year in balance_sheet.columns.astype(str):
                year_data["Total Equity"] = float(balance_sheet.loc["Stockholders Equity", year]) if "Stockholders Equity" in balance_sheet.index and pd.notna(balance_sheet.loc["Stockholders Equity", year]) else None
                year_data["Total Debt"] = float(balance_sheet.loc["Total Debt", year]) if "Total Debt" in balance_sheet.index and pd.notna(balance_sheet.loc["Total Debt", year]) else None
            
            # Cash flow data
            if not cashflow.empty and year in cashflow.columns.astype(str):
                year_data["Free Cash Flow"] = float(cashflow.loc["Free Cash Flow", year]) if "Free Cash Flow" in cashflow.index and pd.notna(cashflow.loc["Free Cash Flow", year]) else None
            
            # Remove None values to keep the JSON clean
            year_data = {k: v for k, v in year_data.items() if v is not None}
            
            if year_data:  # Only add year if we have data
                historical[year] = year_data
        
        return historical