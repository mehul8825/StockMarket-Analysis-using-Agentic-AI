# chatbot/tools.py
"""
All LangChain @tool functions for the FinHelper agent.
- No Django imports → pure Python, reusable in tests / CLI
- Shared utilities (ticker lookup, date parsing, caching)
- Fixed bugs from your version
- One `company_lookup` function (you said you were missing it)
"""


import logging
from datetime import datetime, date, timedelta
from functools import lru_cache
from typing import Dict, Any, List, TypedDict

import numpy as np
import pandas as pd
import yfinance as yf
from keras.models import Sequential
from keras.layers import LSTM, Dense, Dropout
from langchain_core.tools import tool
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.metrics import accuracy_score
import os
import dotenv
# --------------------------------------------------------------------------- #
# Logging
# --------------------------------------------------------------------------- #
log = logging.getLogger(__name__)
if not log.handlers:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")


# --------------------------------------------------------------------------- #
# Shared Utilities
# --------------------------------------------------------------------------- #
def safe_div(a: float | int, b: float | int, default: float = 0.0) -> float:
    """Avoid ZeroDivisionError."""
    return float(a) / float(b) if b != 0 else default


@lru_cache(maxsize=512)
def _ticker_search_cache(query: str) -> str | None:
    """Internal cached lookup."""
    try:
        res = yf.Search(query).quotes
        return res[0]["symbol"] if res else None
    except Exception:
        return None


def company_lookup(company_name: str) -> str:
    """
    Public ticker lookup – raises ValueError on failure.
    Used by all tools.
    """
    symbol = _ticker_search_cache(company_name.lower())
    if not symbol:
        raise ValueError(f"Ticker not found for '{company_name}'")
    return symbol


def parse_date(date_str: str) -> datetime:
    """Accepts dd-mm-yyyy or yyyy-mm-dd."""
    for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Invalid date format: {date_str}")


# --------------------------------------------------------------------------- #
# Tavily Search Tool
# --------------------------------------------------------------------------- #
# --------------------------------------------------------------------------- #
# Technical Indicators
# --------------------------------------------------------------------------- #
def compute_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    # Ensure Close is a 1-D float Series
    close = df["Close"].astype(float).squeeze()

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=14).mean()
    avg_loss = loss.rolling(window=14).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))

    df["EMA_14"] = close.ewm(span=14, adjust=False).mean()
    df["EMA_50"] = close.ewm(span=50, adjust=False).mean()
    df["MACD"] = df["EMA_14"] - df["EMA_50"]

    df["Support_Zone"] = df["Low"].rolling(window=20).min()
    df["Resistance_Zone"] = df["High"].rolling(window=20).max()

    ma20 = close.rolling(window=20).mean()
    std20 = close.rolling(window=20).std()

    # If std20 ended up as a DataFrame for whatever reason, squeeze to Series
    if isinstance(std20, pd.DataFrame):
        std20 = std20.squeeze()
    if isinstance(ma20, pd.DataFrame):
        ma20 = ma20.squeeze()

    df["MA_20"] = ma20
    df["BB_upper"] = ma20 + 2 * std20
    df["BB_lower"] = ma20 - 2 * std20

    df["ADX"] = (df["High"] - df["Low"]).rolling(window=14).mean()
    return df

# --------------------------------------------------------------------------- #
# 1. fetch_technicals
# --------------------------------------------------------------------------- #
class TechnicalsOut(TypedDict):
    latest: pd.Series
    last_close: float
    last_support: float
    last_resistance: float
    diff_support: float
    diff_resistance: float
    top_features: List[Dict[str, float]]


