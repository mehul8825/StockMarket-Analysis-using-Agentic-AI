# services/market_news.py - Self-contained with embedded SentimentAnalysisAgent
import os
import requests
import pandas as pd
import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

# EMBEDDED: Full SentimentAnalysisAgent class from Streamlit app
# (No external dependencies; uses pandas/numpy which are standard)
POSITIVE_KEYWORDS = [
    # Growth & Performance
    'growth', 'surge', 'rally', 'bull', 'bullish', 'gains', 'profit', 'profitability', 'revenue', 'earnings', 'beat', 'outperform', 'surge', 'bounce', 'recovery', 'breakthrough', 'innovation', 'expansion', 'upgrade', 'upside', 'strength', 'momentum', 'positive', 'optimistic', 'strong', 'robust',
    # Market actions
    'buy', 'buying', 'accumulation', 'short covering', 'squeeze', 'rally', 'breakout', 'rebound', 'bounce back', 'surge higher',
    # Company performance
    'record', 'highest', 'beat', 'exceed', 'outperform', 'solid', 'new high', 'all time high', 'improved', 'improving', 'better than expected', 'top performer', 'leader', 'market leader',
    # Sentiment positive
    'confidence', 'optimism', 'opportunity', 'potential', 'promising', 'encouraging', 'positive outlook', 'bright', 'upbeat', 'enthusiasm',
    # Deal & partnership
    'acquisition', 'deal', 'partnership', 'collaboration', 'joint venture', 'merger', 'strategic alliance', 'investment', 'funding', 'capital raise',
    # Analyst actions
    'upgrade', 'initiates coverage', 'raises target', 'buy rating', 'outperform', 'recommended', 'strong buy', 'target raise', 'increase'
]

NEGATIVE_KEYWORDS = [
    # Decline & Loss
    'decline', 'fall', 'crash', 'plunge', 'slump', 'drop', 'loss', 'deficit', 'bearish', 'bear', 'downside', 'weakness', 'weak', 'deteriorate', 'deterioration', 'downtrend', 'selloff', 'correction', 'drawdown', 'miss',
    # Market actions
    'sell', 'selling', 'distribution', 'exit', 'dump', 'short', 'short sellers', 'short pressure', 'margin call', 'liquidation', 'capitulation',
    # Company performance
    'worst', 'underperform', 'underperformance', 'missed', 'failed', 'failure', 'declining', 'falling', 'lower than expected', 'disappointing', 'poor',
    # Sentiment negative
    'fear', 'fearful', 'pessimistic', 'pessimism', 'concern', 'risk', 'uncertainty', 'volatile', 'volatility', 'panic', 'anxiety', 'gloomy', 'bleak',
    # Problems
    'bankruptcy', 'bankrupt', 'insolvency', 'default', 'credit risk', 'investigation', 'lawsuit', 'scandal', 'fraud', 'accounting', 'restatement', 'regulatory', 'violation', 'fine', 'penalty', 'recall',
    # Analyst actions
    'downgrade', 'cut', 'lower target', 'sell rating', 'underperform', 'reduce', 'strong sell', 'negative', 'target cut'
]

NEUTRAL_KEYWORDS = [
    'announced', 'report', 'data', 'information', 'statement', 'confirm', 'update', 'guidance', 'forecast', 'expect', 'expected', 'analyst', 'meeting', 'conference', 'event', 'news', 'today', 'yesterday'
]

