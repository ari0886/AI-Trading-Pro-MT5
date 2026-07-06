"""
Main Window for AI Trading Application
Professional trading dashboard with dark theme.
"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QGridLayout, QSplitter, QTabWidget, QGroupBox,
                             QLabel, QPushButton, QLineEdit, QComboBox,
                             QTableWidget, QTableWidgetItem, QTextEdit,
                             QStatusBar, QMenuBar, QMenu, QToolBar,
                             QProgressBar, QFrame, QSizePolicy, QScrollArea,
                             QCheckBox, QSpinBox, QDoubleSpinBox)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, QDateTime
from PyQt6.QtGui import QIcon, QFont, QAction, QPalette, QColor, QPainter, QLinearGradient
import time
from .theme import DARK_THEME, COLORS, FONTS


class SignalIndicator(QFrame):
    """Custom widget for displaying signal strength indicators."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(30)
        self.value = 0
        self.max_value = 100
        self.color = COLORS['neutral']
        
    def set_value(self, value, color=None):
        self.value = min(max(value, 0), 100)
        if color:
            self.color = color
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Background
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(33, 38, 45))
        painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 4, 4)
        
        # Fill based on value
        if self.value > 0:
            width = int((self.rect().width() - 4) * (self.value / self.max_value))
            gradient = QLinearGradient(0, 0, width, 0)
            
            if self.color == COLORS['bullish']:
                gradient.setColorAt(0, QColor(35, 134, 54))
                gradient.setColorAt(1, QColor(46, 160, 67))
            elif self.color == COLORS['bearish']:
                gradient.setColorAt(0, QColor(218, 54, 51))
                gradient.setColorAt(1, QColor(248, 81, 73))
            else:
                gradient.setColorAt(0, QColor(88, 166, 255))
                gradient.setColorAt(1, QColor(31, 111, 235))
            
            painter.setBrush(gradient)
            painter.drawRoundedRect(2, 2, width, self.rect().height() - 4, 3, 3)


class PredictionCard(QFrame):
    """Card widget for displaying prediction information."""
    
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Raised)
        self.setStyleSheet(f"""
            PredictionCard {{
                background-color: #161b22;
                border: 1px solid #30363d;
                border-radius: 8px;
            }}
        """)
        self.setMinimumHeight(120)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #58a6ff; font-weight: 600; font-size: 10pt;")
        layout.addWidget(title_label)
        
        # Signal indicator
        self.signal_indicator = SignalIndicator()
        layout.addWidget(self.signal_indicator)
        
        # Prediction label
        self.prediction_label = QLabel("—")
        self.prediction_label.setStyleSheet("""
            color: #e6edf3; 
            font-size: 16pt; 
            font-weight: bold;
            qproperty-alignment: AlignCenter;
        """)
        self.prediction_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.prediction_label)
        
        # Confidence label
        self.confidence_label = QLabel("Confidence: —")
        self.confidence_label.setStyleSheet("color: #8b949e; font-size: 9pt;")
        self.confidence_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.confidence_label)
        
    def update_prediction(self, direction, confidence, details=""):
        if direction == "BUY":
            self.prediction_label.setText("🟢 BUY")
            self.prediction_label.setStyleSheet("color: #238636; font-size: 16pt; font-weight: bold; qproperty-alignment: AlignCenter;")
            self.signal_indicator.set_value(confidence * 100, COLORS['bullish'])
        elif direction == "SELL":
            self.prediction_label.setText("🔴 SELL")
            self.prediction_label.setStyleSheet("color: #da3633; font-size: 16pt; font-weight: bold; qproperty-alignment: AlignCenter;")
            self.signal_indicator.set_value(confidence * 100, COLORS['bearish'])
        else:
            self.prediction_label.setText("⚪ WAIT")
            self.prediction_label.setStyleSheet("color: #8b949e; font-size: 16pt; font-weight: bold; qproperty-alignment: AlignCenter;")
            self.signal_indicator.set_value(50, COLORS['neutral'])
        
        self.confidence_label.setText(f"Confidence: {confidence * 100:.1f}% {details}")


