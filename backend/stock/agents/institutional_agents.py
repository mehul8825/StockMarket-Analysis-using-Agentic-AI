
"""
=============================================================================
INSTITUTIONAL AGENTS - COMPLETE AUTONOMOUS TRADING SYSTEM v3.0
=============================================================================
9 Advanced Institutional Detection Agents + Master Aggregator
REALISTIC SCORING WITH VARIATION
Author: ProTrader AI
Date: November 4, 2025
=============================================================================
"""

# agents/institutional_agents.py - v4.0 REALISTIC LOGIC

"""
INSTITUTIONAL AGENTS v4.0 - REALISTIC TRADING LOGIC
Based on real market consensus and conflicting signal handling
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from dataclasses import dataclass, field
from datetime import datetime
import warnings
import logging

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class AgentSignal:
    agent_name: str
    score: float
    confidence: float
    action: str
    reason: str
    details: Dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AggregatedSignal:
    final_score: float
    recommendation: str
    confidence: float
    agent_votes: Dict = field(default_factory=dict)
    reasoning: str = ""
    agent_breakdown: Dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


# ============================================
# ALL 9 AGENTS - REALISTIC SCORING
# ============================================

class FFIMomentumAgent:
    def __init__(self):
        self.name = "FII Momentum"
    
    def analyze(self, fii_flow_data: Dict, price_data: pd.Series) -> AgentSignal:
        try:
            if not fii_flow_data or price_data is None or len(price_data) < 5:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Insufficient data", {})
            
            # Real FII analysis - more realistic
            fii_ratio = fii_flow_data.get('today', 100) / max(fii_flow_data.get('30_day_avg', 100), 1)
            
            # Realistic range: -2 to +2 (not 0.3 to 5.0)
            fii_ratio = np.clip(fii_ratio, 0.3, 2.5)
            
            # Real thresholds
            if fii_ratio > 2.0:
                return AgentSignal(self.name, 40, 60, "BUY", f"Strong FII inflow", {'fii_ratio': round(fii_ratio, 2)})
            elif fii_ratio > 1.5:
                return AgentSignal(self.name, 20, 50, "SLIGHT_BUY", f"Moderate FII", {'fii_ratio': round(fii_ratio, 2)})
            elif fii_ratio < 0.5:
                return AgentSignal(self.name, -40, 60, "SELL", f"Strong FII outflow", {'fii_ratio': round(fii_ratio, 2)})
            elif fii_ratio < 0.8:
                return AgentSignal(self.name, -20, 50, "SLIGHT_SELL", f"Moderate outflow", {'fii_ratio': round(fii_ratio, 2)})
            else:
                return AgentSignal(self.name, 0, 35, "NEUTRAL", "FII neutral", {'fii_ratio': round(fii_ratio, 2)})
        except Exception as e:
            logger.error(f"FII error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class ExecutionBreakdownDetector:
    def __init__(self):
        self.name = "Execution Pattern"
    
    def analyze(self, order_data: List[Dict], price_data: pd.Series) -> AgentSignal:
        try:
            if not order_data or len(order_data) < 10:
                return AgentSignal(self.name, 0, 25, "NEUTRAL", "Insufficient orders", {})
            
            # Real execution analysis
            recent = order_data[-50:]
            buy_cnt = sum(1 for o in recent if o.get('direction') == 'BUY')
            sell_cnt = sum(1 for o in recent if o.get('direction') == 'SELL')
            
            total = buy_cnt + sell_cnt
            if total == 0:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "No clear pattern", {})
            
            buy_ratio = buy_cnt / total
            
            if buy_ratio > 0.7:
                return AgentSignal(self.name, 35, 65, "BUY", f"Strong buy execution", {'ratio': round(buy_ratio, 2)})
            elif buy_ratio > 0.6:
                return AgentSignal(self.name, 15, 50, "SLIGHT_BUY", f"Moderate buy", {'ratio': round(buy_ratio, 2)})
            elif buy_ratio < 0.3:
                return AgentSignal(self.name, -35, 65, "SELL", f"Strong sell execution", {'ratio': round(buy_ratio, 2)})
            elif buy_ratio < 0.4:
                return AgentSignal(self.name, -15, 50, "SLIGHT_SELL", f"Moderate sell", {'ratio': round(buy_ratio, 2)})
            else:
                return AgentSignal(self.name, 0, 40, "NEUTRAL", "Balanced", {'ratio': round(buy_ratio, 2)})
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class VolumePatternRecognition:
    def __init__(self):
        self.name = "Volume Pattern"
    
    def analyze(self, volume_data: pd.Series, price_data: pd.Series) -> AgentSignal:
        try:
            if len(volume_data) < 10 or len(price_data) < 10:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Need 10+ days", {})
            
            # Real volume analysis - realistic expectations
            vol_recent = volume_data.tail(5).mean()
            vol_past = volume_data.tail(20).mean()
            vol_ratio = vol_recent / vol_past if vol_past > 0 else 1
            
            price_trend = (price_data.iloc[-1] / price_data.iloc[-10]) - 1
            
            # Realistic: volume spikes are rare
            if vol_ratio > 1.5 and price_trend > 0.02:
                return AgentSignal(self.name, 30, 55, "BUY", "Volume+Price up", {'vol_ratio': round(vol_ratio, 2)})
            elif vol_ratio > 1.3 and price_trend > 0.01:
                return AgentSignal(self.name, 15, 45, "SLIGHT_BUY", "Mild volume increase", {'vol_ratio': round(vol_ratio, 2)})
            elif vol_ratio > 1.5 and price_trend < -0.02:
                return AgentSignal(self.name, -30, 55, "SELL", "Volume+Price down", {'vol_ratio': round(vol_ratio, 2)})
            elif vol_ratio > 1.3 and price_trend < -0.01:
                return AgentSignal(self.name, -15, 45, "SLIGHT_SELL", "Mild volume, down", {'vol_ratio': round(vol_ratio, 2)})
            else:
                return AgentSignal(self.name, 0, 35, "NEUTRAL", "Normal volume", {'vol_ratio': round(vol_ratio, 2)})
        except Exception as e:
            logger.error(f"Volume error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class IFICalculator:
    def __init__(self):
        self.name = "IFI Score"
    
    def analyze(self, volume_data: pd.Series, price_data: pd.Series) -> AgentSignal:
        try:
            if len(volume_data) < 5 or len(price_data) < 5:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Need 5+ days", {})
            
            # Real IFI calculation
            today_vol = volume_data.iloc[-1]
            avg_vol = volume_data.tail(30).mean()
            price_change = ((price_data.iloc[-1] / price_data.iloc[-5]) - 1) * 100
            
            ifi = (today_vol / avg_vol) * (abs(price_change) / 100) if avg_vol > 0 else 0
            ifi = np.clip(ifi, 0.5, 5.0)  # Realistic range
            
            # High IFI is RARE - it signals institutional activity
            if ifi > 2.5 and price_change > 0.5:
                return AgentSignal(self.name, 50, 75, "STRONG_BUY", f"Very high IFI={ifi:.2f}", {'ifi': round(ifi, 2)})
            elif ifi > 1.8 and price_change > 0.3:
                return AgentSignal(self.name, 25, 60, "BUY", f"High IFI={ifi:.2f}", {'ifi': round(ifi, 2)})
            elif ifi > 2.5 and price_change < -0.5:
                return AgentSignal(self.name, -50, 75, "STRONG_SELL", f"Very high IFI (down)", {'ifi': round(ifi, 2)})
            elif ifi > 1.8 and price_change < -0.3:
                return AgentSignal(self.name, -25, 60, "SELL", f"High IFI (down)", {'ifi': round(ifi, 2)})
            else:
                return AgentSignal(self.name, 0, 30, "NEUTRAL", f"Normal IFI={ifi:.2f}", {'ifi': round(ifi, 2)})
        except Exception as e:
            logger.error(f"IFI error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class AccumulationDetector:
    def __init__(self):
        self.name = "Accumulation"
    
    def analyze(self, price_data: pd.Series, volume_data: pd.Series) -> AgentSignal:
        try:
            if len(price_data) < 20 or len(volume_data) < 20:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Need 20+ days", {})
            
            # Real accumulation - signs are subtle
            price_range = (price_data.tail(20).max() - price_data.tail(20).min()) / price_data.tail(20).min()
            vol_avg = volume_data.tail(20).mean()
            recent_vol = volume_data.tail(5).mean()
            vol_increase = recent_vol / vol_avg if vol_avg > 0 else 1
            
            price_near_low = price_data.iloc[-1] / price_data.tail(20).min()
            
            # Realistic accumulation signs
            if price_near_low < 1.05 and vol_increase > 1.2 and price_range < 0.1:
                return AgentSignal(self.name, 45, 70, "ACCUMULATING", "Signs of accumulation", {'vol_inc': round(vol_increase, 2)})
            elif vol_increase > 1.3 and price_near_low < 1.08:
                return AgentSignal(self.name, 20, 55, "POSSIBLE_ACCUM", "Potential accumulation", {'vol_inc': round(vol_increase, 2)})
            else:
                return AgentSignal(self.name, 0, 35, "NORMAL", "No accumulation signs", {'vol_inc': round(vol_increase, 2)})
        except Exception as e:
            logger.error(f"Accumulation error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class LiquidityDetector:
    def __init__(self):
        self.name = "Liquidity"
    
    def analyze(self, volume_data: pd.Series) -> AgentSignal:
        try:
            if len(volume_data) < 20:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Need 20+ days", {})
            
            vol_ratio = volume_data.tail(5).mean() / volume_data.tail(30).mean()
            
            if vol_ratio > 1.4:
                return AgentSignal(self.name, 20, 60, "HIGH_LIQ", f"Good liquidity", {'ratio': round(vol_ratio, 2)})
            elif vol_ratio < 0.8:
                return AgentSignal(self.name, -15, 50, "LOW_LIQ", f"Low liquidity concern", {'ratio': round(vol_ratio, 2)})
            else:
                return AgentSignal(self.name, 0, 40, "NORMAL_LIQ", "Normal liquidity", {'ratio': round(vol_ratio, 2)})
        except Exception as e:
            logger.error(f"Liquidity error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class SmartMoneyTracker:
    def __init__(self):
        self.name = "Smart Money"
    
    def analyze(self, price_data: pd.Series, volume_data: pd.Series) -> AgentSignal:
        try:
            if len(price_data) < 20 or len(volume_data) < 20:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Need 20+ days", {})
            
            price_trend_10 = (price_data.iloc[-1] / price_data.iloc[-10]) - 1
            vol_trend = volume_data.tail(10).mean() / volume_data.tail(30).mean()
            
            # Real smart money pattern - subtle
            if vol_trend > 1.2 and -0.01 < price_trend_10 < 0.01:
                return AgentSignal(self.name, 35, 65, "POSSIBLE_SMART", "Quiet accumulation pattern", {'vol': round(vol_trend, 2)})
            elif vol_trend > 1.3 and price_trend_10 < -0.03:
                return AgentSignal(self.name, -35, 65, "POSSIBLE_DIST", "Quiet distribution", {'vol': round(vol_trend, 2)})
            else:
                return AgentSignal(self.name, 0, 40, "NEUTRAL", "No smart money pattern", {'vol': round(vol_trend, 2)})
        except Exception as e:
            logger.error(f"Smart money error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class BlockOrderTracker:
    def __init__(self):
        self.name = "Block Orders"
    
    def analyze(self, order_data: List[Dict]) -> AgentSignal:
        try:
            if not order_data or len(order_data) < 10:
                return AgentSignal(self.name, 0, 25, "NEUTRAL", "No block data", {})
            
            blocks = [o for o in order_data[-100:] if o.get('quantity', 0) > 50000]
            if not blocks:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "No blocks", {})
            
            buy_blocks = len([o for o in blocks if o.get('direction') == 'BUY'])
            sell_blocks = len([o for o in blocks if o.get('direction') == 'SELL'])
            
            if buy_blocks > sell_blocks * 1.5:
                return AgentSignal(self.name, 30, 60, "INSTITUTIONAL_BUY", f"{buy_blocks} buy blocks", {'ratio': round(buy_blocks/max(sell_blocks,1), 2)})
            elif sell_blocks > buy_blocks * 1.5:
                return AgentSignal(self.name, -30, 60, "INSTITUTIONAL_SELL", f"{sell_blocks} sell blocks", {'ratio': round(sell_blocks/max(buy_blocks,1), 2)})
            else:
                return AgentSignal(self.name, 0, 45, "NEUTRAL", "Balanced blocks", {'buy': buy_blocks, 'sell': sell_blocks})
        except Exception as e:
            logger.error(f"Block order error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


class BreakoutDetector:
    def __init__(self):
        self.name = "Breakout"
    
    def analyze(self, price_data: pd.Series, volume_data: pd.Series) -> AgentSignal:
        try:
            if len(price_data) < 30 or len(volume_data) < 30:
                return AgentSignal(self.name, 0, 20, "NEUTRAL", "Need 30+ days", {})
            
            high_30 = price_data.tail(30).max()
            low_30 = price_data.tail(30).min()
            curr = price_data.iloc[-1]
            vol_conf = volume_data.iloc[-1] > volume_data.tail(30).mean() * 1.2
            
            if curr >= high_30 * 0.98 and vol_conf:
                return AgentSignal(self.name, 50, 75, "BULLISH_BREAKOUT", "Resistance breakout", {'level': round(high_30, 2)})
            elif curr >= high_30 * 0.98:
                return AgentSignal(self.name, 25, 55, "POTENTIAL_BREAKOUT_UP", "At resistance", {'level': round(high_30, 2)})
            elif curr <= low_30 * 1.02 and vol_conf:
                return AgentSignal(self.name, -50, 75, "BEARISH_BREAKOUT", "Support breakout", {'level': round(low_30, 2)})
            elif curr <= low_30 * 1.02:
                return AgentSignal(self.name, -25, 55, "POTENTIAL_BREAKOUT_DOWN", "At support", {'level': round(low_30, 2)})
            else:
                return AgentSignal(self.name, 0, 30, "NO_BREAKOUT", "In consolidation", {})
        except Exception as e:
            logger.error(f"Breakout error: {e}")
            return AgentSignal(self.name, 0, 0, "ERROR", str(e), {})


# ============================================
# MASTER AGGREGATOR - REALISTIC CONSENSUS LOGIC
# ============================================

# class MasterInstitutionalAggregator:
#     def __init__(self):
#         self.agents = {
#             'fii': FFIMomentumAgent(),
#             'execution': ExecutionBreakdownDetector(),
#             'volume': VolumePatternRecognition(),
#             'ifi': IFICalculator(),
#             'accumulation': AccumulationDetector(),
#             'liquidity': LiquidityDetector(),
#             'smart_money': SmartMoneyTracker(),
#             'block_orders': BlockOrderTracker(),
#             'breakout': BreakoutDetector(),
#         }
    
#     def aggregate(self, fii_data: Dict = None, order_data: List[Dict] = None,
#                   price_data: pd.Series = None, volume_data: pd.Series = None) -> AggregatedSignal:
#         """✅ REALISTIC: Proper consensus-based logic"""
        
#         signals = {}
        
#         try:
#             # Run all agents
#             if fii_data and price_data is not None:
#                 signals['fii'] = self.agents['fii'].analyze(fii_data, price_data)
            
#             if order_data and price_data is not None:
#                 signals['execution'] = self.agents['execution'].analyze(order_data, price_data)
            
#             if volume_data is not None and price_data is not None:
#                 signals['volume'] = self.agents['volume'].analyze(volume_data, price_data)
#                 signals['ifi'] = self.agents['ifi'].analyze(volume_data, price_data)
#                 signals['accumulation'] = self.agents['accumulation'].analyze(price_data, volume_data)
#                 signals['liquidity'] = self.agents['liquidity'].analyze(volume_data)
#                 signals['smart_money'] = self.agents['smart_money'].analyze(price_data, volume_data)
#                 signals['breakout'] = self.agents['breakout'].analyze(price_data, volume_data)
            
#             if order_data:
#                 signals['block_orders'] = self.agents['block_orders'].analyze(order_data)
            
#             if not signals:
#                 return AggregatedSignal(50, "HOLD", 0, {}, "No data", {})
            
#             # ✅ REALISTIC: Count consensus (NOT average)
#             buy_signals = []
#             sell_signals = []
#             neutral_signals = []
#             buy_score = sell_score = 0
            
#             for agent_name, signal in signals.items():
#                 if not signal:
#                     continue
                
#                 if "BUY" in signal.action.upper():
#                     buy_signals.append((agent_name, signal))
#                     buy_score += signal.score
#                 elif "SELL" in signal.action.upper():
#                     sell_signals.append((agent_name, signal))
#                     sell_score += signal.score
#                 else:
#                     neutral_signals.append((agent_name, signal))
            
#             total_agents = len(signals)
#             buy_count = len(buy_signals)
#             sell_count = len(sell_signals)
#             neutral_count = len(neutral_signals)
            
#             # ✅ CONSENSUS RULES
#             if buy_count >= 7:  # 7+ agents agree
#                 recommendation = "STRONG BUY"
#                 confidence = min(85, 70 + (buy_count - 6) * 5)
#             elif buy_count >= 5:  # 5-6 agree
#                 recommendation = "BUY"
#                 confidence = min(75, 55 + (buy_count - 4) * 5)
#             elif sell_count >= 7:
#                 recommendation = "STRONG SELL"
#                 confidence = min(85, 70 + (sell_count - 6) * 5)
#             elif sell_count >= 5:
#                 recommendation = "SELL"
#                 confidence = min(75, 55 + (sell_count - 4) * 5)
#             elif buy_count >= 4 and sell_count <= 2:
#                 recommendation = "SLIGHT BUY"
#                 confidence = 50
#             elif sell_count >= 4 and buy_count <= 2:
#                 recommendation = "SLIGHT SELL"
#                 confidence = 50
#             else:  # Conflicting signals
#                 recommendation = "HOLD"
#                 confidence = max(25, 50 - abs(buy_count - sell_count) * 5)
            
#             # Calculate score
#             if buy_count > sell_count:
#                 final_score = 50 + (buy_count / total_agents) * 30
#             elif sell_count > buy_count:
#                 final_score = 50 - (sell_count / total_agents) * 30
#             else:
#                 final_score = 50
            
#             final_score = np.clip(final_score, 0, 100)
            
#             reasoning = f"Consensus: {buy_count} BUY | {sell_count} SELL | {neutral_count} NEUTRAL => {recommendation} ({confidence:.0f}%)"
            
#             agent_votes = {name: signal.score for name, signal in signals.items()}
        
#         except Exception as e:
#             logger.error(f"Aggregation error: {e}")
#             return AggregatedSignal(50, "HOLD", 0, {}, f"Error: {str(e)}", {})
        
#         return AggregatedSignal(
#             final_score=round(final_score, 1),
#             recommendation=recommendation,
#             confidence=round(confidence, 1),
#             agent_votes=agent_votes,
#             reasoning=reasoning,
#             agent_breakdown=signals,
#             timestamp=datetime.now()
#         )

class MasterInstitutionalAggregator:
    def __init__(self):
        self.agents = {
            'fii': FFIMomentumAgent(),
            'execution': ExecutionBreakdownDetector(),
            'volume': VolumePatternRecognition(),
            'ifi': IFICalculator(),
            'accumulation': AccumulationDetector(),
            'liquidity': LiquidityDetector(),
            'smart_money': SmartMoneyTracker(),
            'block_orders': BlockOrderTracker(),
            'breakout': BreakoutDetector(),
        }

    def _categorize_action(self, action: str) -> str:
        """Map all agent actions to BUY / SELL / NEUTRAL buckets"""
        a = action.upper()
        if any(k in a for k in ["STRONG_BUY", "BUY", "ACCUMULATING", "POSSIBLE_ACCUM", "HIGH_LIQ", "POSSIBLE_SMART", "BULLISH"]):
            return "BUY"
        elif any(k in a for k in ["STRONG_SELL", "SELL", "DISTRIBUTION", "LOW_LIQ", "BEARISH"]):
            return "SELL"
        else:
            return "NEUTRAL"

    def aggregate(self, fii_data=None, order_data=None,
                  price_data=None, volume_data=None) -> AggregatedSignal:
        """✅ Realistic consensus-based aggregation"""
        signals = {}

        try:
            # Run all available agents
            if fii_data and price_data is not None:
                signals['fii'] = self.agents['fii'].analyze(fii_data, price_data)
            if order_data and price_data is not None:
                signals['execution'] = self.agents['execution'].analyze(order_data, price_data)
            if volume_data is not None and price_data is not None:
                signals['volume'] = self.agents['volume'].analyze(volume_data, price_data)
                signals['ifi'] = self.agents['ifi'].analyze(volume_data, price_data)
                signals['accumulation'] = self.agents['accumulation'].analyze(price_data, volume_data)
                signals['liquidity'] = self.agents['liquidity'].analyze(volume_data)
                signals['smart_money'] = self.agents['smart_money'].analyze(price_data, volume_data)
                signals['breakout'] = self.agents['breakout'].analyze(price_data, volume_data)
            if order_data:
                signals['block_orders'] = self.agents['block_orders'].analyze(order_data)

            if not signals:
                return AggregatedSignal(50, "HOLD", 0, {}, "No agent data available", {})

            # Categorize and weight scores
            buy_total, sell_total, neutral_total = 0, 0, 0
            buy_votes, sell_votes, neutral_votes = [], [], []

            for name, sig in signals.items():
                if not sig or sig.action == "ERROR":
                    continue
                cat = self._categorize_action(sig.action)
                weight = sig.confidence / 100.0

                if cat == "BUY":
                    buy_total += sig.score * weight
                    buy_votes.append(name)
                elif cat == "SELL":
                    sell_total += abs(sig.score) * weight
                    sell_votes.append(name)
                else:
                    neutral_total += sig.score * weight
                    neutral_votes.append(name)

            total_agents = len(signals)
            buy_count, sell_count, neutral_count = len(buy_votes), len(sell_votes), len(neutral_votes)

            # Weighted consensus logic
            if buy_count >= 7 or (buy_total > sell_total * 1.8):
                recommendation = "STRONG BUY"
                confidence = 80 + (buy_count - 6) * 2
            elif buy_count >= 5 or (buy_total > sell_total * 1.3):
                recommendation = "BUY"
                confidence = 65 + (buy_count - 4) * 2
            elif sell_count >= 7 or (sell_total > buy_total * 1.8):
                recommendation = "STRONG SELL"
                confidence = 80 + (sell_count - 6) * 2
            elif sell_count >= 5 or (sell_total > buy_total * 1.3):
                recommendation = "SELL"
                confidence = 65 + (sell_count - 4) * 2
            elif abs(buy_total - sell_total) < 10:
                recommendation = "HOLD"
                confidence = 40
            elif buy_total > sell_total:
                recommendation = "SLIGHT BUY"
                confidence = 50
            else:
                recommendation = "SLIGHT SELL"
                confidence = 50

            # Final normalized score (0-100)
            bias = (buy_total - sell_total) / max(buy_total + sell_total + 1e-6, 1)
            final_score = np.clip(50 + bias * 50, 0, 100)

            reasoning = (
                f"Consensus Summary → "
                f"{buy_count} BUY ({buy_total:.1f}) | "
                f"{sell_count} SELL ({sell_total:.1f}) | "
                f"{neutral_count} NEUTRAL => {recommendation} ({confidence:.0f}%)"
            )

            agent_votes = {k: v.score for k, v in signals.items()}
            return AggregatedSignal(
                final_score=round(final_score, 1),
                recommendation=recommendation,
                confidence=round(confidence, 1),
                agent_votes=agent_votes,
                reasoning=reasoning,
                agent_breakdown=signals,
                timestamp=datetime.now()
            )

        except Exception as e:
            logger.error(f"Aggregation error: {e}")
            return AggregatedSignal(50, "HOLD", 0, {}, f"Error during aggregation: {str(e)}", {})


import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Any
import logging

# Import data fetcher
from .data_fetcher import fetch_data

# Import institutional aggregator
from .institutional_agents import MasterInstitutionalAggregator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================
# TECHNICAL INDICATORS - Calculate Here
# ============================================

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add technical indicators to DataFrame"""
    
    df = df.copy()
    
    if 'Date' in df.columns:
        df['Date'] = pd.to_datetime(df['Date'])
        df = df.set_index('Date')
    
    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    vol = df["Volume"]

    # RSI
    delta = close.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    df["RSI"] = 100 - (100 / (1 + (gain.rolling(14).mean() / loss.rolling(14).mean().replace(0, np.finfo(float).eps))))

    # MACD
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Hist"] = df["MACD"] - df["MACD_Signal"]

    # Bollinger Bands
    ma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    df["BB_Upper"] = ma20 + 2 * std20
    df["BB_Lower"] = ma20 - 2 * std20

    # Support / Resistance
    df["Support"] = low.rolling(20).min()
    df["Resistance"] = high.rolling(20).max()

    # EMA
    df["EMA12"] = ema12
    df["EMA26"] = ema26

    # VWAP
    typical = (high + low + close) / 3
    df["VWAP"] = (typical * vol).cumsum() / vol.cumsum()

    # Stochastic
    low14 = low.rolling(14).min()
    high14 = high.rolling(14).max()
    df["Stoch_K"] = 100 * (close - low14) / (high14 - low14)
    df["Stoch_D"] = df["Stoch_K"].rolling(3).mean()

    # OBV
    df["OBV"] = (np.sign(close.diff()) * vol).fillna(0).cumsum()

    # Aroon
    df["Aroon_Up"] = 100 * (25 - high.rolling(25).apply(lambda x: len(x) - x.argmax())) / 25
    df["Aroon_Down"] = 100 * (25 - low.rolling(25).apply(lambda x: len(x) - x.argmin())) / 25

    df = df.dropna().reset_index()
    return df