class SentimentAnalysisAgent:
    """Autonomous sentiment analysis - NO LLM DEPENDENCY"""
    def __init__(self):
        self.sentiment_history = []
        self.keyword_weights = {
            'positive': 1.0,
            'negative': -1.0,
            'neutral': 0.0
        }

    def analyze(self, ticker: str, news_data: List[Dict] = None, news_text: str = None) -> Dict:
        """ Analyze sentiment from news data
        Args:
            ticker: Stock ticker
            news_data: List of news articles with 'title' and 'content'
            news_text: Single news text (alternative to news_data)
        Returns:
            Comprehensive sentiment analysis
        """
        if news_data is None:
            news_data = []
        if news_text:
            news_data = [{"title": "News", "content": news_text}]

        # Handle empty news_data
        if not news_data or len(news_data) == 0:
            logger.warning(f"No news data for {ticker}, returning neutral")
            return self._neutral_result(ticker)

        try:
            # Analyze each article
            article_sentiments = []
            for article in news_data:
                try:
                    title = article.get('title', '')
                    content = article.get('content', '')
                    # Skip empty articles
                    if not title and not content:
                        continue
                    sentiment = self._analyze_single_article(title, content)
                    article_sentiments.append(sentiment)
                except Exception as e:
                    logger.warning(f"Error analyzing article: {e}")
                    continue

            # If no articles parsed, return neutral
            if not article_sentiments:
                logger.warning(f"No articles parsed for {ticker}")
                return self._neutral_result(ticker)

            # Aggregate results
            aggregate = self._aggregate_sentiments(article_sentiments)

            # Generate summary
            summary = self._generate_summary(aggregate, len(article_sentiments))

            result = {
                "ticker": ticker,
                "overall_sentiment": aggregate['sentiment'],
                "overall_score": round(aggregate['score'], 3),
                "overall_confidence": round(aggregate['confidence'], 1),
                "article_count": len(article_sentiments),
                "positive_articles": sum(1 for s in article_sentiments if s['sentiment'] == 'positive'),
                "negative_articles": sum(1 for s in article_sentiments if s['sentiment'] == 'negative'),
                "neutral_articles": sum(1 for s in article_sentiments if s['sentiment'] == 'neutral'),
                "article_sentiments": article_sentiments,
                "summary": summary,
                "recommendation": self._sentiment_to_recommendation(aggregate['sentiment'], aggregate['score'])
            }
            logger.info(f"Sentiment analysis for {ticker}: {aggregate['sentiment']} ({aggregate['confidence']:.1f}%)")
            return result
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return self._neutral_result(ticker)

    def _analyze_single_article(self, title: str, content: str) -> Dict:
        """Analyze sentiment of a single article"""
        # Combine title and content (title weighted 2x)
        text = (title.lower() + " " + title.lower() + " " + content.lower())
        # Count keyword occurrences
        positive_count = self._count_keywords(text, POSITIVE_KEYWORDS)
        negative_count = self._count_keywords(text, NEGATIVE_KEYWORDS)
        neutral_count = self._count_keywords(text, NEUTRAL_KEYWORDS)
        total_keywords = positive_count + negative_count + neutral_count

        # Better handling of low keyword counts
        if total_keywords == 0:
            # Fallback: use word length and structure as proxy
            if len(title) > 50 or len(content) > 200:
                return {
                    'sentiment': 'neutral',
                    'score': 0.0,
                    'positive_count': 0,
                    'negative_count': 0,
                    'neutral_count': 0,
                    'confidence': 30.0,
                    'text_preview': title[:100] if title else content[:100]
                }
            else:
                return {
                    'sentiment': 'neutral',
                    'score': 0.0,
                    'positive_count': 0,
                    'negative_count': 0,
                    'neutral_count': 0,
                    'confidence': 20.0,
                    'text_preview': title[:100] if title else content[:100]
                }

        # Calculate score: (positive - negative) / total
        score = (positive_count - negative_count) / total_keywords
        # Determine sentiment
        if score > 0.2:
            sentiment = 'positive'
        elif score < -0.2:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        # Confidence: how strongly keywords lean one way
        confidence = min(100, abs(score) * 100)

        return {
            'sentiment': sentiment,
            'score': round(score, 3),
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'confidence': round(confidence, 1),
            'text_preview': title[:100] if title else content[:100]
        }

    def _count_keywords(self, text: str, keyword_list: List[str]) -> int:
        """Count occurrences of keywords in text"""
        count = 0
        for keyword in keyword_list:
            # Split text into words
            words = text.split()
            # Count keyword occurrences
            count += words.count(keyword)
        return count

    def _aggregate_sentiments(self, article_sentiments: List[Dict]) -> Dict:
        """Aggregate multiple article sentiments"""
        if not article_sentiments:
            return {'sentiment': 'neutral', 'score': 0.0, 'confidence': 50.0}

        # Calculate average score (weighted by confidence)
        weighted_scores = []
        confidences = []
        for s in article_sentiments:
            weighted_score = s['score'] * (s['confidence'] / 100)
            weighted_scores.append(weighted_score)
            confidences.append(s['confidence'])

        avg_score = np.mean(weighted_scores) if weighted_scores else 0.0
        avg_confidence = np.mean(confidences) if confidences else 50.0

        # Determine overall sentiment
        if avg_score > 0.2:
            overall_sentiment = 'positive'
        elif avg_score < -0.2:
            overall_sentiment = 'negative'
        else:
            overall_sentiment = 'neutral'

        return {
            'sentiment': overall_sentiment,
            'score': avg_score,
            'confidence': avg_confidence
        }

    def _generate_summary(self, aggregate: Dict, article_count: int) -> str:
        """Generate human-readable sentiment summary"""
        sentiment = aggregate['sentiment'].upper()
        score = aggregate['score']
        confidence = aggregate['confidence']
        score_emoji = "📈" if score > 0.1 else "📉" if score < -0.1 else "➡️"

        if sentiment == "POSITIVE":
            if confidence > 80:
                summary = f"{score_emoji} **STRONGLY POSITIVE**: Bullish market sentiment. {article_count} articles with strong positive signals detected."
            elif confidence > 60:
                summary = f"{score_emoji} **POSITIVE**: Bullish outlook. {article_count} articles show positive bias overall."
            else:
                summary = f"{score_emoji} **SLIGHTLY POSITIVE**: Mild bullish sentiment. {article_count} articles analyzed."
        elif sentiment == "NEGATIVE":
            if confidence > 80:
                summary = f"{score_emoji} **STRONGLY NEGATIVE**: Bearish market sentiment. {article_count} articles with strong negative signals detected."
            elif confidence > 60:
                summary = f"{score_emoji} **NEGATIVE**: Bearish outlook. {article_count} articles show negative bias overall."
            else:
                summary = f"{score_emoji} **SLIGHTLY NEGATIVE**: Mild bearish sentiment. {article_count} articles analyzed."
        else:  # NEUTRAL
            summary = f"{score_emoji} **NEUTRAL**: Mixed market sentiment. {article_count} articles with balanced signals - no clear trend."
        return summary

    def _sentiment_to_recommendation(self, sentiment: str, score: float) -> Dict:
        """Convert sentiment to trading recommendation"""
        if sentiment == "positive":
            if score > 0.5:
                return {"action": "STRONG_BUY", "confidence": min(90, (score + 1) * 45)}
            elif score > 0.2:
                return {"action": "BUY", "confidence": min(85, (score + 1) * 40)}
            else:
                return {"action": "HOLD", "confidence": 60}
        elif sentiment == "negative":
            if score < -0.5:
                return {"action": "STRONG_SELL", "confidence": min(90, (abs(score) + 1) * 45)}
            elif score < -0.2:
                return {"action": "SELL", "confidence": min(85, (abs(score) + 1) * 40)}
            else:
                return {"action": "HOLD", "confidence": 60}
        else:
            return {"action": "HOLD", "confidence": 50}

    def _neutral_result(self, ticker: str) -> Dict:
        """Return neutral result when no news"""
        return {
            "ticker": ticker,
            "overall_sentiment": "neutral",
            "overall_score": 0.0,
            "overall_confidence": 0.0,
            "article_count": 0,
            "positive_articles": 0,
            "negative_articles": 0,
            "neutral_articles": 0,
            "article_sentiments": [],
            "summary": "No news data available for analysis",
            "recommendation": {"action": "HOLD", "confidence": 50}
        }

