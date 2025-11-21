import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix


class TechnicalAnalysisService:
    
    @staticmethod
    def compute_technical_indicators(df):
        """Calculate all technical indicators"""
        # RSI
        delta = df['Close'].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)
        avg_gain = gain.rolling(window=14).mean()
        avg_loss = loss.rolling(window=14).mean()
        rs = avg_gain / avg_loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # EMAs
        df['EMA_14'] = df['Close'].ewm(span=14, adjust=False).mean()
        df['EMA_50'] = df['Close'].ewm(span=50, adjust=False).mean()
        
        # MACD
        df['MACD'] = df['EMA_14'] - df['EMA_50']
        df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
        
        # Support/Resistance
        df['Support_Zone'] = df['Low'].rolling(window=20).min()
        df['Resistance_Zone'] = df['High'].rolling(window=20).max()
        
        # Bollinger Bands
        df['MA_20'] = df['Close'].rolling(window=20).mean()
        df['BB_upper'] = df['MA_20'] + 2 * df['Close'].rolling(window=20).std()
        df['BB_lower'] = df['MA_20'] - 2 * df['Close'].rolling(window=20).std()
        
        # ADX
        df['ADX'] = (df['High'] - df['Low']).rolling(window=14).mean()
        
        return df
    
    @staticmethod
    def train_prediction_model(df):
        """Train RandomForest model for bounce prediction"""
        df['Next_Close'] = df['Close'].shift(-1)
        df['Bounce'] = (df['Next_Close'] > df['Support_Zone']).astype(int)
        
        features = df[['RSI', 'EMA_14', 'EMA_50', 'MACD', 'Support_Zone', 
                      'Resistance_Zone', 'BB_upper', 'BB_lower', 'ADX', 
                      'Close', 'Volume']].copy()
        target = df['Bounce']
        
        # Remove NaN rows
        valid_idx = features.notna().all(axis=1) & target.notna()
        features = features[valid_idx]
        target = target[valid_idx]
        
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)
        
        X_train, X_test, y_train, y_test = train_test_split(
            features_scaled, target, test_size=0.2, shuffle=False
        )
        
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(X_train, y_train)
        
        y_pred = rf.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred) * 100
        importances = rf.feature_importances_
        cm = confusion_matrix(y_test, y_pred)
        
        return {
            'accuracy': accuracy,
            'feature_importance': dict(zip(features.columns, importances)),
            'confusion_matrix': cm.tolist()
        }
    
    @staticmethod
    def get_technical_analysis(ticker, start_date=None, end_date=None):
        """Main function to get all technical analysis data"""
        if not end_date:
            end_date = datetime.today()
        if not start_date:
            start_date = end_date - timedelta(days=365)
        
        # Download data
        df = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True)
        
        if df.empty:
            raise ValueError("No data available for the given ticker and date range")
        
        # Handle MultiIndex columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [col[0] for col in df.columns]
        
        # Ensure numeric data
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            df[col] = pd.to_numeric(df[col], errors='coerce').ffill().bfill()
        
        df.index = pd.to_datetime(df.index)
        
        # Compute indicators
        df = TechnicalAnalysisService.compute_technical_indicators(df)
        df = df.dropna()
        
        if df.empty:
            raise ValueError("Not enough data after computing indicators")
        
        # Train model
        model_results = TechnicalAnalysisService.train_prediction_model(df.copy())
        
        # Get latest values
        latest = df.iloc[-1]
        
        # Prepare chart data (last 100 points for performance)
        chart_df = df.tail(100).copy()
        
        # Convert to JSON-friendly format
        price_data = {
            'dates': chart_df.index.strftime('%Y-%m-%d').tolist(),
            'open': chart_df['Open'].tolist(),
            'high': chart_df['High'].tolist(),
            'low': chart_df['Low'].tolist(),
            'close': chart_df['Close'].tolist(),
            'volume': chart_df['Volume'].tolist(),
            'support': chart_df['Support_Zone'].tolist(),
            'resistance': chart_df['Resistance_Zone'].tolist(),
            'ema14': chart_df['EMA_14'].tolist(),
            'ema50': chart_df['EMA_50'].tolist(),
            'bb_upper': chart_df['BB_upper'].tolist(),
            'bb_lower': chart_df['BB_lower'].tolist(),
        }
        
        rsi_data = {
            'dates': chart_df.index.strftime('%Y-%m-%d').tolist(),
            'values': chart_df['RSI'].tolist()
        }
        
        macd_data = {
            'dates': chart_df.index.strftime('%Y-%m-%d').tolist(),
            'macd': chart_df['MACD'].tolist(),
            'signal': chart_df['MACD_Signal'].tolist(),
            'histogram': chart_df['MACD_Hist'].tolist()
        }
        
        adx_data = {
            'dates': chart_df.index.strftime('%Y-%m-%d').tolist(),
            'values': chart_df['ADX'].tolist()
        }
        
        # Calculate metrics
        last_close = float(latest['Close'])
        last_support = float(latest['Support_Zone'])
        last_resistance = float(latest['Resistance_Zone'])
        diff_support = abs(last_close - last_support) / last_support * 100 if last_support != 0 else 0
        diff_resistance = abs(last_resistance - last_close) / last_resistance * 100 if last_resistance != 0 else 0
        
        # Get top features
        sorted_features = sorted(
            model_results['feature_importance'].items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        top_features = [f[0] for f in sorted_features[:3]]
        
        # Generate recommendation
        recommendation = TechnicalAnalysisService._generate_recommendation(latest)
        
        return {
            'ticker': ticker,
            'period': f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
            'accuracy': model_results['accuracy'],
            'rsi_value': float(latest['RSI']),
            'ema14': float(latest['EMA_14']),
            'ema50': float(latest['EMA_50']),
            'macd': float(latest['MACD']),
            'bb_upper': float(latest['BB_upper']),
            'bb_lower': float(latest['BB_lower']),
            'adx_value': float(latest['ADX']),
            'last_support': last_support,
            'last_resistance': last_resistance,
            'diff_support': diff_support,
            'diff_resistance': diff_resistance,
            'model_accuracy': model_results['accuracy'],
            'key_indicators': ', '.join(top_features),
            'recommendation': recommendation,
            'price_data': price_data,
            'rsi_data': rsi_data,
            'macd_data': macd_data,
            'adx_data': adx_data,
            'feature_importance': model_results['feature_importance'],
            'confusion_matrix': model_results['confusion_matrix']
        }
    
    @staticmethod
    def _generate_recommendation(latest):
        """Generate trading recommendation based on indicators"""
        rsi = latest['RSI']
        macd = latest['MACD']
        close = latest['Close']
        bb_upper = latest['BB_upper']
        bb_lower = latest['BB_lower']
        
        signals = []
        
        if rsi > 70:
            signals.append("Overbought (RSI > 70)")
        elif rsi < 30:
            signals.append("Oversold (RSI < 30)")
        
        if macd > 0:
            signals.append("Bullish MACD")
        else:
            signals.append("Bearish MACD")
        
        if close > bb_upper:
            signals.append("Price above upper Bollinger Band")
        elif close < bb_lower:
            signals.append("Price below lower Bollinger Band")
        
        return ". ".join(signals)

if __name__ == "__main__":
    # Example usage
    analysis = TechnicalAnalysisService.get_technical_analysis("AAPL")
    print(analysis)