class MainWindow(QMainWindow):
    """Main application window."""
    
    # Signals for trading bot
    start_bot = pyqtSignal()
    stop_bot = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Trading Pro - MetaTrader 5")
        self.setMinimumSize(1400, 900)
        self.resize(1600, 1000)
        
        # Apply dark theme
        self.setStyleSheet(DARK_THEME)
        
        # Setup UI
        self.setup_ui()
        self.setup_menu()
        self.setup_status_bar()
        
        # Timer for live updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(1000)
        
    def setup_menu(self):
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        file_menu.addAction("Settings", self.open_settings)
        file_menu.addSeparator()
        file_menu.addAction("Exit", self.close)
        
        # Trading menu
        trading_menu = menubar.addMenu("Trading")
        trading_menu.addAction("Start Bot", self.on_start_clicked)
        trading_menu.addAction("Stop Bot", self.on_stop_clicked)
        trading_menu.addSeparator()
        trading_menu.addAction("Force Close All", self.force_close_all)
        
        # Tools menu
        tools_menu = menubar.addMenu("Tools")
        tools_menu.addAction("Backtest", self.open_backtest)
        tools_menu.addAction("Optimize Settings", self.open_optimizer)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        help_menu.addAction("Documentation", self.open_docs)
        help_menu.addAction("About", self.show_about)
        
    def setup_status_bar(self):
        self.status_bar = self.statusBar()
        self.status_label = QLabel("Disconnected")
        self.status_label.setStyleSheet("color: #8b949e;")
        self.status_bar.addWidget(self.status_label)
        
        self.time_label = QLabel("")
        self.status_bar.addPermanentWidget(self.time_label)
        
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(8)
        
        # ==================== TOP SECTION ====================
        top_widget = QWidget()
        top_layout = QHBoxLayout(top_widget)
        top_layout.setContentsMargins(0, 0, 0, 0)
        
        # Connection Panel
        conn_group = self.create_connection_panel()
        top_layout.addWidget(conn_group)
        
        # Account Info Panel
        account_group = self.create_account_panel()
        top_layout.addWidget(account_group)
        
        # Bot Control Panel
        control_group = self.create_control_panel()
        top_layout.addWidget(control_group)
        
        main_layout.addWidget(top_widget)
        
        # ==================== MAIN CONTENT SPLITTER ====================
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left Panel - Trading Controls & Positions
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Trading Settings
        settings_group = self.create_trading_settings_panel()
        left_layout.addWidget(settings_group)
        
        # Open Positions
        positions_group = self.create_positions_panel()
        left_layout.addWidget(positions_group)
        
        splitter.addWidget(left_widget)
        
        # Center Panel - Predictions & Analysis
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        
        # Tab Widget for different analyses
        analysis_tabs = QTabWidget()
        analysis_tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #30363d; }
        """)
        
        # Technical Analysis Tab
        tech_tab = self.create_technical_analysis_tab()
        analysis_tabs.addTab(tech_tab, "📊 Technical Analysis")
        
        # Fundamental Analysis Tab
        fund_tab = self.create_fundamental_analysis_tab()
        analysis_tabs.addTab(fund_tab, "📰 Fundamental Analysis")
        
        # Combined Analysis Tab
        combined_tab = self.create_combined_analysis_tab()
        analysis_tabs.addTab(combined_tab, "🔮 AI Prediction")
        
        center_layout.addWidget(analysis_tabs, 1)
        
        # Live Chart Preview
        chart_group = self.create_chart_preview_panel()
        center_layout.addWidget(chart_group)
        
        splitter.addWidget(center_widget)
        
        # Right Panel - Logs & Indicators
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # Indicator Values
        indicator_group = self.create_indicator_panel()
        right_layout.addWidget(indicator_group)
        
        # Trade Journal
        journal_group = self.create_journal_panel()
        right_layout.addWidget(journal_group)
        
        splitter.addWidget(right_widget)
        
        # Set splitter proportions
        splitter.setStretchFactor(0, 25)  # Left
        splitter.setStretchFactor(1, 45)  # Center
        splitter.setStretchFactor(2, 30)  # Right
        
        main_layout.addWidget(splitter, 1)
        
    def create_connection_panel(self):
        group = QGroupBox("🔌 MT5 Connection")
        group.setMinimumWidth(280)
        layout = QGridLayout(group)
        layout.setSpacing(8)
        
        # Connection status
        self.conn_status_label = QLabel("❌ Disconnected")
        self.conn_status_label.setStyleSheet("color: #f85149; font-weight: bold;")
        layout.addWidget(self.conn_status_label, 0, 0, 1, 2)
        
        # Connect button
        self.btn_connect = QPushButton("Connect to MT5")
        self.btn_connect.setObjectName("btn_accent")
        self.btn_connect.clicked.connect(self.connect_to_mt5)
        layout.addWidget(self.btn_connect, 1, 0, 1, 2)
        
        # MT5 Status indicator
        status_widget = QWidget()
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(0, 0, 0, 0)
        status_layout.addWidget(QLabel("MT5 Status:"))
        self.mt5_status_indicator = QLabel("⬤")
        self.mt5_status_indicator.setStyleSheet("color: #8b949e; font-size: 16pt;")
        status_layout.addWidget(self.mt5_status_indicator)
        status_layout.addStretch()
        layout.addWidget(status_widget, 2, 0, 1, 2)
        
        return group
        
    def create_account_panel(self):
        group = QGroupBox("💰 Account Information")
        group.setMinimumWidth(350)
        layout = QGridLayout(group)
        layout.setSpacing(8)
        
        labels_data = [
            ("Balance:", "balance_label", "0.00"),
            ("Equity:", "equity_label", "0.00"),
            ("Margin:", "margin_label", "0.00"),
            ("Profit:", "profit_label", "0.00"),
            ("Margin Level:", "margin_level_label", "0%"),
        ]
        
        for i, (label_text, obj_name, default) in enumerate(labels_data):
            layout.addWidget(QLabel(label_text), i, 0)
            value_label = QLabel(default)
            value_label.setObjectName(obj_name)
            value_label.setStyleSheet("color: #e6edf3; font-weight: 600;")
            layout.addWidget(value_label, i, 1)
            
        # Progress to target
        layout.addWidget(QLabel("Daily Target:"), 5, 0)
        self.target_progress = QProgressBar()
        self.target_progress.setMaximum(100)
        self.target_progress.setValue(0)
        self.target_progress.setStyleSheet("""
            QProgressBar {
                background-color: #21262d;
                border: none;
                border-radius: 4px;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #238636;
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.target_progress, 5, 1)
        
        return group
        
    def create_control_panel(self):
        group = QGroupBox("🤖 Bot Control")
        group.setMinimumWidth(300)
        layout = QVBoxLayout(group)
        layout.setSpacing(10)
        
        # Status indicator
        status_layout = QHBoxLayout()
        status_layout.addWidget(QLabel("Bot Status:"))
        self.bot_status_label = QLabel("STOPPED")
        self.bot_status_label.setStyleSheet("""
            color: #f85149; 
            font-weight: bold; 
            font-size: 12pt;
        """)
        status_layout.addWidget(self.bot_status_label)
        status_layout.addStretch()
        layout.addLayout(status_layout)
        
        # Control buttons
        btn_layout = QHBoxLayout()
        self.btn_start = QPushButton("▶ START BOT")
        self.btn_start.setObjectName("btn_start")
        self.btn_start.setMinimumHeight(45)
        self.btn_start.clicked.connect(self.on_start_clicked)
        self.btn_start.setEnabled(False)  # Disabled until connected
        
        self.btn_stop = QPushButton("■ STOP BOT")
        self.btn_stop.setObjectName("btn_stop")
        self.btn_stop.setMinimumHeight(45)
        self.btn_stop.clicked.connect(self.on_stop_clicked)
        self.btn_stop.setEnabled(False)
        
        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_stop)
        layout.addLayout(btn_layout)
        
        # Mode selection
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("Mode:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Full Auto", "Trend Only", "Counter Only", "Reversal Only"])
        mode_layout.addWidget(self.mode_combo)
        layout.addLayout(mode_layout)
        
        return group
        
    def create_trading_settings_panel(self):
        group = QGroupBox("⚙️ Trading Settings")
        layout = QGridLayout(group)
        layout.setSpacing(8)
        
        settings = [
            ("Symbol:", "XAUUSD"),
            ("Lot Size:", "0.01"),
            ("Max Level:", "9"),
            ("Averaging Distance:", "1.70"),
            ("Max Spread (Pips):", "500"),
        ]
        
        self.settings_inputs = {}
        for i, (label, default) in enumerate(settings):
            layout.addWidget(QLabel(label), i, 0)
            line_edit = QLineEdit(default)
            line_edit.setObjectName(f"setting_{i}")
            self.settings_inputs[label] = line_edit
            layout.addWidget(line_edit, i, 1)
        
        # Advanced settings checkbox
        self.chk_trailing = QCheckBox("Enable Trailing Stop")
        self.chk_trailing.setChecked(True)
        layout.addWidget(self.chk_trailing, len(settings), 0, 1, 2)
        
        self.chk_news_filter = QCheckBox("News Filter (Pause during high impact)")
        layout.addWidget(self.chk_news_filter, len(settings) + 1, 0, 1, 2)
        
        return group
        
    def create_positions_panel(self):
        group = QGroupBox("📋 Open Positions")
        layout = QVBoxLayout(group)
        
        self.positions_table = QTableWidget()
        self.positions_table.setColumnCount(8)
        self.positions_table.setHorizontalHeaderLabels([
            "Ticket", "Symbol", "Type", "Volume", "Open Price", 
            "Current", "Profit", "Status"
        ])
        self.positions_table.setAlternatingRowColors(True)
        self.positions_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.positions_table)
        
        return group
        
    def create_technical_analysis_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("📊 TECHNICAL ANALYSIS - Chart Based Prediction")
        title.setStyleSheet("color: #58a6ff; font-size: 12pt; font-weight: bold;")
        layout.addWidget(title)
        
        # Main prediction card
        self.tech_prediction_card = PredictionCard("Technical Signal")
        layout.addWidget(self.tech_prediction_card)
        
        # Indicator grid
        indicator_grid = QGridLayout()
        
        # RSI
        rsi_group = QGroupBox("RSI (14)")
        rsi_layout = QVBoxLayout(rsi_group)
        self.rsi_value = QLabel("—")
        self.rsi_value.setStyleSheet("font-size: 18pt; font-weight: bold; color: #e6edf3;")
        self.rsi_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rsi_layout.addWidget(self.rsi_value)
        self.rsi_status = QLabel("Neutral")
        self.rsi_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rsi_layout.addWidget(self.rsi_status)
        indicator_grid.addWidget(rsi_group, 0, 0)
        
        # MACD
        macd_group = QGroupBox("MACD")
        macd_layout = QVBoxLayout(macd_group)
        self.macd_value = QLabel("—")
        self.macd_value.setStyleSheet("font-size: 18pt; font-weight: bold; color: #e6edf3;")
        self.macd_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        macd_layout.addWidget(self.macd_value)
        self.macd_status = QLabel("Neutral")
        self.macd_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        macd_layout.addWidget(self.macd_status)
        indicator_grid.addWidget(macd_group, 0, 1)
        
        # Moving Averages
        ma_group = QGroupBox("Moving Averages")
        ma_layout = QVBoxLayout(ma_group)
        self.ma_status = QLabel("EMA 9 vs EMA 21")
        self.ma_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ma_layout.addWidget(self.ma_status)
        self.ma_signal = QLabel("—")
        self.ma_signal.setStyleSheet("font-size: 14pt; font-weight: bold;")
        self.ma_signal.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ma_layout.addWidget(self.ma_signal)
        indicator_grid.addWidget(ma_group, 0, 2)
        
        # Bollinger Bands
        bb_group = QGroupBox("Bollinger Bands")
        bb_layout = QVBoxLayout(bb_group)
        self.bb_value = QLabel("—")
        self.bb_value.setStyleSheet("font-size: 18pt; font-weight: bold; color: #e6edf3;")
        self.bb_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bb_layout.addWidget(self.bb_value)
        self.bb_status = QLabel("Position")
        self.bb_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bb_layout.addWidget(self.bb_status)
        indicator_grid.addWidget(bb_group, 1, 0)
        
        # ADX
        adx_group = QGroupBox("ADX (14)")
        adx_layout = QVBoxLayout(adx_group)
        self.adx_value = QLabel("—")
        self.adx_value.setStyleSheet("font-size: 18pt; font-weight: bold; color: #e6edf3;")
        self.adx_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        adx_layout.addWidget(self.adx_value)
        self.adx_status = QLabel("Trend Strength")
        self.adx_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        adx_layout.addWidget(self.adx_status)
        indicator_grid.addWidget(adx_group, 1, 1)
        
        # VWAP
        vwap_group = QGroupBox("VWAP")
        vwap_layout = QVBoxLayout(vwap_group)
        self.vwap_value = QLabel("—")
        self.vwap_value.setStyleSheet("font-size: 18pt; font-weight: bold; color: #e6edf3;")
        self.vwap_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vwap_layout.addWidget(self.vwap_value)
        self.vwap_status = QLabel("Distance")
        self.vwap_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vwap_layout.addWidget(self.vwap_status)
        indicator_grid.addWidget(vwap_group, 1, 2)
        
        layout.addLayout(indicator_grid)
        
        # Technical summary
        summary_group = QGroupBox("Technical Summary")
        summary_layout = QVBoxLayout(summary_group)
        self.tech_summary = QTextEdit()
        self.tech_summary.setMaximumHeight(80)
        self.tech_summary.setReadOnly(True)
        self.tech_summary.setPlaceholderText("Technical indicators analysis will appear here...")
        summary_layout.addWidget(self.tech_summary)
        layout.addWidget(summary_group)
        
        layout.addStretch()
        return widget
        
    def create_fundamental_analysis_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("📰 FUNDAMENTAL ANALYSIS - Global News Based Prediction")
        title.setStyleSheet("color: #58a6ff; font-size: 12pt; font-weight: bold;")
        layout.addWidget(title)
        
        # Main prediction card
        self.fund_prediction_card = PredictionCard("Fundamental Signal")
        layout.addWidget(self.fund_prediction_card)
        
        # News filter status
        news_status_group = QGroupBox("Current News Status")
        news_status_layout = QVBoxLayout(news_status_group)
        
        self.news_impact_label = QLabel("🟢 Market Open - Low Impact")
        self.news_impact_label.setStyleSheet("font-size: 11pt; font-weight: 600;")
        news_status_layout.addWidget(self.news_impact_label)
        
        self.next_high_impact = QLabel("Next High Impact: Checking...")
        self.next_high_impact.setStyleSheet("color: #8b949e;")
        news_status_layout.addWidget(self.next_high_impact)
        
        layout.addWidget(news_status_group)
        
        # Major currencies sentiment
        sentiment_group = QGroupBox("💱 Currency Sentiment")
        sentiment_layout = QGridLayout(sentiment_group)
        
        currencies = ["USD", "EUR", "GBP", "JPY", "XAU"]
        self.currency_sentiments = {}
        
        for i, currency in enumerate(currencies):
            sentiment_layout.addWidget(QLabel(f"{currency}:"), i // 3, (i % 3) * 2)
            sentiment_label = QLabel("—")
            sentiment_label.setObjectName(f"sentiment_{currency}")
            sentiment_layout.addWidget(sentiment_label, i // 3, (i % 3) * 2 + 1)
            self.currency_sentiments[currency] = sentiment_label
        
        layout.addWidget(sentiment_group)
        
        # Economic calendar
        calendar_group = QGroupBox("📅 Economic Calendar")
        calendar_layout = QVBoxLayout(calendar_group)
        
        self.calendar_table = QTableWidget()
        self.calendar_table.setColumnCount(4)
        self.calendar_table.setHorizontalHeaderLabels(["Time", "Currency", "Event", "Impact"])
        self.calendar_table.setAlternatingRowColors(True)
        calendar_layout.addWidget(self.calendar_table)
        
        layout.addWidget(calendar_group, 1)
        
        # News feed
        news_group = QGroupBox("📰 Latest Market News")
        news_layout = QVBoxLayout(news_group)
        
        self.news_feed = QTextEdit()
        self.news_feed.setReadOnly(True)
        self.news_feed.setMaximumHeight(100)
        self.news_feed.setPlaceholderText("Latest news will appear here...")
        news_layout.addWidget(self.news_feed)
        
        self.btn_refresh_news = QPushButton("🔄 Refresh News")
        self.btn_refresh_news.clicked.connect(self.refresh_news)
        news_layout.addWidget(self.btn_refresh_news)
        
        layout.addWidget(news_group)
        
        return widget
        
    def create_combined_analysis_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)
        
        # Title
        title = QLabel("🔮 AI COMBINED PREDICTION")
        title.setStyleSheet("color: #58a6ff; font-size: 12pt; font-weight: bold;")
        layout.addWidget(title)
        
        # Main AI prediction card
        self.ai_prediction_card = PredictionCard("AI Trading Signal")
        layout.addWidget(self.ai_prediction_card)
        
        # Analysis comparison
        comparison_group = QGroupBox("Analysis Comparison")
        comparison_layout = QGridLayout(comparison_group)
        
        # Technical alignment
        comparison_layout.addWidget(QLabel("Technical:"), 0, 0)
        self.tech_alignment = QLabel("—")
        self.tech_alignment.setStyleSheet("font-weight: bold;")
        comparison_layout.addWidget(self.tech_alignment, 0, 1)
        
        # Fundamental alignment
        comparison_layout.addWidget(QLabel("Fundamental:"), 1, 0)
        self.fund_alignment = QLabel("—")
        self.fund_alignment.setStyleSheet("font-weight: bold;")
        comparison_layout.addWidget(self.fund_alignment, 1, 1)
        
        # AI confidence
        comparison_layout.addWidget(QLabel("AI Confidence:"), 2, 0)
        self.ai_confidence = QLabel("—")
        self.ai_confidence.setStyleSheet("font-weight: bold; color: #58a6ff;")
        comparison_layout.addWidget(self.ai_confidence, 2, 1)
        
        # Market regime
        comparison_layout.addWidget(QLabel("Market Regime:"), 3, 0)
        self.market_regime = QLabel("—")
        self.market_regime.setStyleSheet("font-weight: bold;")
        comparison_layout.addWidget(self.market_regime, 3, 1)
        
        layout.addWidget(comparison_group)
        
        # Trading recommendation
        recommendation_group = QGroupBox("📋 Trading Recommendation")
        recommendation_layout = QVBoxLayout(recommendation_group)
        
        self.recommendation_text = QTextEdit()
        self.recommendation_text.setReadOnly(True)
        self.recommendation_text.setMaximumHeight(120)
        self.recommendation_text.setPlaceholderText("AI recommendation will appear here...")
        recommendation_layout.addWidget(self.recommendation_text)
        
        layout.addWidget(recommendation_group, 1)
        
        # Risk assessment
        risk_group = QGroupBox("⚠️ Risk Assessment")
        risk_layout = QGridLayout(risk_group)
        
        risk_items = [
            ("Volatility:", "risk_volatility", "Low"),
            ("Spread Risk:", "risk_spread", "Normal"),
            ("News Risk:", "risk_news", "Low"),
            ("Overall:", "risk_overall", "Medium"),
        ]
        
        self.risk_labels = {}
        for i, (label, obj_name, default) in enumerate(risk_items):
            risk_layout.addWidget(QLabel(label), i // 2, (i % 2) * 2)
            risk_label = QLabel(default)
            risk_label.setObjectName(obj_name)
            risk_layout.addWidget(risk_label, i // 2, (i % 2) * 2 + 1)
            self.risk_labels[obj_name] = risk_label
        
        layout.addWidget(risk_group)
        
        return widget
        
    def create_chart_preview_panel(self):
        group = QGroupBox("📈 Live Chart Preview")
        group.setMinimumHeight(200)
        layout = QVBoxLayout(group)
        
        # Chart placeholder (in real app, integrate mplfinance or similar)
        chart_widget = QWidget()
        chart_widget.setStyleSheet("""
            background-color: #0d1117;
            border: 1px solid #30363d;
            border-radius: 4px;
        """)
        chart_layout = QVBoxLayout(chart_widget)
        
        chart_placeholder = QLabel("📊 Live price chart will be displayed here\n(Using MT5 chart data)")
        chart_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chart_placeholder.setStyleSheet("color: #484f58; font-size: 12pt;")
        chart_layout.addWidget(chart_placeholder)
        
        self.chart_price_label = QLabel("XAUUSD: Loading...")
        self.chart_price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chart_price_label.setStyleSheet("color: #e6edf3; font-size: 18pt; font-weight: bold;")
        chart_layout.addWidget(self.chart_price_label)
        
        self.chart_change_label = QLabel("Change: —")
        self.chart_change_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chart_layout.addWidget(self.chart_change_label)
        
        layout.addWidget(chart_widget)
        
        return group
        
    def create_indicator_panel(self):
        group = QGroupBox("📉 Live Indicators")
        group.setMinimumWidth(300)
        layout = QVBoxLayout(group)
        
        self.indicators_text = QTextEdit()
        self.indicators_text.setReadOnly(True)
        self.indicators_text.setMaximumHeight(200)
        self.indicators_text.setPlaceholderText("Live indicator values will appear here...")
        layout.addWidget(self.indicators_text)
        
        return group
        
    def create_journal_panel(self):
        group = QGroupBox("📖 Trade Journal")
        group.setMinimumWidth(300)
        layout = QVBoxLayout(group)
        
        self.journal_text = QTextEdit()
        self.journal_text.setReadOnly(True)
        self.journal_text.setMaximumHeight(250)
        self.journal_text.setPlaceholderText("Trade journal will appear here...")
        layout.addWidget(self.journal_text)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(QPushButton("Clear Journal"))
        btn_layout.addWidget(QPushButton("Export CSV"))
        layout.addLayout(btn_layout)
        
        return group
        
    # ==================== EVENT HANDLERS ====================
    
    def connect_to_mt5(self):
        """Connect to MetaTrader 5 terminal."""
        self.status_label.setText("Connecting to MT5...")
        self.btn_connect.setEnabled(False)
        
        # This will be connected to actual MT5 connection
        QTimer.singleShot(500, lambda: self.on_mt5_connected())
        
    def on_mt5_connected(self):
        """Handle successful MT5 connection."""
        self.conn_status_label.setText("✅ Connected")
        self.conn_status_label.setStyleSheet("color: #238636; font-weight: bold;")
        self.mt5_status_indicator.setStyleSheet("color: #238636; font-size: 16pt;")
        self.btn_connect.setText("Disconnect")
        self.btn_connect.setEnabled(True)
        self.btn_connect.clicked.disconnect()
        self.btn_connect.clicked.connect(self.disconnect_from_mt5)
        
        self.btn_start.setEnabled(True)
        self.status_label.setText("Connected to MT5")
        
    def disconnect_from_mt5(self):
        """Disconnect from MetaTrader 5."""
        self.conn_status_label.setText("❌ Disconnected")
        self.conn_status_label.setStyleSheet("color: #f85149; font-weight: bold;")
        self.mt5_status_indicator.setStyleSheet("color: #8b949e; font-size: 16pt;")
        self.btn_connect.setText("Connect to MT5")
        self.btn_connect.clicked.disconnect()
        self.btn_connect.clicked.connect(self.connect_to_mt5)
        
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.status_label.setText("Disconnected")
        
    def on_start_clicked(self):
        """Start the trading bot."""
        self.bot_status_label.setText("RUNNING")
        self.bot_status_label.setStyleSheet("color: #238636; font-weight: bold; font-size: 12pt;")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.start_bot.emit()
        
    def on_stop_clicked(self):
        """Stop the trading bot."""
        self.bot_status_label.setText("STOPPED")
        self.bot_status_label.setStyleSheet("color: #f85149; font-weight: bold; font-size: 12pt;")
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.stop_bot.emit()
        
    def force_close_all(self):
        """Force close all positions."""
        pass  # Implement actual close logic
        
    def refresh_news(self):
        """Refresh fundamental analysis news."""
        self.news_feed.append(f"[{QDateTime.currentDateTime().toString()}] Refreshing news...")
        
    def update_display(self):
        """Update all display elements."""
        # Update time
        self.time_label.setText(QDateTime.currentDateTime().toString("dd/MM/yyyy HH:mm:ss"))
        
    def open_settings(self):
        """Open settings dialog."""
        pass
        
    def open_backtest(self):
        """Open backtest window."""
        pass
        
    def open_optimizer(self):
        """Open optimizer window."""
        pass
        
    def open_docs(self):
        """Open documentation."""
        pass
        
    def show_about(self):
        """Show about dialog."""
        pass