@tool
def fetch_technicals(
    company_name: str,
    start_date: str = "01-01-2020",
    end_date: str = str(date.today()),
) -> TechnicalsOut | Dict[str, str]:
    """Technical analysis + bounce prediction."""
    try:
        start_dt = parse_date(start_date)
        end_dt = parse_date(end_date)
        if start_dt >= end_dt:
            raise ValueError("start_date must be before end_date")
    except Exception as e:
        log.warning("Date error – using 5-year fallback: %s", e)
        end_dt = datetime.today()
        start_dt = end_dt - timedelta(days=5 * 365)

    start_str = start_dt.strftime("%Y-%m-%d")
    end_str = end_dt.strftime("%Y-%m-%d")

    try:
        ticker = company_lookup(company_name)
    except Exception as e:
        return {"error": str(e)}

    try:
        df = yf.download(ticker, start=start_str, end=end_str, auto_adjust=True)
        if df.empty:
            raise ValueError("Empty data")
    except Exception as e:
        return {"error": f"Download failed: {e}"}

    required = ["Open", "High", "Low", "Close", "Volume"]
    df = df[required].copy()
    df[required] = df[required].ffill().bfill()
    df.index = pd.to_datetime(df.index)

    df = compute_technical_indicators(df).dropna()
    if df.empty:
        return {"error": "Not enough data after indicators"}

    # ML: Predict bounce
    df["Next_Close"] = df["Close"].shift(-1)
    df["Bounce"] = (df["Next_Close"] > df["Support_Zone"]).astype(int)

    feature_cols = [
        "RSI", "EMA_14", "EMA_50", "MACD", "Support_Zone", "Resistance_Zone",
        "BB_upper", "BB_lower", "ADX", "Close", "Volume"
    ]
    X = df[feature_cols]
    y = df["Bounce"]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    train_size = int(len(X_scaled) * 0.8)
    X_train, X_test = X_scaled[:train_size], X_scaled[train_size:]
    y_train, y_test = y.iloc[:train_size], y.iloc[train_size:]

    rf = RandomForestClassifier(n_estimators=120, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    accuracy_score(y_test, rf.predict(X_test))

    importances = pd.DataFrame({
        "Feature": feature_cols,
        "Importance": rf.feature_importances_
    }).sort_values(by="Importance", ascending=False)

    top_features = [
        {"name": row["Feature"], "importance": round(row["Importance"], 4)}
        for _, row in importances.head(3).iterrows()
    ]

    latest = df.iloc[-1]
    last_close = float(latest["Close"])
    last_support = float(latest["Support_Zone"])
    last_resistance = float(latest["Resistance_Zone"])

    diff_support = abs(last_close - last_support) / last_support * 100 if last_support else 0.0
    diff_resistance = abs(last_resistance - last_close) / last_resistance * 100 if last_resistance else 0.0

    return {
        "latest": dict(latest),
        "last_close": last_close,
        "last_support": last_support,
        "last_resistance": last_resistance,
        "diff_support": round(diff_support, 2),
        "diff_resistance": round(diff_resistance, 2),
        "top_features": top_features,
    }


# --------------------------------------------------------------------------- #
# 2. fetch_fundamentals
# --------------------------------------------------------------------------- #
SECTOR_MULTS = {
    "utilities": {"pe": 15.0, "pb": 2.0, "ev_ebitda": 8.0},
    "technology": {"pe": 30.0, "pb": 5.0, "ev_ebitda": 15.0},
    "financial": {"pe": 12.0, "pb": 1.5, "ev_ebitda": 10.0},
    "default": {"pe": 18.0, "pb": 2.5, "ev_ebitda": 9.0},
}


def _two_stage_dcf(cashflow: float, g_high: float, g_term: float, discount: float, years: int = 5) -> float:
    if cashflow <= 0 or (discount - g_high) <= 0:
        return 0.0
    pv = 0.0
    for t in range(1, years + 1):
        pv += cashflow * (1 + g_high) ** t / (1 + discount) ** t
    terminal = cashflow * (1 + g_high) ** years * (1 + g_term) / (discount - g_term) / (1 + discount) ** years
    return pv + terminal


@tool
def fetch_fundamentals(company_name: str) -> Dict[str, Any]:
    """Intrinsic valuation + financial health."""
    data: Dict[str, Any] = {}
    missing: List[str] = []

    try:
        ticker = company_lookup(company_name)
    except Exception as e:
        return {"error": str(e)}

    t = yf.Ticker(ticker)
    info = t.info
    income = t.income_stmt
    balance = t.balance_sheet
    cash = t.cashflow

    # Ratios
    ratios = {
        "Trailing P/E": info.get("trailingPE"),
        "Forward P/E": info.get("forwardPE"),
        "Price/Book": info.get("priceToBook"),
        "EV/EBITDA": info.get("enterpriseToEbitda"),
        "ROE": info.get("returnOnEquity"),
        "Debt/Equity": info.get("debtToEquity"),
        "Dividend Yield": info.get("dividendYield"),
    }
    data["financial_ratios"] = {k: v for k, v in ratios.items() if v is not None}

    # Balance Sheet
    bs = {}
    if not balance.empty:
        latest = balance.iloc[:, 0]
        bs["Total Equity"] = latest.get("Stockholders Equity")
        bs["Total Debt"] = latest.get("Total Debt")
        bs["Cash"] = latest.get("Cash And Cash Equivalents")
        if balance.shape[1] > 1:
            prev = balance.iloc[:, 1]
            if bs["Total Equity"] and prev.get("Stockholders Equity"):
                bs["Equity Growth (%)"] = round(safe_div(bs["Total Equity"] - prev.get("Stockholders Equity"), prev.get("Stockholders Equity")) * 100, 2)
    data["balance_sheet_metrics"] = {k: v for k, v in bs.items() if v is not None}

    # Cash Flow
    cf = {}
    if not cash.empty:
        latest = cash.iloc[:, 0]
        cf["Capex"] = latest.get("Capital Expenditure")
        cf["Free Cash Flow"] = latest.get("Free Cash Flow")
        if cf["Free Cash Flow"] is None:
            op_cf = latest.get("Operating Cash Flow", 0)
            capex = latest.get("Capital Expenditure", 0)
            cf["Free Cash Flow"] = op_cf + capex
    data["cash_flow_metrics"] = {k: v for k, v in cf.items() if v is not None}

    # Assumptions
    risk_free = 0.0649
    premium = 0.0726
    beta = info.get("beta", 1.0)
    cost_equity = risk_free + beta * premium

    g_high = 0.03
    if not income.empty and "Diluted EPS" in income.index and income.shape[1] >= 3:
        eps = income.loc["Diluted EPS"].dropna().iloc[:3]
        if len(eps) >= 2:
            growths = [(eps.iloc[i] - eps.iloc[i + 1]) / eps.iloc[i + 1] for i in range(len(eps) - 1)]
            g_high = min(np.mean([g for g in growths if g > 0]) or 0.03, cost_equity * 0.5)

    shares = info.get("sharesOutstanding", 1) or 1
    dps = info.get("trailingAnnualDividendRate", 0) or 0
    fcfe = safe_div(
        income.loc["Net Income", income.columns[0]] if not income.empty else 0
        + cash.loc["Depreciation", cash.columns[0]] if not cash.empty else 0
        - cash.loc["Capital Expenditure", cash.columns[0]] if not cash.empty else 0,
        shares
    )
    fcff = cash.loc["Operating Cash Flow", cash.columns[0]] - cash.loc["Capital Expenditure", cash.columns[0]] if not cash.empty else 0

    sector = info.get("sector", "").lower()
    mults = next((v for k, v in SECTOR_MULTS.items() if k in sector), SECTOR_MULTS["default"])

    assumptions = {
        "Cost of Equity": round(cost_equity, 4),
        "High-Growth Rate": round(g_high, 4),
        "Sector P/E": mults["pe"],
    }
    data["assumptions"] = assumptions

    # Valuations
    vals = {}
    if dps > 0: vals["DDM"] = _two_stage_dcf(dps, g_high, 0.02, cost_equity)
    if fcfe > 0: vals["FCFE"] = _two_stage_dcf(fcfe, g_high, 0.02, cost_equity)
    if fcff > 0: vals["FCFF"] = _two_stage_dcf(fcff, g_high, 0.02, cost_equity) / shares
    if info.get("trailingEps", 0) > 0: vals["Relative P/E"] = info["trailingEps"] * mults["pe"]

    data["valuation_models"] = {k: round(v, 2) for k, v in vals.items() if v > 0}
    return data


# --------------------------------------------------------------------------- #
# 3. fetch_lstm_forecast
# --------------------------------------------------------------------------- #
_model_cache: Dict[tuple, tuple] = {}


def _build_lstm(seq_len: int) -> Sequential:
    model = Sequential()
    model.add(LSTM(50, input_shape=(seq_len, 1)))
    model.add(Dropout(0.2))
    model.add(Dense(1))
    model.compile(optimizer="adam", loss="mse")
    return model


@tool
def fetch_lstm_forecast(
    company_name: str,
    k: int = 5,
    start_date: str = "01-01-2010",
    end_date: str = str(date.today()),
    seq_len: int = 60,
) -> Dict[str, Any]:
    """
    LSTM Stock Forecasting Tool

    Purpose:
    Uses a trained Long Short-Term Memory (LSTM) neural network to predict the future 
    stock prices of a given company based on its historical closing data fetched via Yahoo Finance.

    When to Use:
    Trigger this tool whenever the user explicitly or implicitly asks for:
    - A forecast, prediction, or projection of a stock’s future price.
    - The expected trend or direction (upward/downward/neutral) of a company’s stock.
    - AI-based or LSTM-based price analysis.
    - Numerical insight into how a stock might move in the next few days.
    - Comparative future outlooks between multiple companies.

    Example Prompts:
    - "Predict the next 5 days of Tesla’s stock price using your LSTM model."
    - "What does your LSTM forecast for Apple next week?"
    - "Show me the predicted price trend for Reliance."
    - "Based on the AI model, what will TCS trade at in 3 days?"
    - "Give me a 7-day LSTM-based forecast for Nifty 50."

    Inputs:
    - company_name (str): Name or ticker of the company (e.g., 'AAPL', 'RELIANCE.NS').
    - k (int, optional): Number of future days to forecast. Defaults to 5.
    - start_date (str, optional): Start date for historical data, format 'DD-MM-YYYY'. Defaults to '01-01-2010'.
    - end_date (str, optional): End date for historical data, format 'DD-MM-YYYY'. Defaults to today’s date.
    - seq_len (int, optional): Sequence length (number of previous days used for prediction). Defaults to 60.

    Output:
    Returns a dictionary with:
    - "company_name": Resolved ticker symbol.
    - "forecasts": List of predicted future closing prices (float values rounded to 2 decimals).

    When NOT to Use:
    - When the user wants *current* or *live* stock prices (use a price snapshot or data fetch tool instead).
    - When the user asks for investment advice, portfolio suggestions, or qualitative opinions 
      (use sentiment or news analysis tools instead).

    Example Output:
    {
        "company_name": "AAPL",
        "forecasts": [214.56, 215.12, 216.03, 216.88, 217.45]
    }
    """
    try:
        start_dt = parse_date(start_date)
        end_dt = parse_date(end_date)
        if start_dt >= end_dt:
            raise ValueError("Invalid date range")
    except Exception as e:
        return {"error": f"Date error: {e}"}

    start_str = start_dt.strftime("%Y-%m-%d")
    end_str = end_dt.strftime("%Y-%m-%d")

    try:
        ticker = company_lookup(company_name)
    except Exception as e:
        return {"error": str(e)}

    cache_key = (ticker, start_str, end_str, seq_len)

    try:
        df = yf.download(ticker, start=start_str, end=end_str, auto_adjust=True)
        if df.empty or "Close" not in df.columns:
            raise ValueError("No Close data")
    except Exception as e:
        return {"error": f"Download failed: {e}"}

    series = df["Close"].dropna().values.reshape(-1, 1)
    if len(series) < seq_len + k + 10:
        return {"error": f"Not enough data ({len(series)} points)"}

    if cache_key in _model_cache:
        model, scaler, scaled = _model_cache[cache_key]
    else:
        scaler = MinMaxScaler()
        scaled = scaler.fit_transform(series)

        X, y = [], []
        for i in range(seq_len, len(scaled)):
            X.append(scaled[i - seq_len:i])
            y.append(scaled[i])
        X, y = np.array(X), np.array(y)

        model = _build_lstm(seq_len)
        model.fit(X, y, epochs=50, batch_size=32, verbose=0, shuffle=False)

        _model_cache[cache_key] = (model, scaler, scaled)

    # Forecast
    last = scaled[-seq_len:].reshape(1, seq_len, 1)
    preds = []
    cur = last.copy()
    for _ in range(k):
        pred = model.predict(cur, verbose=0)[0, 0]
        preds.append(pred)
        cur = np.roll(cur, -1, axis=1)
        cur[0, -1, 0] = pred

    forecasts = scaler.inverse_transform(np.array(preds).reshape(-1, 1)).flatten()
    return {"company_name": ticker, "forecasts": [round(float(p), 2) for p in forecasts]}


# --------------------------------------------------------------------------- #
# Export for graph
# --------------------------------------------------------------------------- #
ALL_TOOLS = [
    fetch_technicals,
    fetch_fundamentals,
    fetch_lstm_forecast,
]