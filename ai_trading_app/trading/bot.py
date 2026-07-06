"""
AI Trading Bot Module
Integrates with the existing AI_mtc_spp1.py trading logic.
"""

import time
import logging
import threading
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import numpy as np
import pandas as pd

# Try to import MetaTrader5, but handle if not available
MT5_AVAILABLE = False
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    mt5 = None

from .mt5_connector import MT5Connector, get_connector
from ..analysis.technical import TechnicalAnalyzer
from ..analysis.fundamental import FundamentalAnalyzer

logger = logging.getLogger(__name__)


@dataclass
class BotConfig:
    """Bot configuration."""
    symbol: str = "XAUUSD"
    lot_awal: float = 0.01
    max_level: int = 9
    jarak_averaging: float = 1.70
    min_candle_delay: int = 240
    batas_margin_max: float = 0.7
    max_equity_loss_pct: float = 50.0
    target_profit_harian: float = 50.0
    magic_number: int = 12345
    max_spread_pips: float = 500
    use_news_filter: bool = True
    use_trailing_stop: bool = True
    ts_trigger_atr_mult: float = 2.0
    ts_dist_atr_mult: float = 1.0


class TradingBot:
    """AI Trading Bot."""
    
    def __init__(self, config: BotConfig = None):
        self.config = config or BotConfig()
        self.connector = get_connector()
        self.tech_analyzer = TechnicalAnalyzer()
        self.fund_analyzer = FundamentalAnalyzer()
        
        self.running = False
        self.thread: Optional[threading.Thread] = None
        
        # State tracking
        self.waktu_candle_terakhir_entry = 0
        self.saldo_awal_hari = 0.0
        self.target_saldo = 0.0
        self.waktu_retrain_terakhir = time.time()
        
        # Callbacks for UI updates
        self.on_update = None
        self.on_trade = None
        self.on_error = None
        
    def start(self):
        """Start the trading bot."""
        if self.running:
            logger.warning("Bot is already running")
            return
            
        if not self.connector.connected:
            if not self.connector.connect():
                logger.error("Failed to connect to MT5")
                if self.on_error:
                    self.on_error("Failed to connect to MT5")
                return
                
        self.running = True
        
        # Initialize daily target
        account_info = self.connector.get_account_info()
        if account_info:
            self.saldo_awal_hari = account_info.balance
            self.target_saldo = self.saldo_awal_hari * (1 + self.config.target_profit_harian / 100)
            
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        
        logger.info("Trading bot started")
        
    def stop(self):
        """Stop the trading bot."""
        self.running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=5)
        logger.info("Trading bot stopped")
        
    def _run_loop(self):
        """Main trading loop."""
        logger.info("Trading loop started")
        
        waktu_print_terakhir = time.time()
        
        try:
            while self.running:
                try:
                    # Get account info
                    account = self.connector.get_account_info()
                    if not account:
                        time.sleep(5)
                        continue
                        
                    saldo_sekarang = account.balance
                    margin_sekarang = account.margin
                    equity = account.equity
                    
                    # Check daily target
                    if saldo_sekarang >= self.target_saldo:
                        self._close_all_positions("TARGET HARIAN TERCAPAI")
                        break
                        
                    # Check equity loss
                    equity_loss_pct = ((saldo_sekarang - equity) / saldo_sekarang * 100) if saldo_sekarang > 0 else 0
                    if equity_loss_pct >= self.config.max_equity_loss_pct:
                        self._close_all_positions("CUTLOSS EKUITAS")
                        time.sleep(300)
                        continue
                        
                    # Check news filter
                    if self.config.use_news_filter:
                        should_pause, reason = self.fund_analyzer.is_trading_paused()
                        if should_pause:
                            if time.time() - waktu_print_terakhir > 60:
                                logger.warning(f"[NEWS ALERT] {reason}. Bot tidur sementara!")
                                waktu_print_terakhir = time.time()
                            time.sleep(30)
                            continue
                            
                    # Get current data
                    tick = self.connector.get_tick(self.config.symbol)
                    if not tick:
                        time.sleep(1)
                        continue
                        
                    # Get rates for technical analysis
                    timeframe = mt5.TIMEFRAME_H1 if MT5_AVAILABLE else 1
                    rates = self.connector.get_rates(self.config.symbol, timeframe, count=100)
                    if rates is not None:
                        self.tech_analyzer.load_data(rates)
                        tech_prediction = self.tech_analyzer.analyze()
                        
                        if self.on_update:
                            self.on_update({
                                'type': 'technical',
                                'prediction': tech_prediction
                            })
                    
                    # Check positions
                    positions = self.connector.get_positions(self.config.symbol)
                    jumlah_posisi = len(positions)
                    
                    if jumlah_posisi == 0:
                        # No positions - check for entry signals
                        # For now, we'll use the technical analysis result
                        if self.tech_analyzer.last_prediction:
                            pred = self.tech_analyzer.last_prediction
                            
                            if pred.signal == "BUY" and pred.confidence >= 0.55:
                                self._open_position("BUY", self.config.lot_awal, "TREND")
                            elif pred.signal == "SELL" and pred.confidence >= 0.55:
                                self._open_position("SELL", self.config.lot_awal, "TREND")
                            else:
                                if time.time() - waktu_print_terakhir > 15:
                                    logger.info(f"[{time.strftime('%H:%M:%S')}] Standby | {pred.summary}")
                                    waktu_print_terakhir = time.time()
                    else:
                        # Has positions - manage them
                        self._manage_positions(positions, tick)
                        
                except Exception as e:
                    logger.error(f"[ERROR] Loop: {e}")
                    if self.on_error:
                        self.on_error(str(e))
                    time.sleep(5)
                    
                time.sleep(1)
                
        except KeyboardInterrupt:
            self._close_all_positions("Program dihentikan")
        finally:
            self.running = False
            
    def _open_position(self, direction: str, lot: float, mode: str) -> bool:
        """Open a new position."""
        try:
            # Check spread
            symbol_info = self.connector.get_symbol_info(self.config.symbol)
            if symbol_info and symbol_info['spread'] > self.config.max_spread_pips:
                logger.warning(f"Spread too high: {symbol_info['spread']}")
                return False
                
            # Calculate safe lot
            account = self.connector.get_account_info()
            if account:
                lot = self.connector.calculate_lot_size(
                    self.config.symbol,
                    account.balance,
                    risk_percent=2.0,  # 2% risk per trade
                    stop_loss_pips=50  # 50 pips SL
                )
                
            # Get price
            if MT5_AVAILABLE:
                price = mt5.symbol_info(self.config.symbol).ask if direction == "BUY" else mt5.symbol_info(self.config.symbol).bid
            else:
                symbol_info = self.connector.get_symbol_info(self.config.symbol)
                price = symbol_info['ask'] if direction == "BUY" else symbol_info['bid'] if symbol_info else 0
            
            # Open order
            ticket = self.connector.open_order(
                symbol=self.config.symbol,
                order_type=direction,
                volume=lot,
                price=price,
                magic=self.config.magic_number,
                comment=f"AI_{mode}"
            )
            
            if ticket:
                logger.info(f"Position opened: {direction} {lot} lots at {price}")
                if self.on_trade:
                    self.on_trade({
                        'action': 'OPEN',
                        'direction': direction,
                        'lot': lot,
                        'price': price,
                        'ticket': ticket
                    })
                return True
                
        except Exception as e:
            logger.error(f"Error opening position: {e}")
        return False
        
    def _manage_positions(self, positions, tick):
        """Manage existing positions."""
        if not positions:
            return
            
        # Calculate totals
        total_lot = sum(p.volume for p in positions)
        total_profit = sum(p.profit for p in positions)
        posisi_terakhir = positions[-1]
        
        # Trailing stop
        if self.config.use_trailing_stop:
            self._update_trailing_stop(positions, tick)
            
        # Check for averaging
        if len(positions) < self.config.max_level:
            jarak = (tick['bid'] - posisi_terakhir.price_open) if posisi_terakhir.type == 0 else (posisi_terakhir.price_open - tick['ask'])
            
            if jarak >= self.config.jarak_averaging:
                # Calculate new lot
                lot_baru = min(posisi_terakhir.volume * 1.5, 1.0)
                direction = "BUY" if posisi_terakhir.type == 0 else "SELL"
                self._open_position(direction, lot_baru, "AVERAGING")
                
    def _update_trailing_stop(self, positions, tick):
        """Update trailing stop for positions."""
        try:
            for pos in positions:
                if pos.magic != self.config.magic_number:
                    continue
                    
                symbol_info = self.connector.get_symbol_info(pos.symbol)
                if not symbol_info:
                    continue
                    
                atr = symbol_info.get('atr', 2.0)  # Use spread as fallback ATR
                
                if pos.type == 0:  # BUY
                    new_sl = tick['bid'] - (atr * self.config.ts_dist_atr_mult)
                    if pos.price_open < new_sl:  # Only trail if profitable
                        pass  # Would modify SL here
                else:  # SELL
                    new_sl = tick['ask'] + (atr * self.config.ts_dist_atr_mult)
                    if pos.price_open > new_sl:  # Only trail if profitable
                        pass  # Would modify SL here
                        
        except Exception as e:
            logger.error(f"Error updating trailing stop: {e}")
            
    def _close_all_positions(self, reason: str):
        """Close all positions."""
        closed = self.connector.close_all_positions(self.config.symbol)
        logger.info(f"Closed {closed} positions: {reason}")
        if self.on_trade:
            self.on_trade({
                'action': 'CLOSE_ALL',
                'reason': reason,
                'count': closed
            })
            
    def get_status(self) -> Dict[str, Any]:
        """Get current bot status."""
        return {
            'running': self.running,
            'symbol': self.config.symbol,
            'positions': len(self.connector.get_positions(self.config.symbol)),
            'daily_target': self.target_saldo,
            'saldo_awal': self.saldo_awal_hari,
        }
