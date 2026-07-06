"""
Setup script for AI Trading Application
Creates Windows installer using cx_Freeze or pyinstaller.
"""

from setuptools import setup, find_packages
from pathlib import Path
import sys

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = ""
if readme_file.exists():
    with open(readme_file, 'r', encoding='utf-8') as f:
        long_description = f.read()

setup(
    name="ai-trading-pro",
    version="1.0.0",
    author="AI Trading Developer",
    description="AI-powered MetaTrader 5 Trading Application",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-repo/ai-trading-pro",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: Microsoft :: Windows",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.6.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
    ],
    entry_points={
        'console_scripts': [
            'ai-trading-pro=main:main',
        ],
    },
    include_package_data=True,
    package_data={
        'ai_trading_app': ['assets/*'],
    },
    zip_safe=False,
)