def fetch_and_enhance(ticker: str, start, end) -> pd.DataFrame:
    """Fetch data and add indicators"""
    df = fetch_data(ticker, start, end)
    return add_indicators(df)


# ============================================
# AGENT 1: TECHNICAL AGENT
# ============================================

class TechnicalAgent:
    """Analyzes technical indicators"""
    def __init__(self):
        self.name = "Technical Agent"
    
    def analyze(self, df: pd.DataFrame, context: Dict = None) -> Dict[str, Any]:
        """Analyze technical indicators - returns BUY/SELL/HOLD"""
        latest = df.iloc[-1]
        score = 0
        signals = []
        
        try:
            # RSI Analysis
            rsi = latest.get('RSI', 50)
            if rsi < 30:
                score += 2
                signals.append("RSI oversold (bullish)")
            elif rsi > 70:
                score -= 2
                signals.append("RSI overbought (bearish)")
            
            # MACD Analysis
            macd = latest.get('MACD', 0)
            macd_signal = latest.get('MACD_Signal', 0)
            macd_hist = latest.get('MACD_Hist', 0)
            
            if macd > macd_signal and macd_hist > 0:
                score += 2
                signals.append("MACD bullish crossover")
            elif macd < macd_signal and macd_hist < 0:
                score -= 2
                signals.append("MACD bearish crossover")
            
            # Bollinger Bands
            close = latest.get('Close', 0)
            bb_lower = latest.get('BB_Lower', 0)
            bb_upper = latest.get('BB_Upper', 0)
            
            if close < bb_lower:
                score += 1
                signals.append("Price below lower BB")
            elif close > bb_upper:
                score -= 1
                signals.append("Price above upper BB")
            
            # EMA Trend
            ema12 = latest.get('EMA12', 0)
            ema26 = latest.get('EMA26', 0)
            
            if ema12 > ema26:
                score += 1
                signals.append("Short-term trend bullish")
            else:
                score -= 1
                signals.append("Short-term trend bearish")
            
            # Stochastic
            stoch_k = latest.get('Stoch_K', 50)
            if stoch_k < 20:
                score += 1
                signals.append("Stochastic oversold")
            elif stoch_k > 80:
                score -= 1
                signals.append("Stochastic overbought")
            
            # ✅ FIXED: Return ONLY "BUY", "SELL", "HOLD"
            if score >= 2:
                action = "BUY"
            elif score <= -2:
                action = "SELL"
            else:
                action = "HOLD"
            
            confidence = min(abs(score) / 8 * 100, 100)
            
            return {
                "agent": self.name,
                "action": action,
                "score": score,
                "confidence": round(confidence, 1),
                "signals": signals,
                "key_metrics": {
                    "RSI": round(rsi, 2),
                    "MACD": round(macd, 2),
                    "Price_vs_VWAP": round((close - latest.get('VWAP', close)) / latest.get('VWAP', close) * 100, 2) if latest.get('VWAP') else 0
                }
            }
        
        except Exception as e:
            logger.error(f"Error in technical analysis: {e}")
            return {
                "agent": self.name,
                "action": "HOLD",
                "score": 0,
                "confidence": 0,
                "signals": [f"Error: {str(e)}"],
                "key_metrics": {}
            }


