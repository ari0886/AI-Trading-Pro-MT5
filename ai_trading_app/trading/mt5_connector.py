"""
MetaTrader 5 Connection Manager
Handles all MT5 related operations.
"""

import time
import logging
from typing import Optional, Dict, List, Tuple, Any
from dataclasses import dataclass
from datetime import datetime
import pandas as pd
import numpy as np

# Try to import MetaTrader5, but handle if not available
MT5_AVAILABLE = False
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    mt5 = None
    logger = logging.getLogger(__name__)

logger = logging.getLogger(__name__)


@dataclass
class AccountInfo:
    """Account information container."""
    login: int
    balance: float
    equity: float
    margin: float
    margin_level: float
    currency: str
    company: str
    server: str


@dataclass
class PositionInfo:
    """Position information container."""
    ticket: int
    symbol: str
    type: int  # 0 = BUY, 1 = SELL
    volume: float
    price_open: float
    price_current: float
    profit: float
    magic: int
    comment: str
    time_open: datetime


class MT5Connector:
    """MetaTrader 5 connection manager."""
    
    def __init__(self):
        self.connected = False
        self.terminal_info = None
        self.account_info = None
        self.last_error = None
        
    def connect(self, path: str = None) -> bool:
        """
        Connect to MetaTrader 5 terminal.
        
        Args:
            path: Optional path to MT5 terminal executable
            
        Returns:
            bool: True if connected successfully
        """
        if not MT5_AVAILABLE:
            logger.warning("MetaTrader5 module not installed. Install with: pip install MetaTrader5")
            self.last_error = "MetaTrader5 not installed"
            return False
            
        try:
            if not mt5.initialize(path=path):
                self.last_error = mt5.last_error()
                logger.error(f"MT5 initialization failed: {self.last_error}")
                return False
            
            self.connected = True
            self.terminal_info = mt5.terminal_info()
            self.account_info = mt5.account_info()
            
            logger.info(f"Connected to MT5: Server={self.account_info.server}, "
                       f"Account={self.account_info.login}, "
                       f"Balance={self.account_info.balance}")
            return True
            
        except Exception as e:
            logger.error(f"MT5 connection error: {e}")
            self.last_error = str(e)
            return False
    
    def disconnect(self):
        """Disconnect from MetaTrader 5."""
        if self.connected and MT5_AVAILABLE:
            mt5.shutdown()
            self.connected = False
            logger.info("Disconnected from MT5")
    
    def get_account_info(self) -> Optional[AccountInfo]:
        """Get current account information."""
        if not self.connected or not MT5_AVAILABLE:
            return None
            
        try:
            info = mt5.account_info()
            if info:
                return AccountInfo(
                    login=info.login,
                    balance=info.balance,
                    equity=info.equity,
                    margin=info.margin,
                    margin_level=info.margin_level if info.margin > 0 else 0,
                    currency=info.currency,
                    company=info.company,
                    server=info.server
                )
        except Exception as e:
            logger.error(f"Error getting account info: {e}")
        return None
    
    def get_positions(self, symbol: str = None) -> List[PositionInfo]:
        """
        Get open positions.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of PositionInfo objects
        """
        if not self.connected or not MT5_AVAILABLE:
            return []
            
        try:
            if symbol:
                positions = mt5.positions_get(symbol=symbol)
            else:
                positions = mt5.positions_get()
            
            if not positions:
                return []
            
            return [
                PositionInfo(
                    ticket=p.ticket,
                    symbol=p.symbol,
                    type=p.type,
                    volume=p.volume,
                    price_open=p.price_open,
                    price_current=p.price_current,
                    profit=p.profit,
                    magic=p.magic,
                    comment=p.comment,
                    time_open=datetime.fromtimestamp(p.time)
                )
                for p in positions
            ]
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get symbol information."""
        if not self.connected or not MT5_AVAILABLE:
            return None
            
        try:
            info = mt5.symbol_info(symbol)
            if info:
                return {
                    'symbol': info.name,
                    'bid': info.bid,
                    'ask': info.ask,
                    'last': info.last,
                    'spread': info.spread,
                    'digits': info.digits,
                    'volume_min': info.volume_min,
                    'volume_max': info.volume_max,
                    'volume_step': info.volume_step,
                    'tick_value': info.trade_tick_value,
                    'tick_size': info.trade_tick_size,
                }
        except Exception as e:
            logger.error(f"Error getting symbol info: {e}")
        return None
    
    def get_tick(self, symbol: str) -> Optional[Dict[str, float]]:
        """Get current tick for symbol."""
        if not self.connected or not MT5_AVAILABLE:
            return None
            
        try:
            tick = mt5.symbol_info_tick(symbol)
            if tick:
                return {
                    'bid': tick.bid,
                    'ask': tick.ask,
                    'last': tick.last,
                    'volume': tick.volume,
                    'time': datetime.fromtimestamp(tick.time)
                }
        except Exception as e:
            logger.error(f"Error getting tick: {e}")
        return None
    
    def get_rates(self, symbol: str, timeframe: int, count: int = 100) -> Optional[pd.DataFrame]:
        """
        Get historical rates (OHLC) data.
        
        Args:
            symbol: Trading symbol
            timeframe: MT5 timeframe constant
            count: Number of bars to retrieve
            
        Returns:
            DataFrame with OHLC data
        """
        if not self.connected or not MT5_AVAILABLE:
            return None
            
        try:
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
            if rates is not None and len(rates) > 0:
                df = pd.DataFrame(rates)
                df['time_dt'] = pd.to_datetime(df['time'], unit='s')
                return df
        except Exception as e:
            logger.error(f"Error getting rates: {e}")
        return None
    
    def calculate_lot_size(self, symbol: str, balance: float, risk_percent: float,
                          stop_loss_pips: float) -> float:
        """
        Calculate safe lot size based on account balance and risk.
        
        Args:
            symbol: Trading symbol
            balance: Account balance
            risk_percent: Risk percentage (0-100)
            stop_loss_pips: Stop loss distance in pips
            
        Returns:
            Calculated lot size
        """
        if not MT5_AVAILABLE:
            return 0.01
            
        try:
            symbol_info = mt5.symbol_info(symbol)
            if not symbol_info:
                return 0.01
            
            # Get tick value and size
            tick_value = symbol_info.trade_tick_value
            tick_size = symbol_info.trade_tick_size
            
            # Calculate pip value (for forex, pip is usually 0.0001 or 0.01 for JPY)
            if symbol_info.digits <= 3:
                pip_size = 0.01
            else:
                pip_size = 0.0001
            
            # Risk amount in account currency
            risk_amount = balance * (risk_percent / 100)
            
            # Calculate lot size
            if stop_loss_pips > 0 and tick_value > 0:
                pip_value = tick_value * (pip_size / tick_size)
                lot_size = risk_amount / (stop_loss_pips * pip_value)
            else:
                lot_size = 0.01
            
            # Apply symbol constraints
            lot_size = max(lot_size, symbol_info.volume_min)
            lot_size = min(lot_size, symbol_info.volume_max)
            
            # Round to lot step
            lot_step = symbol_info.volume_step
            lot_size = round(lot_size / lot_step) * lot_step
            
            return lot_size
            
        except Exception as e:
            logger.error(f"Error calculating lot size: {e}")
            return 0.01
    
    def open_order(self, symbol: str, order_type: str, volume: float,
                   price: float = 0, sl: float = 0, tp: float = 0,
                   magic: int = 0, comment: str = "") -> Optional[int]:
        """
        Open a new order.
        
        Args:
            symbol: Trading symbol
            order_type: 'BUY' or 'SELL'
            volume: Lot size
            price: Order price (0 for market)
            sl: Stop loss price
            tp: Take profit price
            magic: Magic number
            comment: Order comment
            
        Returns:
            Ticket number if successful, None otherwise
        """
        if not self.connected or not MT5_AVAILABLE:
            return None
            
        try:
            order_type_mt5 = mt5.ORDER_TYPE_BUY if order_type == 'BUY' else mt5.ORDER_TYPE_SELL
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type_mt5,
                "price": price,
                "sl": sl,
                "tp": tp,
                "deviation": 10,
                "magic": magic,
                "comment": comment,
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_FOK,
            }
            
            result = mt5.order_send(request)
            
            if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                logger.info(f"Order opened: Ticket={result.order}, Symbol={symbol}, "
                           f"Type={order_type}, Volume={volume}")
                return result.order
            else:
                logger.error(f"Order failed: {result.comment if result else 'Unknown error'}")
                return None
                
        except Exception as e:
            logger.error(f"Error opening order: {e}")
            return None
    
    def close_position(self, ticket: int, volume: float = 0) -> bool:
        """
        Close a position.
        
        Args:
            ticket: Position ticket
            volume: Volume to close (0 = close all)
            
        Returns:
            True if successful
        """
        if not self.connected or not MT5_AVAILABLE:
            return False
            
        try:
            positions = mt5.positions_get(ticket=ticket)
            if not positions:
                logger.warning(f"Position {ticket} not found")
                return False
            
            pos = positions[0]
            order_type = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": pos.symbol,
                "volume": volume if volume > 0 else pos.volume,
                "type": order_type,
                "position": ticket,
                "price": mt5.symbol_info(pos.symbol).bid if order_type == mt5.ORDER_TYPE_BUY 
                         else mt5.symbol_info(pos.symbol).ask,
                "deviation": 10,
                "magic": pos.magic,
                "comment": "Closed by AI Trading App",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_FOK,
            }
            
            result = mt5.order_send(request)
            
            if result and result.retcode == mt5.TRADE_RETCODE_DONE:
                logger.info(f"Position {ticket} closed successfully")
                return True
            else:
                logger.error(f"Failed to close position {ticket}: {result.comment if result else 'Unknown'}")
                return False
                
        except Exception as e:
            logger.error(f"Error closing position: {e}")
            return False
    
    def close_all_positions(self, symbol: str = None) -> int:
        """
        Close all positions for a symbol or all symbols.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            Number of positions closed
        """
        closed = 0
        positions = self.get_positions(symbol)
        
        for pos in positions:
            if self.close_position(pos.ticket):
                closed += 1
            time.sleep(0.1)  # Small delay to avoid rate limiting
            
        return closed


# Global connector instance
_connector = None


def get_connector() -> MT5Connector:
    """Get the global MT5 connector instance."""
    global _connector
    if _connector is None:
        _connector = MT5Connector()
    return _connector


def connect_to_mt5(path: str = None) -> bool:
    """Convenience function to connect to MT5."""
    return get_connector().connect(path)


def disconnect_from_mt5():
    """Convenience function to disconnect from MT5."""
    get_connector().disconnect()


def is_connected() -> bool:
    """Check if MT5 is connected."""
    return get_connector().connected
