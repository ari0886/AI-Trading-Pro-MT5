"""
AI Trading Application - Main Entry Point
Desktop application for AI-powered MetaTrader 5 trading.
"""

import sys
import logging
import traceback
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PyQt6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon, QMenu
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor

from ui.main_window import MainWindow
from trading.mt5_connector import get_connector
from trading.bot import TradingBot, BotConfig
from analysis.technical import TechnicalAnalyzer
from analysis.fundamental import FundamentalAnalyzer

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('ai_trading_app.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class UpdateThread(QThread):
    """Background thread for updating data."""
    update_signal = pyqtSignal(dict)
    
    def __init__(self, app_ref):
        super().__init__()
        self.app = app_ref
        self.running = True
        
    def run(self):
        while self.running:
            try:
                # Update MT5 data
                connector = get_connector()
                if connector.connected:
                    # Get account info
                    account = connector.get_account_info()
                    if account:
                        self.update_signal.emit({
                            'type': 'account',
                            'balance': account.balance,
                            'equity': account.equity,
                            'margin': account.margin,
                            'margin_level': account.margin_level
                        })
                    
                    # Get tick
                    tick = connector.get_tick("XAUUSD")
                    if tick:
                        self.update_signal.emit({
                            'type': 'tick',
                            'bid': tick['bid'],
                            'ask': tick['ask']
                        })
                        
                    # Get positions
                    positions = connector.get_positions("XAUUSD")
                    self.update_signal.emit({
                        'type': 'positions',
                        'positions': [(p.ticket, p.symbol, p.type, p.volume, 
                                     p.price_open, p.price_current, p.profit)
                                    for p in positions]
                    })
                    
                    # Technical analysis
                    if hasattr(self.app, 'tech_analyzer'):
                        rates = connector.get_rates("XAUUSD", 1, count=100)  # H1
                        if rates is not None:
                            self.app.tech_analyzer.load_data(rates)
                            pred = self.app.tech_analyzer.analyze()
                            self.update_signal.emit({
                                'type': 'technical',
                                'prediction': {
                                    'signal': pred.signal,
                                    'confidence': pred.confidence,
                                    'trend': pred.trend,
                                    'summary': pred.summary
                                }
                            })
                            
                    # Fundamental analysis
                    if hasattr(self.app, 'fund_analyzer'):
                        fund_pred = self.app.fund_analyzer.analyze()
                        high_impact = self.app.fund_analyzer.get_upcoming_high_impact(24)
                        self.update_signal.emit({
                            'type': 'fundamental',
                            'prediction': {
                                'signal': fund_pred.signal,
                                'confidence': fund_pred.confidence,
                                'sentiment': fund_pred.sentiment,
                                'currency_sentiments': fund_pred.currency_sentiments,
                                'major_events': fund_pred.major_events
                            },
                            'high_impact': [(e.time.strftime("%H:%M"), e.currency, 
                                           e.event, e.impact) for e in high_impact]
                        })
                        
            except Exception as e:
                logger.error(f"Update error: {e}")
                
            self.sleep(2)  # Update every 2 seconds
            
    def stop(self):
        self.running = False


class AITradingApp:
    """Main application controller."""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("AI Trading Pro")
        self.app.setApplicationVersion("1.0.0")
        self.app.setQuitOnLastWindowClosed(False)
        
        # Set dark theme
        self.app.setStyle('Fusion')
        
        # Initialize components
        self.main_window = None
        self.trading_bot = None
        self.update_thread = None
        
        # Analyzers
        self.tech_analyzer = TechnicalAnalyzer()
        self.fund_analyzer = FundamentalAnalyzer()
        
        # Setup exception handling
        self.app.lastWindowClosed.connect(self.on_close)
        
        logger.info("AI Trading Application initialized")
        
    def setup_ui(self):
        """Setup main window and connections."""
        self.main_window = MainWindow()
        self.main_window.start_bot.connect(self.start_bot)
        self.main_window.stop_bot.connect(self.stop_bot)
        
        # Connect update signal
        self.update_thread = UpdateThread(self)
        self.update_thread.update_signal.connect(self.on_update_received)
        self.update_thread.start()
        
    def on_update_received(self, data):
        """Handle updates from background thread."""
        try:
            data_type = data.get('type', '')
            
            if data_type == 'account':
                self.main_window.balance_label.setText(f"${data['balance']:,.2f}")
                self.main_window.equity_label.setText(f"${data['equity']:,.2f}")
                self.main_window.margin_label.setText(f"${data['margin']:,.2f}")
                
                margin_level = data.get('margin_level', 0)
                if margin_level > 0:
                    self.main_window.margin_level_label.setText(f"{margin_level:.1f}%")
                    
            elif data_type == 'tick':
                bid = data.get('bid', 0)
                ask = data.get('ask', 0)
                spread = (ask - bid) * 100 if ask > bid else 0
                
                self.main_window.chart_price_label.setText(f"XAUUSD: {bid:.2f}")
                self.main_window.chart_change_label.setText(f"Spread: {spread:.1f} pips")
                
            elif data_type == 'positions':
                positions = data.get('positions', [])
                self._update_positions_table(positions)
                
            elif data_type == 'technical':
                pred = data.get('prediction', {})
                signal = pred.get('signal', 'NEUTRAL')
                confidence = pred.get('confidence', 0)
                
                self.main_window.tech_prediction_card.update_prediction(
                    signal, confidence, f"({pred.get('trend', '')})"
                )
                
                indicators = pred.get('summary', '')
                self.main_window.tech_summary.setPlainText(indicators)
                
            elif data_type == 'fundamental':
                pred = data.get('prediction', {})
                signal = pred.get('signal', 'NEUTRAL')
                confidence = pred.get('confidence', 0)
                
                self.main_window.fund_prediction_card.update_prediction(
                    signal, confidence, f"({pred.get('sentiment', '')})"
                )
                
                # Update AI combined prediction
                tech_signal = getattr(self.main_window, 'last_tech_signal', 'NEUTRAL')
                tech_conf = getattr(self.main_window, 'last_tech_conf', 0.5)
                
                # Combined analysis
                if signal == 'NEUTRAL':
                    combined_signal = tech_signal
                    combined_conf = tech_conf * 0.8
                else:
                    combined_signal = signal if signal == tech_signal else 'NEUTRAL'
                    combined_conf = (confidence + tech_conf) / 2
                    
                self.main_window.ai_prediction_card.update_prediction(
                    combined_signal, combined_conf
                )
                
                # Store for next update
                self.main_window.last_tech_signal = pred.get('signal', 'NEUTRAL')
                self.main_window.last_tech_conf = confidence
                
                # Update currency sentiments
                sentiments = pred.get('currency_sentiments', {})
                for currency, sentiment in sentiments.items():
                    label = getattr(self.main_window, f"sentiment_{currency}", None)
                    if label:
                        color = '#238636' if sentiment == 'BULLISH' else '#da3633' if sentiment == 'BEARISH' else '#8b949e'
                        label.setText(f"<span style='color: {color}'>{sentiment}</span>")
                        
                # Update high impact events
                high_impact = data.get('high_impact', [])
                self.main_window.calendar_table.setRowCount(len(high_impact))
                for i, event in enumerate(high_impact):
                    for j, val in enumerate(event):
                        from PyQt6.QtWidgets import QTableWidgetItem
                        self.main_window.calendar_table.setItem(
                            i, j, QTableWidgetItem(str(val))
                        )
                        
            elif data_type == 'indicators':
                self.main_window.indicators_text.append(data.get('text', ''))
                
        except Exception as e:
            logger.error(f"Update handler error: {e}")
            
    def _update_positions_table(self, positions):
        """Update positions table."""
        table = self.main_window.positions_table
        table.setRowCount(len(positions))
        
        for i, pos in enumerate(positions):
            ticket, symbol, pos_type, volume, open_price, current, profit = pos
            
            type_str = "BUY" if pos_type == 0 else "SELL"
            profit_color = "#3fb950" if profit >= 0 else "#f85149"
            
            from PyQt6.QtWidgets import QTableWidgetItem
            table.setItem(i, 0, QTableWidgetItem(str(ticket)))
            table.setItem(i, 1, QTableWidgetItem(symbol))
            table.setItem(i, 2, QTableWidgetItem(type_str))
            table.setItem(i, 3, QTableWidgetItem(f"{volume:.2f}"))
            table.setItem(i, 4, QTableWidgetItem(f"{open_price:.2f}"))
            table.setItem(i, 5, QTableWidgetItem(f"{current:.2f}"))
            
            profit_item = QTableWidgetItem(f"${profit:.2f}")
            profit_item.setForeground(QColor(profit_color))
            table.setItem(i, 6, profit_item)
            
            table.setItem(i, 7, QTableWidgetItem("Open"))
            
    def start_bot(self):
        """Start trading bot."""
        if self.trading_bot and not self.trading_bot.running:
            config = BotConfig(
                symbol=self.main_window.settings_inputs.get("Symbol:", None).text() if self.main_window.settings_inputs.get("Symbol:", None) else "XAUUSD",
                lot_awal=float(self.main_window.settings_inputs.get("Lot Size:", None).text()) if self.main_window.settings_inputs.get("Lot Size:", None) else 0.01,
                max_level=int(self.main_window.settings_inputs.get("Max Level:", None).text()) if self.main_window.settings_inputs.get("Max Level:", None) else 9,
                use_trailing_stop=self.main_window.chk_trailing.isChecked(),
                use_news_filter=self.main_window.chk_news_filter.isChecked()
            )
            self.trading_bot.config = config
            self.trading_bot.start()
            logger.info("Trading bot started from UI")
            
    def stop_bot(self):
        """Stop trading bot."""
        if self.trading_bot and self.trading_bot.running:
            self.trading_bot.stop()
            logger.info("Trading bot stopped from UI")
            
    def setup_tray(self):
        """Setup system tray."""
        self.tray = QSystemTrayIcon(self.app)
        
        # Create tray menu
        menu = QMenu()
        menu.addAction("Show", self.show_window)
        menu.addAction("Start Bot", self.start_bot)
        menu.addAction("Stop Bot", self.stop_bot)
        menu.addSeparator()
        menu.addAction("Exit", self.exit_app)
        
        self.tray.setContextMenu(menu)
        self.tray.setToolTip("AI Trading Pro - MT5")
        
        # Try to set icon
        try:
            pixmap = QPixmap(64, 64)
            pixmap.fill(QColor("#1f6feb"))
            self.tray.setIcon(QIcon(pixmap))
        except:
            pass
            
        self.tray.show()
        
    def show_window(self):
        """Show main window."""
        if self.main_window:
            self.main_window.show()
            self.main_window.raise_()
            self.main_window.activateWindow()
            
    def exit_app(self):
        """Exit application."""
        self.stop_bot()
        if self.update_thread:
            self.update_thread.stop()
        self.app.quit()
        
    def on_close(self):
        """Handle window close."""
        # Minimize to tray instead of closing
        if self.main_window:
            self.main_window.hide()
            
    def run(self):
        """Run the application."""
        self.setup_ui()
        self.setup_tray()
        self.show_window()
        
        # Initialize trading bot
        self.trading_bot = TradingBot()
        
        return self.app.exec()


def main():
    """Main entry point."""
    try:
        app = AITradingApp()
        sys.exit(app.run())
    except Exception as e:
        logger.error(f"Application error: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
