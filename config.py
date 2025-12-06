"""
Configuration file for trading strategy parameters
"""
from datetime import datetime, timedelta

# Data Configuration
STOCKS = [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META',
    'TSLA', 'NVDA', 'JPM', 'V', 'JNJ',
    'WMT', 'PG', 'MA', 'UNH', 'HD'
]

# Calculate dates: 5 years back from today
END_DATE = datetime.now()
START_DATE = END_DATE - timedelta(days=5*365)

# Format as strings for yfinance
START_DATE_STR = START_DATE.strftime('%Y-%m-%d')
END_DATE_STR = END_DATE.strftime('%Y-%m-%d')

# Strategy Parameters (Default)
SMA_WINDOW = 20
RSI_PERIOD = 14
RSI_OVERSOLD = 30