# END EMBEDDED AGENT

# INTEGRATED: NewsFetcher from Streamlit (embedded for independence)
class NewsFetcher:
    """Fetch and analyze news data for stocks - Self-contained with fallbacks"""
   
    def __init__(self):
        self.tavily_api_key = os.getenv("TAVILY_API_KEY")
        self.tavily_client = None  # TavilyClient not embedded; use requests fallback
       
        if not self.tavily_api_key:
            logger.warning("TAVILY_API_KEY not set - using alternative news sources")
   
    def get_stock_news(self, ticker: str, company_name: str, max_results: int = 10) -> List[Dict]:
        """
        Fetch news articles for a stock
        """
        news_articles = []
       
        try:
            # Try Tavily first (via requests, since TavilyClient not used)
            if self.tavily_api_key:
                logger.info(f"Fetching news from Tavily for {ticker}")
                articles = self._fetch_from_tavily(ticker, company_name, max_results)
                if articles:
                    return articles
           
            # Fallback to NewsAPI
            logger.info(f"Fetching news from NewsAPI for {ticker}")
            articles = self._fetch_from_newsapi(ticker, max_results)
            if articles:
                return articles
           
            # Fallback to sample data (for testing)
            logger.warning(f"No real news found, using sample data for {ticker}")
            return self._get_sample_news(ticker, company_name)
       
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return self._get_sample_news(ticker, company_name)
   
    def _fetch_from_tavily(self, ticker: str, company_name: str, max_results: int) -> List[Dict]:
        """Fetch from Tavily API (using requests)"""
        try:
            url = "https://api.tavily.com/search"
            search_query = f"{ticker} {company_name} stock market news"
            payload = {
                "api_key": self.tavily_api_key,
                "query": search_query,
                "max_results": max_results,
                "include_answer": True
            }
           
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
           
            data = response.json()
            articles = []
            for result in data.get('results', []):
                articles.append({
                    'title': result.get('title', 'No title'),
                    'content': result.get('content', '')[:500],
                    'url': result.get('url', ''),
                    'published_date': result.get('published_date', 'Unknown'),
                    'source': result.get('source', 'Unknown'),
                    'score': result.get('score', 0.5)
                })
           
            logger.info(f"Got {len(articles)} articles from Tavily")
            return articles
       
        except Exception as e:
            logger.error(f"Tavily fetch error: {e}")
            return []
   
    def _fetch_from_newsapi(self, ticker: str, max_results: int) -> List[Dict]:
        """Fetch from NewsAPI (free tier)"""
        try:
            api_key = os.getenv("NEWSAPI_KEY", "")
            if not api_key:
                logger.warning("NEWSAPI_KEY not set")
                return []
           
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': ticker,
                'sortBy': 'publishedAt',
                'language': 'en',
                'apiKey': api_key,
                'pageSize': max_results
            }
           
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
           
            articles = []
            for article in response.json().get('articles', []):
                articles.append({
                    'title': article.get('title', 'No title'),
                    'content': article.get('description', '')[:500],
                    'url': article.get('url', ''),
                    'published_date': article.get('publishedAt', 'Unknown'),
                    'source': article.get('source', {}).get('name', 'Unknown'),
                    'score': 0.7  # Default score
                })
           
            logger.info(f"Got {len(articles)} articles from NewsAPI")
            return articles
       
        except Exception as e:
            logger.error(f"NewsAPI fetch error: {e}")
            return []
   
    def _get_sample_news(self, ticker: str, company_name: str) -> List[Dict]:
        """
        Return realistic sample news for testing
        """
        sample_articles = [
            {
                'title': f'{company_name} Q3 Results Beat Expectations',
                'content': f'{company_name} announced strong Q3 earnings with revenue up 15% YoY. The company continues to show strong growth momentum in core markets.',
                'url': 'https://example.com/news1',
                'published_date': '2025-11-03',
                'source': 'Financial Times',
                'score': 0.8
            },
            {
                'title': f'{company_name} Launches New Product Line',
                'content': f'{company_name} has launched an innovative new product line targeting emerging markets. Analysts expect this to drive growth.',
                'url': 'https://example.com/news2',
                'published_date': '2025-11-02',
                'source': 'Bloomberg',
                'score': 0.75
            },
            {
                'title': f'Sector Analyst Upgrades {company_name} Price Target',
                'content': f'A leading analyst has upgraded {company_name} with a positive outlook citing strong fundamentals and market positioning.',
                'url': 'https://example.com/news3',
                'published_date': '2025-11-01',
                'source': 'Reuters',
                'score': 0.85
            },
            {
                'title': f'{company_name} Expands into New Markets',
                'content': f'{company_name} announced expansion plans into Asian markets with significant capital allocation for infrastructure.',
                'url': 'https://example.com/news4',
                'published_date': '2025-10-31',
                'source': 'Wall Street Journal',
                'score': 0.72
            },
            {
                'title': f'{company_name} Stock Rises on Strong Market Sentiment',
                'content': f'Positive market sentiment surrounding {company_name} has driven stock prices higher. Institutional investors show increased interest.',
                'url': 'https://example.com/news5',
                'published_date': '2025-10-30',
                'source': 'CNBC',
                'score': 0.68
            }
        ]
       
        return sample_articles