# ============================================
# AGENT 2: SENTIMENT AGENT
# ============================================

class SentimentAgent:
    """Analyzes market sentiment"""
    def __init__(self):
        self.name = "Sentiment Agent"
    
    def analyze(self, df: pd.DataFrame, context: Dict = None) -> Dict[str, Any]:
        """Analyze sentiment - returns BUY/SELL/HOLD"""
        try:
            avg_volume = df['Volume'].tail(20).mean()
            recent_volume = df['Volume'].tail(5).mean()
            volume_change = (recent_volume - avg_volume) / avg_volume * 100 if avg_volume > 0 else 0
            
            price_change_5d = (df['Close'].iloc[-1] - df['Close'].iloc[-6]) / df['Close'].iloc[-6] * 100 if len(df) >= 6 else 0
            price_change_20d = (df['Close'].iloc[-1] - df['Close'].iloc[-21]) / df['Close'].iloc[-21] * 100 if len(df) >= 21 else 0
            
            score = 0
            signals = []
            
            if volume_change > 20 and price_change_5d > 0:
                score += 2
                signals.append("Rising volume with price")
            elif volume_change > 20 and price_change_5d < 0:
                score -= 2
                signals.append("Rising volume with falling price")
            
            if price_change_20d > 10:
                score += 1
                signals.append("Strong uptrend")
            elif price_change_20d < -10:
                score -= 1
                signals.append("Strong downtrend")
            
            obv_change = 0
            if len(df) >= 21 and df['OBV'].iloc[-21] != 0:
                obv_change = (df['OBV'].iloc[-1] - df['OBV'].iloc[-21]) / abs(df['OBV'].iloc[-21]) * 100
            
            if obv_change > 10:
                score += 1
                signals.append("Positive OBV trend")
            elif obv_change < -10:
                score -= 1
                signals.append("Negative OBV trend")
            
            # ✅ FIXED: Return ONLY "BUY", "SELL", "HOLD"
            if score >= 1:
                action = "BUY"
            elif score <= -1:
                action = "SELL"
            else:
                action = "HOLD"
            
            confidence = min(abs(score) / 4 * 100, 100)
            
            return {
                "agent": self.name,
                "action": action,
                "score": score,
                "confidence": round(confidence, 1),
                "signals": signals,
                "key_metrics": {
                    "Volume_Change": round(volume_change, 2),
                    "Price_Change_5D": round(price_change_5d, 2),
                    "Price_Change_20D": round(price_change_20d, 2)
                }
            }
        
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return {
                "agent": self.name,
                "action": "HOLD",
                "score": 0,
                "confidence": 0,
                "signals": [f"Error: {str(e)}"],
                "key_metrics": {}
            }


