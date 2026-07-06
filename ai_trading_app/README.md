# AI Trading Pro - MetaTrader 5

Aplikasi Desktop AI Trading untuk MetaTrader 5 dengan Interface Modern dan Prediksi Analisis.

![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Fitur

### Trading Automation
- ✅ Trading bot dengan AI (Deep Learning)
- ✅ Averaging dan Martingale strategy
- ✅ Trailing stop otomatis
- ✅ News filter untuk high-impact events
- ✅ Risk management terintegrasi

### Technical Analysis (Terpisah dari Bot)
- 📊 RSI, MACD, Moving Averages
- 📊 Bollinger Bands, ADX, VWAP
- 📊 Stochastic Oscillator
- 📊 Support/Resistance detection
- 📊 Chart pattern recognition

### Fundamental Analysis (Terpisah dari Bot)
- 📰 Economic calendar dengan high-impact events
- 📰 Currency sentiment analysis
- 📰 Market news feed
- 📰 USD, EUR, GBP, JPY, XAU (Gold) analysis

### Interface
- 🎨 Dark theme profesional
- 📈 Real-time price chart
- 📋 Trade journal
- 🔔 System tray notification
- 📱 Responsive layout

## 📋 Persyaratan Sistem

- Windows 10 atau lebih baru
- Python 3.8+ (jika menjalankan dari source)
- MetaTrader 5 (MT5) terinstall
- Koneksi internet untuk data real-time

## 🔧 Instalasi

### Opsi 1: Dari Source Code

```bash
# Clone atau download source code
cd ai_trading_app

# Install dependencies
pip install -r requirements.txt

# Jalankan aplikasi
python main.py
```

### Opsi 2: Build Windows Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
python build.py

# Executable akan ada di folder dist/AI_Trading_Pro/
```

### Opsi 3: Install pyinstaller dan build

```bash
# Double click file install.bat atau jalankan:
python build.py --simple
```

## 🚀 Cara Penggunaan

### 1. Koneksi ke MT5
- Pastikan terminal MT5 sedang berjalan
- Klik tombol "Connect to MT5"
- Tunggu hingga status berubah menjadi "Connected"

### 2. Konfigurasi Trading
- Set symbol trading (default: XAUUSD)
- Atur lot size dan parameter risk
- Enable/disable fitur sesuai kebutuhan

### 3. Mulai Trading
- Klik "START BOT" untuk memulai trading otomatis
- Monitor posisi di tabel "Open Positions"
- Lihat prediksi di tab Analysis

### 4. Tab Analisis

#### 📊 Technical Analysis
- Panel terpisah dari bot trading
- Menampilkan RSI, MACD, MA, BB, ADX, VWAP
- Signal strength dan confidence level

#### 📰 Fundamental Analysis  
- Panel terpisah dari bot trading
- Economic calendar dengan high-impact events
- Currency sentiment (USD, EUR, GBP, JPY, XAU)
- Latest market news

#### 🔮 AI Prediction
- Gabungan analisis teknikal dan fundamental
- Trading recommendation
- Risk assessment

## 📁 Struktur Project

```
ai_trading_app/
├── main.py                 # Entry point
├── build.py                # Build script
├── requirements.txt        # Dependencies
├── ai_trading_app/
│   ├── __init__.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── theme.py        # Dark theme styling
│   │   └── main_window.py  # Main UI window
│   ├── trading/
│   │   ├── __init__.py
│   │   ├── mt5_connector.py # MT5 connection manager
│   │   └── bot.py          # Trading bot
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── technical.py    # Technical analysis
│   │   └── fundamental.py  # Fundamental analysis
│   └── utils/
│       └── __init__.py
└── assets/
    └── icon.ico            # App icon
```

## ⚙️ Konfigurasi

Konfigurasi dapat dilakukan melalui UI atau file konfigurasi:

| Parameter | Default | Deskripsi |
|-----------|---------|-----------|
| Symbol | XAUUSD | Symbol trading |
| Lot Size | 0.01 | Lot size awal |
| Max Level | 9 | Level maksimal averaging |
| Jarak Averaging | 1.70 | Jarak untuk averaging |
| Max Spread | 500 | Spread maksimal (pips) |
| News Filter | True | Pause saat high-impact news |
| Trailing Stop | True | Enable trailing stop |

## ⚠️ Disclaimer

Software ini disediakan untuk tujuan edukasi saja.
Trading forex memiliki tingkat risiko yang tinggi.
Kinerja masa lalu bukan indikasi hasil masa depan.
Gunakan dengan risiko sendiri.

## 📝 Lisensi

MIT License - Silakan gunakan dan modifikasi sesuai kebutuhan.

## 🤝 Kontribusi

Kontribusi sangat diterima! Silakan buat pull request atau buka issue.

## 📧 Dukungan

Untuk pertanyaan dan masalah, silakan hubungi developer.
