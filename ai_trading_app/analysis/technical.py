"""
Technical Analysis Engine
Calculates technical indicators and generates predictions from chart data.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TechnicalPrediction:
    """Technical analysis prediction result."""
    signal: str  # BUY, SELL, NEUTRAL
    confidence: float  # 0.0 to 1.0
    trend: str  # UP, DOWN, SIDEWAYS
    momentum: str  # STRONG, WEAK
    summary: str
    indicators: Dict[str, Any]


class TechnicalAnalyzer:
    """Technical analysis calculator."""
    
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.last_prediction: Optional[TechnicalPrediction] = None
        
    def load_data(self, df: pd.DataFrame):
        """Load price data for analysis."""
        self.df = df.copy()
        self._calculate_all_indicators()
        
    def _calculate_all_indicators(self):
        """Calculate all technical indicators."""
        if self.df is None or len(self.df) < 50:
            return
            
        df = self.df
        
        # Simple Moving Averages
        df['SMA_20'] = df['close'].rolling(20).mean()
        df['SMA_50'] = df['close'].rolling(50).mean()
        
        # Exponential Moving Averages
        df['EMA_9'] = df['close'].ewm(span=9, adjust=False).mean()
        df['EMA_21'] = df['close'].ewm(span=21, adjust=False).mean()
        
        # MACD
        ema_12 = df['close'].ewm(span=12, adjust=False).mean()
        ema_26 = df['close'].ewm(span=26, adjust=False).mean()
        df['MACD'] = ema_12 - ema_26
        df['MACD_signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
        df['MACD_histogram'] = df['MACD'] - df['MACD_signal']
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / (loss + 1e-9)
        df['RSI'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands
        df['BB_middle'] = df['close'].rolling(20).mean()
        bb_std = df['close'].rolling(20).std()
        df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
        df['BB_lower'] = df['BB_middle'] - (bb_std * 2)
        df['BB_width'] = (df['BB_upper'] - df['BB_lower']) / df['BB_middle']
        df['BB_percent'] = (df['close'] - df['BB_lower']) / (df['BB_upper'] - df['BB_lower'] + 1e-9)
        
        # ATR
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        tr = pd.DataFrame({'hl': high_low, 'hc': high_close, 'lc': low_close}).max(axis=1)
        df['ATR'] = tr.rolling(14).mean()
        
        # ADX
        up_move = df['high'].diff()
        down_move = df['low'].shift(1) - df['low']
        plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
        plus_di = 100 * (pd.Series(plus_dm).rolling(14).mean() / (df['ATR'] + 1e-9))
        minus_di = 100 * (pd.Series(minus_dm).rolling(14).mean() / (df['ATR'] + 1e-9))
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di + 1e-9)
        df['ADX'] = dx.rolling(14).mean()
        df['+DI'] = plus_di
        df['-DI'] = minus_di
        
        # VWAP
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        df['VWAP'] = (typical_price * df['tick_volume']).cumsum() / df['tick_volume'].cumsum()
        
        # Stochastic
        low_14 = df['low'].rolling(14).min()
        high_14 = df['high'].rolling(14).max()
        df['Stoch_K'] = 100 * (df['close'] - low_14) / (high_14 - low_14 + 1e-9)
        df['Stoch_D'] = df['Stoch_K'].rolling(3).mean()
        
        # Price momentum
        df['Momentum'] = df['close'].pct_change(10)
        df['ROC'] = (df['close'] - df['close'].shift(10)) / (df['close'].shift(10) + 1e-9) * 100
        
        # Support/Resistance detection
        df['Support'] = df['low'].rolling(20).min()
        df['Resistance'] = df['high'].rolling(20).max()
        
        self.df = df
        
    def get_current_values(self) -> Dict[str, Any]:
        """Get current indicator values."""
        if self.df is None or len(self.df) < 2:
            return {}
            
        row = self.df.iloc[-1]
        prev = self.df.iloc[-2]
        
        return {
            'close': row['close'],
            'open': row['open'],
            'high': row['high'],
            'low': row['low'],
            'volume': row.get('tick_volume', 0),
            'rsi': row.get('RSI', 50),
            'macd': row.get('MACD', 0),
            'macd_signal': row.get('MACD_signal', 0),
            'macd_histogram': row.get('MACD_histogram', 0),
            'ema_9': row.get('EMA_9', row['close']),
            'ema_21': row.get('EMA_21', row['close']),
            'sma_20': row.get('SMA_20', row['close']),
            'sma_50': row.get('SMA_50', row['close']),
            'bb_upper': row.get('BB_upper', row['close']),
            'bb_lower': row.get('BB_lower', row['close']),
            'bb_percent': row.get('BB_percent', 0.5),
            'atr': row.get('ATR', 0),
            'adx': row.get('ADX', 0),
            'plus_di': row.get('+DI', 0),
            'minus_di': row.get('-DI', 0),
            'vwap': row.get('VWAP', row['close']),
            'stoch_k': row.get('Stoch_K', 50),
            'stoch_d': row.get('Stoch_D', 50),
            'momentum': row.get('Momentum', 0),
            'roc': row.get('ROC', 0),
            'support': row.get('Support', row['low']),
            'resistance': row.get('Resistance', row['high']),
        }
        
    def analyze(self) -> TechnicalPrediction:
        """Perform comprehensive technical analysis and return prediction."""
        if self.df is None or len(self.df) < 50:
            return TechnicalPrediction(
                signal="NEUTRAL",
                confidence=0.0,
                trend="SIDEWAYS",
                momentum="WEAK",
                summary="Insufficient data for analysis",
                indicators={}
            )
            
        indicators = self.get_current_values()
        signals = []
        confidence_scores = []
        
        # RSI Analysis
        rsi = indicators['rsi']
        if rsi < 30:
            signals.append(("BUY", 0.7, f"RSI Oversold: {rsi:.1f}"))
        elif rsi > 70:
            signals.append(("SELL", 0.7, f"RSI Overbought: {rsi:.1f}"))
        else:
            signals.append(("NEUTRAL", 0.3, f"RSI Neutral: {rsi:.1f}"))
            
        # MACD Analysis
        macd = indicators['macd']
        macd_signal = indicators['macd_signal']
        macd_hist = indicators['macd_histogram']
        
        if macd > macd_signal and macd_hist > 0:
            if macd_hist > macd_signal * 0.1:
                signals.append(("BUY", 0.75, "MACD Bullish Crossover"))
            else:
                signals.append(("BUY", 0.6, "MACD Above Signal"))
        elif macd < macd_signal and macd_hist < 0:
            if abs(macd_hist) > abs(macd_signal * 0.1):
                signals.append(("SELL", 0.75, "MACD Bearish Crossover"))
            else:
                signals.append(("SELL", 0.6, "MACD Below Signal"))
        else:
            signals.append(("NEUTRAL", 0.3, "MACD Neutral"))
            
        # EMA Crossover Analysis
        ema_9 = indicators['ema_9']
        ema_21 = indicators['ema_21']
        close = indicators['close']
        
        if ema_9 > ema_21:
            signals.append(("BUY", 0.65, "EMA 9 > EMA 21 (Golden Cross)"))
        elif ema_9 < ema_21:
            signals.append(("SELL", 0.65, "EMA 9 < EMA 21 (Death Cross)"))
        else:
            signals.append(("NEUTRAL", 0.3, "EMA Neutral"))
            
        # Trend analysis with SMA
        sma_20 = indicators['sma_20']
        sma_50 = indicators['sma_50']
        
        if close > sma_20 > sma_50:
            signals.append(("BUY", 0.7, "Price Above Major Moving Averages"))
        elif close < sma_20 < sma_50:
            signals.append(("SELL", 0.7, "Price Below Major Moving Averages"))
        elif close > sma_20:
            signals.append(("BUY", 0.5, "Price Above SMA 20"))
        elif close < sma_20:
            signals.append(("SELL", 0.5, "Price Below SMA 20"))
            
        # ADX Trend Strength
        adx = indicators['adx']
        plus_di = indicators['plus_di']
        minus_di = indicators['minus_di']
        
        if adx > 25:
            if plus_di > minus_di:
                signals.append(("BUY", 0.6, f"Strong Uptrend (ADX: {adx:.1f})"))
            else:
                signals.append(("SELL", 0.6, f"Strong Downtrend (ADX: {adx:.1f})"))
        else:
            signals.append(("NEUTRAL", 0.4, f"Weak Trend (ADX: {adx:.1f})"))
            
        # Bollinger Bands
        bb_percent = indicators['bb_percent']
        if bb_percent < 0.2:
            signals.append(("BUY", 0.6, "Near Lower Bollinger Band"))
        elif bb_percent > 0.8:
            signals.append(("SELL", 0.6, "Near Upper Bollinger Band"))
        else:
            signals.append(("NEUTRAL", 0.3, "Mid Bollinger Band"))
            
        # Stochastic
        stoch_k = indicators['stoch_k']
        stoch_d = indicators['stoch_d']
        
        if stoch_k < 20 and stoch_d < 20:
            signals.append(("BUY", 0.5, "Stochastic Oversold"))
        elif stoch_k > 80 and stoch_d > 80:
            signals.append(("SELL", 0.5, "Stochastic Overbought"))
        elif stoch_k > stoch_d and stoch_k < 50:
            signals.append(("BUY", 0.4, "Stochastic Rising"))
        elif stoch_k < stoch_d and stoch_k > 50:
            signals.append(("SELL", 0.4, "Stochastic Falling"))
            
        # VWAP
        vwap = indicators['vwap']
        vwap_distance = (close - vwap) / vwap * 100
        
        if vwap_distance > 0.1:
            signals.append(("BUY", 0.55, f"Above VWAP (+{vwap_distance:.2f}%)"))
        elif vwap_distance < -0.1:
            signals.append(("SELL", 0.55, f"Below VWAP ({vwap_distance:.2f}%)"))
        else:
            signals.append(("NEUTRAL", 0.3, f"Near VWAP ({vwap_distance:.2f}%)"))
            
        # Calculate overall signal and confidence
        buy_score = sum(s[1] for s in signals if s[0] == "BUY")
        sell_score = sum(s[1] for s in signals if s[0] == "SELL")
        neutral_score = sum(s[1] for s in signals if s[0] == "NEUTRAL")
        
        total_possible = len(signals) * 1.0
        
        # Determine trend
        if adx > 25:
            trend = "UP" if plus_di > minus_di else "DOWN"
        else:
            trend = "SIDEWAYS"
            
        # Determine momentum
        if adx > 40:
            momentum = "STRONG"
        elif adx > 20:
            momentum = "MODERATE"
        else:
            momentum = "WEAK"
            
        # Final signal determination
        if buy_score > sell_score * 1.2:
            final_signal = "BUY"
            confidence = min(buy_score / total_possible, 0.95)
        elif sell_score > buy_score * 1.2:
            final_signal = "SELL"
            confidence = min(sell_score / total_possible, 0.95)
        else:
            final_signal = "NEUTRAL"
            confidence = neutral_score / total_possible
            
        # Build summary
        bullish_count = sum(1 for s in signals if s[0] == "BUY")
        bearish_count = sum(1 for s in signals if s[0] == "SELL")
        
        summary_parts = []
        if bullish_count > bearish_count:
            summary_parts.append(f"Bullish signals: {bullish_count}/{len(signals)}")
        elif bearish_count > bullish_count:
            summary_parts.append(f"Bearish signals: {bearish_count}/{len(signals)}")
        else:
            summary_parts.append(f"Balanced signals: {bullish_count} vs {bearish_count}")
            
        summary_parts.append(f"Trend: {trend}")
        summary_parts.append(f"Momentum: {momentum}")
        summary_parts.append(f"ADX: {adx:.1f}, RSI: {rsi:.1f}")
        
        self.last_prediction = TechnicalPrediction(
            signal=final_signal,
            confidence=confidence,
            trend=trend,
            momentum=momentum,
            summary=" | ".join(summary_parts),
            indicators=indicators
        )
        
        return self.last_prediction
        
    def get_chart_patterns(self) -> list:
        """Detect common chart patterns."""
        if self.df is None or len(self.df) < 20:
            return []
            
        patterns = []
        
        # Simple pattern detection
        last_5 = self.df.tail(5)
        last_20 = self.df.tail(20)
        
        # Check for engulfing patterns
        if len(last_5) >= 3:
            c1, c2, c3 = last_5.iloc[-3], last_5.iloc[-2], last_5.iloc[-1]
            
            # Bullish engulfing
            if c2['close'] < c2['open'] and c3['close'] > c3['open']:
                if c3['close'] > c2['open'] and c3['open'] < c2['close']:
                    patterns.append("Bullish Engulfing")
                    
            # Bearish engulfing
            if c2['close'] > c2['open'] and c3['close'] < c3['open']:
                if c3['close'] < c2['open'] and c3['open'] > c2['close']:
                    patterns.append("Bearish Engulfing")
                    
        # Check for doji
        if len(last_5) >= 1:
            last = last_5.iloc[-1]
            body = abs(last['close'] - last['open'])
            total_range = last['high'] - last['low']
            
            if total_range > 0 and body / total_range < 0.2:
                patterns.append("Doji (Indecision)")
                
        # Higher highs / Higher lows
        if len(last_20) >= 10:
            recent_highs = last_20['high'].rolling(5).max()
            recent_lows = last_20['low'].rolling(5).min()
            
            if recent_highs.iloc[-1] > recent_highs.iloc[-5]:
                patterns.append("Higher Highs (Uptrend)")
            if recent_lows.iloc[-1] > recent_lows.iloc[-5]:
                patterns.append("Higher Lows (Uptrend)")
                
        return patterns
        
    def get_support_resistance(self) -> Tuple[float, float, float]:
        """Get current support, resistance levels and pivot."""
        if self.df is None or len(self.df) < 20:
            return 0, 0, 0
            
        indicators = self.get_current_values()
        
        support = indicators['support']
        resistance = indicators['resistance']
        close = indicators['close']
        
        return support, resistance, close


def calculate_indicators(df: pd.DataFrame) -> Dict[str, Any]:
    """Convenience function to calculate all indicators."""
    analyzer = TechnicalAnalyzer()
    analyzer.load_data(df)
    return analyzer.get_current_values()


def get_prediction(df: pd.DataFrame) -> TechnicalPrediction:
    """Convenience function to get technical prediction."""
    analyzer = TechnicalAnalyzer()
    analyzer.load_data(df)
    return analyzer.analyze()
