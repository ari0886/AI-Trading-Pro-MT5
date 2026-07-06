"""
Fundamental Analysis Engine
Analyzes global news and economic events for forex market predictions.
"""

import requests
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import time

logger = logging.getLogger(__name__)


@dataclass
class NewsEvent:
    """Economic news event."""
    time: datetime
    currency: str
    country: str
    event: str
    impact: str  # High, Medium, Low
    previous: Optional[str] = None
    forecast: Optional[str] = None
    actual: Optional[str] = None


@dataclass
class FundamentalPrediction:
    """Fundamental analysis prediction result."""
    signal: str  # BUY, SELL, NEUTRAL
    confidence: float  # 0.0 to 1.0
    sentiment: str  # BULLISH, BEARISH, NEUTRAL
    currency_sentiments: Dict[str, str] = field(default_factory=dict)
    major_events: List[str] = field(default_factory=list)
    summary: str = ""


class FundamentalAnalyzer:
    """Fundamental analysis for forex trading."""
    
    # Currency sensitivity mapping
    CURRENCY_SENSITIVITY = {
        'USD': ['Non-Farm Payrolls', 'CPI', 'GDP', 'FOMC', 'Retail Sales', 'Employment'],
        'EUR': ['ECB Rate Decision', 'GDP', 'CPI', 'Employment'],
        'GBP': ['BoE Rate Decision', 'GDP', 'CPI', 'Employment'],
        'JPY': ['BoJ Rate Decision', 'GDP', 'CPI'],
        'XAU': ['USD', 'EUR', 'GBP', 'Interest Rates', 'Inflation'],
    }
    
    # High impact events per currency
    HIGH_IMPACT_EVENTS = {
        'USD': [
            'Non-Farm Payrolls', 'Unemployment Rate', 'CPI', 'PPI',
            'GDP', 'Retail Sales', 'FOMC Rate Decision', 'ISM Manufacturing',
            'Consumer Confidence', 'Housing Starts', 'Durable Goods Orders'
        ],
        'EUR': [
            'ECB Rate Decision', 'GDP', 'CPI', 'Employment Change',
            'Manufacturing PMI', 'Consumer Confidence'
        ],
        'GBP': [
            'BoE Rate Decision', 'GDP', 'CPI', 'Retail Sales',
            'Employment Change', 'Manufacturing PMI'
        ],
        'JPY': [
            'BoJ Rate Decision', 'GDP', 'CPI', 'Manufacturing PMI'
        ],
        'XAU': [
            'USD', 'EUR', 'GBP', 'Interest Rates', 'Inflation',
            'Non-Farm Payrolls', 'FOMC'
        ]
    }
    
    def __init__(self):
        self.news_cache: List[NewsEvent] = []
        self.last_fetch = None
        self.cache_duration = 300  # 5 minutes
        self.current_prediction: Optional[FundamentalPrediction] = None
        
    def fetch_calendar(self, weeks: int = 1) -> List[NewsEvent]:
        """
        Fetch economic calendar from various sources.
        
        Args:
            weeks: Number of weeks to fetch
            
        Returns:
            List of news events
        """
        # Check cache
        if (self.last_fetch and 
            time.time() - self.last_fetch < self.cache_duration and 
            self.news_cache):
            return self.news_cache
            
        events = []
        
        # Try to fetch from forex factory calendar API
        try:
            url = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                for item in data:
                    try:
                        event = NewsEvent(
                            time=datetime.fromisoformat(item.get('date', '').replace('Z', '+00:00')),
                            currency=item.get('country', ''),
                            country=item.get('country', ''),
                            event=item.get('title', ''),
                            impact=item.get('impact', 'Medium'),
                            previous=item.get('previous'),
                            forecast=item.get('forecast'),
                            actual=item.get('actual')
                        )
                        events.append(event)
                    except Exception as e:
                        logger.debug(f"Error parsing event: {e}")
                        
        except Exception as e:
            logger.warning(f"Could not fetch calendar: {e}")
            
        # Add sample high-impact events if none found (for demo)
        if not events:
            events = self._get_sample_events()
            
        self.news_cache = events
        self.last_fetch = time.time()
        
        return events
        
    def _get_sample_events(self) -> List[NewsEvent]:
        """Get sample events for demonstration."""
        now = datetime.now()
        return [
            NewsEvent(
                time=now + timedelta(hours=2),
                currency='USD',
                country='US',
                event='Non-Farm Payrolls',
                impact='High',
                previous='175K',
                forecast='180K'
            ),
            NewsEvent(
                time=now + timedelta(hours=4),
                currency='USD',
                country='US',
                event='Unemployment Rate',
                impact='High',
                previous='3.9%',
                forecast='3.8%'
            ),
            NewsEvent(
                time=now + timedelta(days=1),
                currency='EUR',
                country='EU',
                event='ECB Rate Decision',
                impact='High',
                previous='4.25%',
                forecast='4.25%'
            ),
            NewsEvent(
                time=now + timedelta(days=2),
                currency='GBP',
                country='UK',
                event='GDP',
                impact='High',
                previous='0.3%',
                forecast='0.2%'
            ),
        ]
        
    def analyze_news_impact(self) -> Dict[str, float]:
        """
        Analyze current news impact on currencies.
        
        Returns:
            Dictionary of currency impacts (-1 to 1, negative = bearish)
        """
        events = self.fetch_calendar()
        now = datetime.now()
        
        # Initialize impacts
        impacts = {currency: 0.0 for currency in self.CURRENCY_SENSITIVITY.keys()}
        event_counts = {currency: 0 for currency in self.CURRENCY_SENSITIVITY.keys()}
        
        for event in events:
            # Only consider events within 24 hours
            if abs((event.time - now).total_seconds()) > 86400:
                continue
                
            currency = event.currency
            if currency not in impacts:
                continue
                
            # Weight by impact
            if event.impact == 'High':
                weight = 1.0
            elif event.impact == 'Medium':
                weight = 0.5
            else:
                weight = 0.2
                
            event_counts[currency] += 1
            
            # Analyze based on event type
            event_upper = event.event.upper()
            
            # Positive indicators
            if any(kw in event_upper for kw in ['POSITIVE', 'BEATS', 'HIGHER', 'GROWTH', 'STRONG']):
                impacts[currency] += weight
            # Negative indicators
            elif any(kw in event_upper for kw in ['NEGATIVE', 'MISSES', 'LOWER', 'CONTRACTION', 'WEAK']):
                impacts[currency] -= weight
            # Rate decisions
            elif 'RATE' in event_upper and 'HIGHER' in event_upper:
                impacts[currency] += weight * 1.5
            elif 'RATE' in event_upper and 'LOWER' in event_upper:
                impacts[currency] -= weight * 1.5
            # Employment
            elif 'PAYROLL' in event_upper or 'EMPLOYMENT' in event_upper:
                impacts[currency] += weight * 0.8 if impacts[currency] >= 0 else impacts[currency] - weight * 0.8
            # GDP
            elif 'GDP' in event_upper:
                impacts[currency] += weight * 0.5
                
        # Normalize
        for currency in impacts:
            if event_counts[currency] > 0:
                impacts[currency] = max(-1, min(1, impacts[currency] / event_counts[currency]))
                
        return impacts
        
    def get_upcoming_high_impact(self, hours: int = 24) -> List[NewsEvent]:
        """Get upcoming high impact events."""
        events = self.fetch_calendar()
        now = datetime.now()
        
        high_impact = []
        for event in events:
            if event.impact == 'High':
                diff = (event.time - now).total_seconds() / 3600
                if 0 <= diff <= hours:
                    high_impact.append(event)
                    
        # Sort by time
        high_impact.sort(key=lambda x: x.time)
        return high_impact
        
    def analyze(self) -> FundamentalPrediction:
        """Perform comprehensive fundamental analysis."""
        events = self.fetch_calendar()
        impacts = self.analyze_news_impact()
        high_impact = self.get_upcoming_high_impact(24)
        
        # Determine overall signal
        xau_impact = impacts.get('XAU', 0)
        
        # USD is primary driver for gold
        usd_impact = impacts.get('USD', 0)
        
        # Gold inverse correlation with USD
        # Positive USD impact = negative for gold
        effective_impact = xau_impact - (usd_impact * 0.5)
        
        if effective_impact > 0.3:
            signal = "SELL"  # Positive = bearish for gold
            sentiment = "BEARISH"
            confidence = min(abs(effective_impact), 1.0) * 0.8
        elif effective_impact < -0.3:
            signal = "BUY"  # Negative = bullish for gold
            sentiment = "BULLISH"
            confidence = min(abs(effective_impact), 1.0) * 0.8
        else:
            signal = "NEUTRAL"
            sentiment = "NEUTRAL"
            confidence = 0.3
            
        # Build currency sentiments
        currency_sentiments = {}
        for currency, impact in impacts.items():
            if impact > 0.2:
                currency_sentiments[currency] = "BULLISH"
            elif impact < -0.2:
                currency_sentiments[currency] = "BEARISH"
            else:
                currency_sentiments[currency] = "NEUTRAL"
                
        # Build major events list
        major_events = []
        for event in high_impact[:5]:
            time_str = event.time.strftime("%H:%M")
            major_events.append(f"[{time_str}] {event.currency}: {event.event} ({event.impact})")
            
        # Build summary
        summary_parts = []
        if high_impact:
            summary_parts.append(f"{len(high_impact)} High Impact events in next 24h")
        else:
            summary_parts.append("No high impact events in next 24h")
            
        if usd_impact > 0.3:
            summary_parts.append("Strong USD - Negative for Gold")
        elif usd_impact < -0.3:
            summary_parts.append("Weak USD - Positive for Gold")
            
        if usd_impact > 0:
            summary_parts.append(f"USD Sentiment: BULLISH ({usd_impact:.2f})")
        else:
            summary_parts.append(f"USD Sentiment: BEARISH ({usd_impact:.2f})")
            
        self.current_prediction = FundamentalPrediction(
            signal=signal,
            confidence=confidence,
            sentiment=sentiment,
            currency_sentiments=currency_sentiments,
            major_events=major_events,
            summary=" | ".join(summary_parts)
        )
        
        return self.current_prediction
        
    def is_trading_paused(self) -> tuple:
        """
        Check if trading should be paused due to news.
        
        Returns:
            (should_pause: bool, reason: str)
        """
        events = self.fetch_calendar()
        now = datetime.now()
        
        for event in events:
            if event.impact != 'High':
                continue
                
            # Pause 30 minutes before and after
            minutes_diff = (event.time - now).total_seconds() / 60
            
            if -30 <= minutes_diff <= 30:
                return True, f"High Impact: {event.event} ({event.currency})"
                
        return False, ""
        
    def get_market_status(self) -> str:
        """
        Get current market session status.
        
        Returns:
            Session status string
        """
        now = datetime.now()
        hour = now.hour
        
        # UTC hours
        if 0 <= hour < 7:
            return "🌙 Asian Session"
        elif 7 <= hour < 12:
            return "🌅 London Session"
        elif 12 <= hour < 17:
            return "☀️ New York Session"
        elif 17 <= hour < 21:
            return "🌆 London/NY Overlap"
        else:
            return "🌙 Market Closed"


def fetch_news_headlines() -> List[Dict[str, Any]]:
    """Fetch latest forex news headlines."""
    headlines = []
    
    try:
        # Using a free news API
        url = "https://newsdata.io/api/1/news?apikey=pub_demo&q=forex%20USD&language=en"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for article in data.get('results', [])[:10]:
                headlines.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'pubDate': article.get('pubDate', ''),
                    'source': article.get('source_id', '')
                })
    except Exception as e:
        logger.warning(f"Could not fetch news: {e}")
        
    return headlines


def analyze_currency_strength() -> Dict[str, float]:
    """
    Analyze relative currency strength.
    
    Returns:
        Dictionary of currency strength scores
    """
    # This would typically use actual price data
    # For now, return neutral values
    return {
        'USD': 0.0,
        'EUR': 0.0,
        'GBP': 0.0,
        'JPY': 0.0,
        'CHF': 0.0,
        'AUD': 0.0,
        'CAD': 0.0,
        'NZD': 0.0,
    }
