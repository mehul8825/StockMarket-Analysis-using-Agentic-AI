import yfinance as yf
import pandas as pd
import numpy as np

class MarketDataService:
    @staticmethod
    def get_market_data(ticker: str, period: str = "6mo", interval: str = "1d"):
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period, interval=interval)

            if hist.empty:
                raise ValueError("No market data found for this ticker.")

            hist.reset_index(inplace=True)
            hist["Date"] = hist["Date"].astype(str)

            # --- Basic Moving Averages ---
            hist["SMA_20"] = hist["Close"].rolling(window=20).mean()
            hist["SMA_50"] = hist["Close"].rolling(window=50).mean()

            # --- RSI ---
            delta = hist["Close"].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            hist["RSI"] = 100 - (100 / (1 + rs))

            # --- MACD ---
            short_ema = hist["Close"].ewm(span=12, adjust=False).mean()
            long_ema = hist["Close"].ewm(span=26, adjust=False).mean()
            hist["MACD"] = short_ema - long_ema
            hist["Signal"] = hist["MACD"].ewm(span=9, adjust=False).mean()

            # --- OBV (On-Balance Volume) ---
            hist["OBV"] = (np.sign(hist["Close"].diff()) * hist["Volume"]).fillna(0).cumsum()

            # --- Stochastic Oscillator ---
            low_min = hist["Low"].rolling(window=14).min()
            high_max = hist["High"].rolling(window=14).max()
            hist["%K"] = (hist["Close"] - low_min) * 100 / (high_max - low_min)
            hist["%D"] = hist["%K"].rolling(window=3).mean()

            # --- Daily Return ---
            hist["Daily_Return"] = hist["Close"].pct_change() * 100

            # --- Summary ---
            info = stock.info or {}
            summary = {
                "ticker": ticker,
                "period": period,
                "interval": interval,
                "latest_price": round(hist["Close"].iloc[-1], 2),
                "change_percent": round(hist["Daily_Return"].iloc[-1], 2) if not np.isnan(hist["Daily_Return"].iloc[-1]) else 0,
                "avg_volume": int(hist["Volume"].mean()),
                "high_52week": round(info.get("fiftyTwoWeekHigh", 0) or 0, 2),
                "low_52week": round(info.get("fiftyTwoWeekLow", 0) or 0, 2),
            }

            # --- Clean up NaN/inf before returning ---
            hist = hist.replace([np.inf, -np.inf], None)
            hist = hist.where(pd.notnull(hist), None)

            # Limit data to latest 180 points (to reduce payload)
            hist = hist.tail(180)

            # Convert safely to list of dicts
            chart_data = []
            for _, row in hist.iterrows():
                clean_row = {}
                for k, v in row.items():
                    if isinstance(v, (float, int)) and (pd.isna(v) or v == np.inf or v == -np.inf):
                        clean_row[k] = None
                    else:
                        clean_row[k] = v
                chart_data.append(clean_row)

            return {"summary": summary, "chart": chart_data}

        except Exception as e:
            raise Exception(f"Error fetching market data: {str(e)}")