# ============================================
# AGENT 3: RISK AGENT
# ============================================

class RiskAgent:
    """Assesses risk and volatility"""
    def __init__(self):
        self.name = "Risk Agent"
    
    def analyze(self, df: pd.DataFrame, context: Dict = None) -> Dict[str, Any]:
        """Analyze risk"""
        try:
            returns = df['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252) * 100 if len(returns) > 0 else 0
            
            cumulative = (1 + returns).cumprod()
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            max_drawdown = drawdown.min() * 100 if len(drawdown) > 0 else 0
            
            latest = df.iloc[-1]
            support = latest.get('Support', latest['Close'])
            resistance = latest.get('Resistance', latest['Close'])
            
            distance_to_support = (latest['Close'] - support) / latest['Close'] * 100 if support > 0 else 100
            distance_to_resistance = (resistance - latest['Close']) / latest['Close'] * 100 if resistance > 0 else 100
            
            risk_score = 0
            signals = []
            
            if volatility < 20:
                risk_score = 3
                signals.append("Low volatility")
            elif volatility < 40:
                risk_score = 2
                signals.append("Moderate volatility")
            else:
                risk_score = 1
                signals.append("High volatility")
            
            if distance_to_support < 2:
                signals.append("Near support")
                risk_score += 1
            if distance_to_resistance < 2:
                signals.append("Near resistance")
                risk_score -= 1
            
            if volatility < 20:
                position_size = "Normal (100%)"
            elif volatility < 40:
                position_size = "Reduced (50%)"
            else:
                position_size = "Minimal (25%)"
            
            return {
                "agent": self.name,
                "risk_level": "LOW" if risk_score >= 3 else "MEDIUM" if risk_score >= 2 else "HIGH",
                "risk_score": risk_score,
                "position_size": position_size,
                "signals": signals,
                "key_metrics": {
                    "Volatility": round(volatility, 2),
                    "Max_Drawdown": round(max_drawdown, 2),
                    "Distance_to_Support": round(distance_to_support, 2),
                    "Distance_to_Resistance": round(distance_to_resistance, 2)
                }
            }
        
        except Exception as e:
            logger.error(f"Error in risk analysis: {e}")
            return {
                "agent": self.name,
                "risk_level": "MEDIUM",
                "risk_score": 2,
                "position_size": "Normal (100%)",
                "signals": [f"Error: {str(e)}"],
                "key_metrics": {}
            }


# ============================================
# AGENT 4: PORTFOLIO AGENT
# ============================================

class PortfolioAgent:
    """Manages portfolio allocation"""
    def __init__(self, portfolio_value: float = 1000000):
        self.name = "Portfolio Agent"
        self.portfolio_value = portfolio_value
    
    def analyze(self, df: pd.DataFrame, context: Dict = None) -> Dict[str, Any]:
        """Calculate portfolio allocation"""
        try:
            latest = df.iloc[-1]
            current_price = latest['Close']
            
            risk_level = context.get('risk', {}).get('risk_level', 'MEDIUM') if context else 'MEDIUM'
            
            if risk_level == 'LOW':
                allocation_pct = 10
            elif risk_level == 'MEDIUM':
                allocation_pct = 5
            else:
                allocation_pct = 2
            
            allocation_amount = self.portfolio_value * (allocation_pct / 100)
            suggested_quantity = int(allocation_amount / current_price) if current_price > 0 else 0
            
            signals = [
                f"Allocation: {allocation_pct}% of portfolio",
                f"Max position: ₹{allocation_amount:,.0f}",
                f"Quantity: {suggested_quantity} shares"
            ]
            
            return {
                "agent": self.name,
                "allocation_pct": allocation_pct,
                "allocation_amount": round(allocation_amount, 2),
                "suggested_quantity": suggested_quantity,
                "signals": signals,
                "key_metrics": {
                    "Portfolio_Value": self.portfolio_value,
                    "Current_Price": round(current_price, 2)
                }
            }
        
        except Exception as e:
            logger.error(f"Error in portfolio analysis: {e}")
            return {
                "agent": self.name,
                "allocation_pct": 5,
                "allocation_amount": 0,
                "suggested_quantity": 0,
                "signals": [f"Error: {str(e)}"],
                "key_metrics": {}
            }


# ============================================
# AGENT 5: MASTER AGENT
# ============================================

class MasterAgent:
    """Makes final trading decision"""
    def __init__(self):
        self.name = "Master Agent"
    
    def analyze(self, df: pd.DataFrame, context: Dict = None) -> Dict[str, Any]:
        """Master decision - synthesizes all agents"""
        try:
            if not context:
                return {
                    "agent": self.name,
                    "action": "HOLD",
                    "confidence": 0,
                    "reasoning": "No data",
                    "quantity": 0,
                    "risk_level": "MEDIUM",
                    "votes": {"BUY": 0, "SELL": 0, "HOLD": 5}
                }
            
            technical = context.get('technical', {})
            sentiment = context.get('sentiment', {})
            risk = context.get('risk', {})
            institutional = context.get('institutional', {})
            portfolio = context.get('portfolio', {})
            
            votes = {"BUY": 0, "SELL": 0, "HOLD": 0}
            
            # Get actions
            tech_action = technical.get('action', 'HOLD')
            sent_action = sentiment.get('action', 'HOLD')
            
            # Vote
            if tech_action in votes:
                votes[tech_action] += 3
            else:
                votes['HOLD'] += 3
            
            if sent_action in votes:
                votes[sent_action] += 2
            else:
                votes['HOLD'] += 2
            
            # Institutional signal
            inst_rec = institutional.get('recommendation', '')
            if "BUY" in inst_rec:
                votes['BUY'] += 2.5
            elif "SELL" in inst_rec:
                votes['SELL'] += 2.5
            else:
                votes['HOLD'] += 2.5
            
            # Risk veto
            risk_level = risk.get('risk_level', 'MEDIUM')
            if risk_level == 'HIGH':
                votes['BUY'] = max(0, votes['BUY'] - 2)
                votes['HOLD'] += 3
            
            # Final decision
            final_action = max(votes, key=votes.get)
            total_votes = sum(votes.values())
            confidence = (votes[final_action] / total_votes * 100) if total_votes > 0 else 0
            
            reasoning = f"Tech: {tech_action} | Sentiment: {sent_action} | Inst: {institutional.get('recommendation', 'NEUTRAL')} | Risk: {risk_level}"
            
            return {
                "agent": self.name,
                "action": final_action,
                "confidence": round(confidence, 1),
                "reasoning": reasoning,
                "votes": votes,
                "risk_level": risk_level,
                "quantity": portfolio.get('suggested_quantity', 0)
            }
        
        except Exception as e:
            logger.error(f"Error in master analysis: {e}")
            return {
                "agent": self.name,
                "action": "HOLD",
                "confidence": 0,
                "reasoning": f"Error: {str(e)}",
                "quantity": 0,
                "risk_level": "MEDIUM",
                "votes": {"BUY": 0, "SELL": 0, "HOLD": 5}
            }


# ============================================
# TRADING SYSTEM
# ============================================

class TradingSystem:
    """Main trading system with all agents"""
    
    def __init__(self, portfolio_value: float = 1000000):
        self.agents = {
            'technical': TechnicalAgent(),
            'sentiment': SentimentAgent(),
            'risk': RiskAgent(),
            'portfolio': PortfolioAgent(portfolio_value),
            'master': MasterAgent()
        }
        
        # Institutional aggregator
        self.institutional_aggregator = MasterInstitutionalAggregator()
        
        self.analysis_log = []
    
    def run_analysis(self, ticker: str, start, end, 
                    fii_data=None, order_data=None, 
                    block_deals=None, holdings_data=None) -> Dict:
        """Run complete analysis"""
        
        logger.info(f"📊 Analyzing {ticker}...")
        
        try:
            # Fetch and enhance data
            df = fetch_and_enhance(ticker, start, end)
            
            if df is None or len(df) == 0:
                logger.error("Failed to fetch data")
                return {"error": "No data fetched", "ticker": ticker}
            
            # Run all agents
            context = {}
            context['technical'] = self.agents['technical'].analyze(df)
            context['sentiment'] = self.agents['sentiment'].analyze(df)
            context['risk'] = self.agents['risk'].analyze(df, context)
            context['portfolio'] = self.agents['portfolio'].analyze(df, context)
            
            # ✅ FIXED: Institutional analysis using .aggregate() method
            try:
                institutional_signal = self.institutional_aggregator.aggregate(
                    price_data=df['Close'],
                    volume_data=df['Volume'],
                    fii_data=fii_data or {},
                    order_data=order_data or []
                )
                
                context['institutional'] = {
                    'final_score': institutional_signal.final_score,
                    'recommendation': institutional_signal.recommendation,
                    'confidence': institutional_signal.confidence
                }
            except Exception as e:
                logger.warning(f"Institutional analysis skipped: {e}")
                context['institutional'] = {
                    'final_score': 50,
                    'recommendation': 'HOLD',
                    'confidence': 0
                }
            
            # Master decision
            context['master'] = self.agents['master'].analyze(df, context)
            
            result = {
                'ticker': ticker,
                'timestamp': datetime.now(),
                'data': df,
                'recommendations': context,
                'status': 'SUCCESS'
            }
            
            self.analysis_log.append(result)
            logger.info(f"✅ Analysis complete: {context['master']['action']}")
            return result
        
        except Exception as e:
            logger.error(f"Analysis error: {e}")
            return {
                "error": str(e),
                "ticker": ticker,
                "status": "FAILED"
            }


# ============================================
# GLOBAL INSTANCE & HELPERS
# ============================================

_trading_system = None


def get_trading_system(portfolio_value: float = 1000000):
    """Get singleton instance"""
    global _trading_system
    if _trading_system is None:
        _trading_system = TradingSystem(portfolio_value)
    return _trading_system


def analyze_stock(ticker: str, start, end, portfolio_value: float = 1000000,
                 fii_data=None, order_data=None, block_deals=None, holdings_data=None):
    """Main analysis function"""
    system = get_trading_system(portfolio_value)
    return system.run_analysis(ticker, start, end, fii_data, order_data, block_deals, holdings_data)


def get_detailed_analysis(analysis_result):
    """Get detailed report"""
    return analysis_result


# utils/institutional_analysis.py
from datetime import datetime, timedelta
import pandas as pd

def institutional_analysis_json(result, fii_today=500, fii_avg=200,
                                holdings_prev=5.0, holdings_curr=7.0,
                                ticker="RELIANCE.NS") -> dict:
    """Builds a JSON summary version of institutional analysis."""

    summary = result['recommendations']

    inst_score = summary['institutional']['final_score']
    ratio = fii_today / fii_avg if fii_avg > 0 else 0
    current_price = result['data']['Close'].iloc[-1]
    ma_20 = result['data']['Close'].tail(20).mean()
    vol_change = summary['sentiment']['key_metrics']['Volume_Change']

    # Smart money change
    holdings_change = holdings_curr - holdings_prev

    # Support/resistance
    support = result['data']['Support'].iloc[-1]
    resistance = result['data']['Resistance'].iloc[-1]
    current = result['data']['Close'].iloc[-1]

    # Vol ratios
    avg_vol = result['data']['Volume'].tail(30).mean()
    current_vol = result['data']['Volume'].iloc[-1]
    vol_ratio = current_vol / avg_vol
    price_change = ((current / result['data']['Close'].iloc[-5]) - 1) * 100
    ifi = (vol_ratio * abs(price_change)) / 2

    return {
        "ticker": ticker,
        "final_decision": {
            "action": summary['master']['action'],
            "confidence": summary['master']['confidence'],
            "reasoning": summary['master']['reasoning']
        },
        "scores": {
            "institutional": inst_score,
            "technical": summary['technical']['score'],
            "risk": summary['risk']['risk_level'],
            "sentiment": summary['sentiment']['action']
        },
        "agents": {
            "fii_momentum": {
                "fii_today": fii_today,
                "fii_30_day_avg": fii_avg,
                "ratio": round(ratio, 2),
                "signal": (
                    "BULLISH" if ratio > 2.0 else
                    "BEARISH" if ratio < 0.5 else
                    "NEUTRAL"
                )
            },
            "lofs_strategy": {
                "current_price": round(current_price, 2),
                "ma_20": round(ma_20, 2),
                "signal": "BUY" if current_price > ma_20 else "SELL"
            },
            "smart_money": {
                "previous": holdings_prev,
                "current": holdings_curr,
                "change": round(holdings_change, 1),
                "signal": "BUYING" if holdings_change > 0 else "SELLING"
            },
            "accumulation": {
                "support": round(support, 2),
                "distance_pct": round(((current - support) / current) * 100, 2)
            },
            "distribution": {
                "resistance": round(resistance, 2),
                "distance_pct": round(((resistance - current) / current) * 100, 2)
            },
            "breakout": {
                "volume_ratio": round(vol_ratio, 2),
                "signal": "BREAKOUT" if vol_ratio > 5 else "NORMAL"
            },
            "ifi": {
                "volume_ratio": round(vol_ratio, 2),
                "price_change_pct": round(price_change, 2),
                "ifi_value": round(ifi, 2)
            }
        }
    }
