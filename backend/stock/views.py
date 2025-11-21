from datetime import datetime, timedelta
from hmac import new
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache
from rest_framework import permissions
import yfinance as yf
from .serializers import (
    TechnicalAnalysisSerializer,
    FinancialAnalysisSerializer,
    ValuationSerializer,
    StockQuerySerializer,
)
from .services.technical_analysis import TechnicalAnalysisService
from .services.financial_analysis import FinancialAnalysisService
from .services.valuation import ValuationService
from .agents.technical_agent import TechnicalAnalysisAgent
from .services.market_news import MarketNewsService
from .services.market_data import MarketDataService
from .agents.institutional_agents import MasterInstitutionalAggregator
from .agents.debate_agent import DebateAgent
from .agents.master_agent import MasterAgent
from .agents.data_fetcher import fetch_data
import numpy as np


class TechnicalAnalysisView(APIView):
    """
    GET /api/stocks/<ticker>/technical/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        # Validate query params
        query_serializer = StockQuerySerializer(data=request.query_params)
        if not query_serializer.is_valid():
            return Response(query_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        start_date = query_serializer.validated_data.get("start_date")
        end_date = query_serializer.validated_data.get("end_date")

        # Cache key
        cache_key = f"technical_{ticker}_{start_date}_{end_date}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        try:
            data = TechnicalAnalysisService.get_technical_analysis(
                ticker, start_date, end_date
            )

            serializer = TechnicalAnalysisSerializer(data=data)
            if serializer.is_valid():
                # Cache for 5 minutes
                cache.set(cache_key, serializer.data, 300)
                return Response(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class FinancialAnalysisView(APIView):
    """
    GET /api/stocks/<ticker>/financial/
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        cache_key = f"financial_{ticker}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        try:
            data = FinancialAnalysisService.get_financial_analysis(ticker)

            serializer = FinancialAnalysisSerializer(data=data)
            if serializer.is_valid():
                # Cache for 1 hour
                cache.set(cache_key, serializer.data, 3600)
                return Response(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class ValuationView(APIView):
    """
    GET /api/stocks/<ticker>/valuation/
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        cache_key = f"valuation_{ticker}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        try:
            data = ValuationService.get_valuation_analysis(ticker)

            serializer = ValuationSerializer(data=data)
            if serializer.is_valid():
                # Cache for 1 hour
                cache.set(cache_key, serializer.data, 3600)
                return Response(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


# ---------- STOCK SUGGESTIONS ----------
class StockSuggestAPIView(APIView):
    """
    Suggest stocks by partial ticker or company name (via yfinance)
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request, *args, **kwargs):
        query = request.query_params.get("query", "").strip()
        if not query:
            return Response(
                {"error": "Query parameter 'query' is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            all = yf.Lookup(query).get_all(count=5)
            results = all['shortName'].to_dict()
            return Response({"results": results})
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )




# trading/views/institutional_analysis.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
import logging

from .agents.data_fetcher import fetch_data
from .agents.institutional_agents import (
    FFIMomentumAgent,
    ExecutionBreakdownDetector,
    VolumePatternRecognition,
    IFICalculator,
    AccumulationDetector,
    LiquidityDetector,
    SmartMoneyTracker,
    BlockOrderTracker,
    BreakoutDetector,
    MasterInstitutionalAggregator,
)

logger = logging.getLogger(__name__)

# views.py
from datetime import datetime, timedelta
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import logging, json
import pandas as pd
from .agents.institutional_agents import (
    FFIMomentumAgent,
    ExecutionBreakdownDetector,
    VolumePatternRecognition,
    IFICalculator,
    AccumulationDetector,
    LiquidityDetector,
    SmartMoneyTracker,
    BlockOrderTracker,
    BreakoutDetector,
    MasterInstitutionalAggregator
)

logger = logging.getLogger(__name__)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
import traceback
import logging

logger = logging.getLogger(__name__)

from .agents.institutional_agents import MasterInstitutionalAggregator

# views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from django.utils import timezone
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import logging

from .agents.institutional_agents import MasterInstitutionalAggregator, AgentSignal, AggregatedSignal

logger = logging.getLogger(__name__)


# class InstitutionalAnalysisAPIView(APIView):
#     """
#     GET or POST:
#     Path: /<ticker>/agent/institutional/
#     Accepts query params or JSON body:
#       - start (YYYY-MM-DD), end (YYYY-MM-DD)  OR  days (int)
#       - fii_today (numeric), fii_avg (numeric)
#       - holdings_prev (float percentage), holdings_curr (float percentage)
#     Returns:
#       - master_signal
#       - agent_signals (per-agent)
#       - data_metrics (the intermediate numbers used to compute agent decisions)
#       - debug (optional)
#     """
#     permission_classes = [IsAuthenticated]

#     def _parse_inputs(self, request):
#         # Accept body JSON or query params
#         data = request.data if request.method == "POST" and request.data else request.query_params

#         # Dates
#         start = data.get('start', None)
#         end = data.get('end', None)
#         days = data.get('days', None)

#         if start and end:
#             try:
#                 start_dt = pd.to_datetime(start)
#                 end_dt = pd.to_datetime(end)
#             except Exception:
#                 start_dt = timezone.now() - timedelta(days=180)
#                 end_dt = timezone.now()
#         else:
#             try:
#                 days = int(days) if days is not None else 30  # default to 30 to match your Streamlit example
#             except Exception:
#                 days = 30
#             end_dt = timezone.now()
#             start_dt = end_dt - timedelta(days=days)

#         # FII & holdings
#         try:
#             fii_today = float(data.get('fii_today', data.get('fiiToday', 500)))
#         except Exception:
#             fii_today = 500.0
#         try:
#             fii_avg = float(data.get('fii_avg', data.get('fiiAvg', 200)))
#         except Exception:
#             fii_avg = 200.0

#         try:
#             holdings_prev = float(data.get('holdings_prev', 5.0))
#             holdings_curr = float(data.get('holdings_curr', 7.0))
#         except Exception:
#             holdings_prev, holdings_curr = 5.0, 7.0

#         return start_dt, end_dt, fii_today, fii_avg, holdings_prev, holdings_curr

#     def get(self, request, ticker, *args, **kwargs):
#         return self._handle_request(request, ticker)

#     def post(self, request, ticker, *args, **kwargs):
#         return self._handle_request(request, ticker)

#     def _handle_request(self, request, ticker):
#         start_dt, end_dt, fii_today, fii_avg, holdings_prev, holdings_curr = self._parse_inputs(request)

#         # Fetch market data using your fetch_and_enhance function
#         try:
#             df = fetch_and_enhance(ticker, start_dt, end_dt)
#         except Exception as e:
#             logger.exception("fetch_and_enhance failed")
#             return Response({
#                 'error': 'failed_fetch',
#                 'message': str(e)
#             }, status=500)

#         if df is None or df.empty:
#             return Response({
#                 'error': 'no_data',
#                 'message': f'No market data for {ticker} between {start_dt.date()} and {end_dt.date()}'
#             }, status=404)

#         # ensure columns exist
#         for col in ['Close', 'Volume']:
#             if col not in df.columns:
#                 return Response({'error': 'bad_data', 'message': f'Missing column {col} in price data'}, status=500)

#         price = df['Close']
#         vol = df['Volume']

#         # Compute the same intermediate metrics your Streamlit UI uses (so JSON mirrors that)
#         try:
#             current_price = float(price.iloc[-1])
#             ma_20 = float(price.tail(20).mean()) if len(price) >= 20 else float(price.mean())
#             vol_30 = float(vol.tail(30).mean()) if len(vol) >= 30 else float(vol.mean())
#             vol_recent = float(vol.tail(5).mean()) if len(vol) >= 5 else float(vol.mean())
#             vol_change_pct = ((vol_30 - vol.head(30).mean()) / vol.head(30).mean() * 100) if len(vol) >= 60 else ((vol_recent - vol_30) / vol_30 * 100 if vol_30>0 else 0)
#             vol_ratio = vol.iloc[-1] / vol_30 if vol_30 > 0 else 1.0
#             price_change_5 = ((price.iloc[-1] / price.iloc[-5]) - 1) * 100 if len(price) >= 5 else 0.0
#             support_30 = float(price.tail(30).min()) if len(price) >= 30 else float(price.min())
#             resistance_30 = float(price.tail(30).max()) if len(price) >= 30 else float(price.max())
#             distance_to_support_pct = ((current_price - support_30) / current_price) * 100 if current_price != 0 else 0.0
#             distance_to_resistance_pct = ((resistance_30 - current_price) / current_price) * 100 if current_price != 0 else 0.0
#         except Exception as e:
#             logger.exception("metric computation failed")
#             return Response({'error': 'metric_error', 'detail': str(e)}, status=500)

#         # Build fii_data and holdings_data exactly as Streamlit passed
#         fii_data = {'today': fii_today, '30_day_avg': fii_avg}
#         holdings_data = {'previous': holdings_prev, 'current': holdings_curr}

#         # Run aggregator (which will internally run the agents)
#         try:
#             agg = MasterInstitutionalAggregator()
#             master_result = agg.aggregate(
#                 fii_data=fii_data,
#                 order_data=[],  # no real order data in API demo
#                 price_data=price,
#                 volume_data=vol
#             )
#         except Exception as e:
#             logger.exception("aggregation failed")
#             return Response({'error': 'aggregation_error', 'detail': str(e)}, status=500)

#         # Convert agent signals & master into serializable dicts
#         def agent_to_dict(sig: AgentSignal):
#             if sig is None:
#                 return None
#             return {
#                 'agent_name': sig.agent_name,
#                 'action': sig.action,
#                 'score': float(sig.score),
#                 'confidence': float(sig.confidence),
#                 'reason': sig.reason,
#                 'details': sig.details if isinstance(sig.details, dict) else {},
#                 'timestamp': sig.timestamp.isoformat()
#             }

#         # master_result is AggregatedSignal
#         master_dict = {
#             'recommendation': master_result.recommendation,
#             'final_score': float(master_result.final_score),
#             'confidence': float(master_result.confidence),
#             'reasoning': master_result.reasoning,
#             'agent_votes': {k: float(v) for k, v in master_result.agent_votes.items()},
#             'timestamp': master_result.timestamp.isoformat()
#         }

#         agent_breakdown = {}
#         for name, sig in (master_result.agent_breakdown or {}).items():
#             agent_breakdown[name] = agent_to_dict(sig)

#         # Build the response structure matching your Streamlit outputs
#         response = {
#             'ticker': ticker,
#             'date_range': {'start': str(start_dt.date()), 'end': str(end_dt.date())},
#             'inputs': {
#                 'fii_today': fii_today,
#                 'fii_30_day_avg': fii_avg,
#                 'holdings_prev': holdings_prev,
#                 'holdings_curr': holdings_curr
#             },
#             'data_metrics': {
#                 'current_price': current_price,
#                 '20d_ma': ma_20,
#                 'avg_vol_30': vol_30,
#                 'recent_vol_5': vol_recent,
#                 'vol_change_pct_estimate': round(vol_change_pct, 2),
#                 'vol_ratio_last_vs_30': round(vol_ratio, 3),
#                 'price_change_5d_pct': round(price_change_5, 3),
#                 'support_30': support_30,
#                 'resistance_30': resistance_30,
#                 'dist_to_support_pct': round(distance_to_support_pct, 2),
#                 'dist_to_resistance_pct': round(distance_to_resistance_pct, 2)
#             },
#             'master_signal': master_dict,
#             'agent_signals': agent_breakdown,
#             # include the raw aggregator object for debug (not too large)
#             'debug': {
#                 'df_rows': len(df),
#                 'sample_close_tail': list(map(float, price.tail(5).values)),
#                 'sample_vol_tail': list(map(int, vol.tail(5).values))
#             }
#         }

#         return Response(response, status=200)


class DebateView(APIView):
    """GET /api/stocks/<ticker>/debate/"""

    def get(self, request, ticker):
        try:
            end = datetime.now()
            start = end - timedelta(days=180)
            df = fetch_data(ticker, start, end)

            # Core agents
            technical_agent = TechnicalAnalysisAgent()
            risk_agent = RiskManagementAgent()

            technical = technical_agent.analyze(ticker)
            risk = risk_agent.evaluate(
                ticker, df, df["Close"].iloc[-1], technical_confidence=60
            )

            debate_agent = DebateAgent()
            result = debate_agent.debate(
                ticker=ticker,
                technical_result=technical.__dict__,
                risk_metrics=risk,
                price_data=df,
                sentiment_score=50,
            )

            return Response(result, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class FullStockDecisionView(APIView):
    """GET /api/stocks/<ticker>/decision/ - Full pipeline"""

    def get(self, request, ticker):
        try:
            end = datetime.now()
            start = end - timedelta(days=180)
            df = fetch_data(ticker, start, end)

            # --- Technical Analysis ---
            technical_agent = TechnicalAnalysisAgent()
            technical = technical_agent.analyze(ticker)

            # --- Risk Management ---
            risk_agent = RiskManagementAgent()
            risk = risk_agent.evaluate(
                ticker,
                df,
                current_price=df["Close"].iloc[-1],
                technical_confidence=60,
            )

            # --- Institutional Consensus ---
            institutional_agent = MasterInstitutionalAggregator()
            institutional = institutional_agent.aggregate(
                price_data=df["Close"],
                volume_data=df["Volume"],
            )

            # --- Debate Simulation ---
            debate_agent = DebateAgent()
            debate = debate_agent.debate(
                ticker=ticker,
                technical_result=technical.__dict__,
                risk_metrics=risk,
                price_data=df,
                sentiment_score=50,
            )

            # --- Master Agent Final Decision ---
            master_agent = MasterAgent()
            master_decision = master_agent.synthesize(
                ticker=ticker,
                technical_result=technical.__dict__,
                sentiment_result={
                    "action": institutional.recommendation,
                    "confidence": institutional.confidence,
                },
                risk_metrics=risk,
                portfolio_metrics={"allocation_pct": 5, "quantity": 10},
                current_price=df["Close"].iloc[-1],
            )

            return Response(
                {
                    "ticker": ticker,
                    "technical": technical.__dict__,
                    "risk": risk,
                    "institutional": {
                        "recommendation": institutional.recommendation,
                        "confidence": institutional.confidence,
                        "final_score": institutional.final_score,
                        "reasoning": institutional.reasoning,
                    },
                    "debate": debate,
                    "master_decision": master_decision,
                },
                status=status.HTTP_200_OK,
            )

        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class MarketNewsView(APIView):
    """
    GET /api/stocks/<ticker>/market-news/
    Fetch latest market news for a specific ticker.
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        try:
            data = MarketNewsService.get_market_news(ticker)
            return Response(data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class MarketDataView(APIView):
    """
    GET /api/stocks/<ticker>/market-data/
    Fetch OHLC chart data for the past month.
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(period="1mo", interval="1d")

            if data.empty:
                return Response(
                    {"error": "No data found for this ticker"},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # ✅ Replace NaN with None for JSON serialization
            data = data.replace([np.nan, np.inf, -np.inf], None)

            response_data = {
                "ticker": ticker,
                "data": data.reset_index().to_dict(orient="records"),
            }
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    """
    GET /api/stocks/<ticker>/market-data/?period=1mo&interval=1d
    Fetch historical market data for charts and analytics.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        period = request.query_params.get("period", "1mo")
        interval = request.query_params.get("interval", "1d")

        try:
            data = MarketDataService.get_market_data(ticker, period, interval)
            return Response(data, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"error": f"An error occurred: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
from typing import Dict, Any
import logging

# Import all agents (assuming they're in your agents module)
from .agents.technical_agent import TechnicalAnalysisAgent
from .agents.sentiment_agent import SentimentAnalysisAgent
from .agents.risk_agent import RiskManagementAgent
from .agents.portfolio_agent import PortfolioManagerAgent
from .agents.master_agent import MasterAgent
from .agents.debate_agent import DebateAgent
from .agents.data_collection_agent import DataCollectionAgent
from .agents.news_fetcher import NewsFetcher

logger = logging.getLogger(__name__)




class MultiAgentAnalysisAPIView(APIView):
    """
    Django API endpoint for complete multi-agent stock analysis.
    Returns all agent-level details as structured JSON.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, ticker):
        try:
            days = int(request.GET.get("days", 180))
            start_date = datetime.now() - timedelta(days=days)
            end_date = datetime.now()

            # === Initialize all agents ===
            technical_agent = TechnicalAnalysisAgent()
            sentiment_agent = SentimentAnalysisAgent()
            risk_agent = RiskManagementAgent()
            portfolio_agent = PortfolioManagerAgent()
            master_agent = MasterAgent()
            debate_agent = DebateAgent()
            data_collection_agent = DataCollectionAgent()
            news_fetcher = NewsFetcher()

            # === Step 1: Collect Data ===
            collection = data_collection_agent.collect(
                ticker=ticker,
                start_date=start_date,
                end_date=end_date,
                include_news=True,
                include_fundamentals=True
            )
            tech_data = collection.get("technical_data", {})
            price_df = tech_data.get("dataframe")
            latest_close = tech_data.get("latest_close", 0)
            news_data = collection.get("news_data", [])

            # === Step 2: Technical Analysis ===
            tech_result = technical_agent.analyze(ticker, start_date, end_date)
            tech_dict = tech_result.dict() if hasattr(tech_result, "dict") else dict(tech_result)

            # Extract indicators (RSI, MACD, Bollinger, etc.)
            technical_details = {
                "rsi": tech_dict.get("rsi"),
                "macd": tech_dict.get("macd"),
                "bollinger": tech_dict.get("bollinger_bands"),
                "moving_averages": tech_dict.get("moving_averages"),
                "recommendation": tech_dict.get("recommendation"),
                "confidence": tech_dict.get("overall_confidence", 0),
            }

            # === Step 3: Sentiment Analysis ===
            if not news_data:
                news_data = news_fetcher.get_stock_news(ticker, ticker, max_results=10)
            sentiment_result = sentiment_agent.analyze(ticker=ticker, news_data=news_data)
            sentiment_details = {
                "overall_sentiment": sentiment_result.get("overall_sentiment"),
                "overall_confidence": sentiment_result.get("overall_confidence"),
                "news_headlines": [n.get("title") for n in news_data[:5]],
                "article_summary": sentiment_result.get("summary", []),
            }

            # === Step 4: Risk Management ===
            risk_result = risk_agent.evaluate(
                ticker=ticker,
                df=price_df,
                current_price=latest_close,
                technical_confidence=tech_dict.get("overall_confidence", 50),
                sentiment_confidence=sentiment_result.get("overall_confidence", 50),
            )
            risk_dict = risk_result.dict() if hasattr(risk_result, "dict") else dict(risk_result)
            risk_details = {
                "volatility": risk_dict.get("volatility"),
                "risk_level": risk_dict.get("risk_level"),
                "sharpe_ratio": risk_dict.get("sharpe_ratio"),
                "stop_loss_pct": risk_dict.get("stop_loss_pct"),
                "take_profit_pct": risk_dict.get("take_profit_pct"),
                "support": risk_dict.get("support"),
                "resistance": risk_dict.get("resistance"),
                "position_size": risk_dict.get("position_size"),
            }

            # === Step 5: Portfolio Decision ===
            portfolio_action, portfolio_qty, portfolio_meta = portfolio_agent.decide(
                ticker=ticker,
                current_price=latest_close,
                technical_signal={"recommendation": tech_dict.get("recommendation", ""), "action": tech_dict.get("action", "HOLD")},
                sentiment_signal=sentiment_result,
                risk_metrics=risk_dict,
            )
            portfolio_details = {
                "action": portfolio_action,
                "quantity": portfolio_qty,
                "expected_value": round(portfolio_qty * latest_close, 2),
                "meta": portfolio_meta,
            }

            # === Step 6: Master Agent ===
            master_decision = master_agent.synthesize(
                ticker=ticker,
                technical_result=tech_dict,
                sentiment_result=sentiment_result,
                risk_metrics=risk_dict,
                portfolio_metrics=portfolio_details,
                current_price=latest_close,
            )
            master_dict = master_decision.dict() if hasattr(master_decision, "dict") else dict(master_decision)
            master_details = {
                "final_action": master_dict.get("action", "HOLD"),
                "confidence": master_dict.get("confidence", 0),
                "reasoning": master_dict.get("reasoning", "No reasoning provided"),
            }

            # === Step 7: Debate Agent ===
            debate_result = debate_agent.debate(
                ticker=ticker,
                technical_result=tech_dict,
                risk_metrics=risk_dict,
                price_data=price_df,
                sentiment_score=sentiment_result.get("overall_confidence", 50),
            )
            debate_dict = debate_result.dict() if hasattr(debate_result, "dict") else dict(debate_result)
            debate_details = {
                "bull_case": debate_dict.get("bull_case", {}).get("arguments", []),
                "bear_case": debate_dict.get("bear_case", {}).get("arguments", []),
                "consensus": debate_dict.get("final_consensus", "Neutral"),
            }

            # === Final API Response ===
            response_data = {
                "ticker": ticker,
                "current_price": latest_close,
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
                "agents_output": {
                    "technical_agent": technical_details,
                    "sentiment_agent": sentiment_details,
                    "risk_agent": risk_details,
                    "portfolio_agent": portfolio_details,
                    "master_agent": master_details,
                    "debate_agent": debate_details,
                },
                "timestamp": datetime.now().isoformat(),
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# views.py
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from datetime import datetime, timedelta
# from .agents.new_institutional_agents import MasterInstitutionalAggregator
# from .agents.utils import fetch_and_enhance
# import json


# class InstitutionalAnalysisView(APIView):
#     def get(self, request, ticker):
#         try:
#             fii_today = float(request.GET.get("fii_today", 500))
#             fii_avg = float(request.GET.get("fii_avg", 200))
#             holdings_prev = float(request.GET.get("holdings_prev", 5.0))
#             holdings_curr = float(request.GET.get("holdings_curr", 7.0))

#             fii_data = {
#                 "today": fii_today,
#                 "30_day_avg": fii_avg
#             }

#             start_date = datetime.now() - timedelta(days=180)
#             end_date = datetime.now()

#             # Fetch price & volume data
#             df = fetch_and_enhance(ticker, start_date, end_date)
#             price_data = df['Close']
#             volume_data = df['Volume']
#             order_data = []
#             block_deals = []

#             # Run all institutional agents
#             aggregator = MasterInstitutionalAggregator()
#             result = aggregator.aggregate(
#                 fii_data=fii_data,
#                 order_data=order_data,
#                 price_data=price_data,
#                 volume_data=volume_data
#             )

#             # Collect structured output
#             analysis_json = {
#                 "ticker": ticker,
#                 "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
#                 "agents": [],
#                 "summary": {
#                     "final_score": round(float(result.final_score), 2),
#                     "recommendation": result.recommendation,
#                     "confidence": round(float(result.confidence), 2),
#                     "reasoning": result.reasoning,
#                 },
#             }

#             # Add each agent’s result
#             for i, (agent_key, signal) in enumerate(result.agent_breakdown.items(), start=1):
#                 analysis_json["agents"].append({
#                     "index": i,
#                     "agent_name": getattr(signal, "agent_name", agent_key).upper(),
#                     "vote": signal.action,
#                     "score": round(float(signal.score), 2),
#                     "confidence": round(float(signal.confidence), 2),
#                     "reason": getattr(signal, "reason", ""),
#                     "details": getattr(signal, "details", {}) or {}
#                 })

#             # Count sentiment
#             bullish = sum(1 for a in analysis_json["agents"] if "BUY" in a["vote"].upper())
#             bearish = sum(1 for a in analysis_json["agents"] if "SELL" in a["vote"].upper())
#             neutral = sum(1 for a in analysis_json["agents"] if "HOLD" in a["vote"].upper())

#             analysis_json["summary"].update({
#                 "bullish_agents": bullish,
#                 "bearish_agents": bearish,
#                 "neutral_agents": neutral,
#                 "sentiment": (
#                     "Bullish" if bullish > bearish else
#                     "Bearish" if bearish > bullish else
#                     "Neutral"
#                 )
#             })

#             return Response(analysis_json, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"error": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# views/institutional_agents_view.py

from django.http import JsonResponse, HttpRequest
from django.views import View
import pandas as pd
import logging
from typing import Dict, Any

# Import institutional logic
from .agents.institutional_agents import MasterInstitutionalAggregator
from .agents.data_fetcher import fetch_data, fetch_fii_data, fetch_block_deals

logger = logging.getLogger(__name__)


class InstitutionalAgentsView(View):
    """
    Runs the 9 Institutional Agents and returns:
      Each agent’s action, score, confidence, reason, and details
      The final aggregated recommendation
    Example URL:
        /RELIANCE.NS/agent/institutional/?start=2025-01-01&end=2025-11-19
    """

    def get(self, request: HttpRequest, ticker: str):
        start_raw = request.GET.get("start")
        end_raw = request.GET.get("end")

        # --- Parse date safely ---
        def parse_date(date_str):
            try:
                return pd.to_datetime(date_str)
            except Exception:
                return None

        start = parse_date(start_raw) or pd.to_datetime("today") - pd.Timedelta(days=180)
        end = parse_date(end_raw) or pd.to_datetime("today")

        try:
            # 1️⃣ Fetch OHLCV data
            df = fetch_data(ticker, start, end)
            if df is None or df.empty:
                return JsonResponse({"error": f"No data found for {ticker}"}, status=404)

            price_data = df["Close"]
            volume_data = df["Volume"]

            # 2️⃣ Dummy order data (you can replace with real later)
            order_data = [
                {"direction": "BUY" if i % 2 == 0 else "SELL", "quantity": 50000 + i * 200}
                for i in range(40)
            ]

            # 3️⃣ Fetch mock FII & block data
            fii_data = fetch_fii_data()
            block_data = fetch_block_deals()

            # 4️⃣ Run institutional aggregator
            aggregator = MasterInstitutionalAggregator()
            agg_result = aggregator.aggregate(
                fii_data=fii_data,
                order_data=order_data,
                price_data=price_data,
                volume_data=volume_data,
            )

            # 5️⃣ Extract individual agent outputs
            agents_output = {}
            for agent_name, signal in agg_result.agent_breakdown.items():
                agents_output[agent_name] = {
                    "action": signal.action,
                    "score": round(signal.score, 2),
                    "confidence": round(signal.confidence, 2),
                    "reason": signal.reason,
                    "details": signal.details,
                    "timestamp": signal.timestamp.isoformat(),
                }

            # 6️⃣ Final response
            payload: Dict[str, Any] = {
                "ticker": ticker,
                "timestamp": agg_result.timestamp.isoformat(),
                "final_recommendation": {
                    "score": round(agg_result.final_score, 2),
                    "recommendation": agg_result.recommendation,
                    "confidence": round(agg_result.confidence, 2),
                    "reasoning": agg_result.reasoning,
                },
                "agents": agents_output,  # 👈 all 9 agents data here
            }

            return JsonResponse(payload, status=200, safe=False)

        except Exception as e:
            logger.exception("Error during institutional agent analysis")
            return JsonResponse({"error": str(e)}, status=500)