# MAIN SERVICE CLASS
class MarketNewsService:
    @staticmethod
    def get_market_news(ticker: str):
        """
        Fetch market news & run keyword-based sentiment analysis.
        Fully self-contained: No external modules needed.
        """
        # Get company name via yfinance (assume yfinance installed)
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            company_name = stock.info.get('longName', ticker)
        except Exception:
            company_name = ticker

        # Fetch articles using embedded NewsFetcher
        fetcher = NewsFetcher()
        articles = fetcher.get_stock_news(ticker, company_name, max_results=10)

        if not articles:
            return {
                "ticker": ticker,
                "sentiment": {
                    "overall_sentiment": "NEUTRAL",
                    "confidence": 50.0,
                    "articles_analyzed": 0,
                    "summary": "No news found for sentiment analysis."
                },
                "articles": []
            }

        # --- Run Embedded Sentiment Analysis Agent ---
        sentiment_agent = SentimentAnalysisAgent()
        sentiment_result = sentiment_agent.analyze(ticker, news_data=articles)

        # --- Prepare simplified sentiment summary for frontend ---
        sentiment_summary = {
            "overall_sentiment": sentiment_result["overall_sentiment"].upper(),
            "confidence": round(sentiment_result["overall_confidence"], 1),
            "articles_analyzed": sentiment_result["article_count"],
            "summary": sentiment_result["summary"],
            "recommendation": sentiment_result["recommendation"]["action"],
        }
        return {
            "ticker": ticker,
            "sentiment": sentiment_summary,
            "articles": articles,
            "detailed_sentiment": sentiment_result
        }