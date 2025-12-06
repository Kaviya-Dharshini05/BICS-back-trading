"""
Day 1: Data Acquisition and Feature Engineering
Downloads stock data and calculates technical indicators (SMA and RSI)
"""
import yfinance as yf
import pandas as pd
import numpy as np
from config import STOCKS, START_DATE_STR, END_DATE_STR, SMA_WINDOW, RSI_PERIOD

def download_stock_data(tickers, start_date, end_date):
    """
    Download OHLCV data for multiple stocks using yfinance
    
    Parameters:
    -----------
    tickers : list
        List of stock ticker symbols
    start_date : str
        Start date in 'YYYY-MM-DD' format
    end_date : str
        End date in 'YYYY-MM-DD' format
    
    Returns:
    --------
    dict
        Dictionary with ticker as key and DataFrame as value
    """
    stock_data = {}
    
    print(f"Downloading data from {start_date} to {end_date}")
    print("=" * 60)
    
    for ticker in tickers:
        try:
            print(f"Downloading {ticker}...", end=" ")
            stock = yf.Ticker(ticker)
            df = stock.history(start=start_date, end=end_date)
            
            if df.empty:
                print(f"✗ No data")
                continue
            
            # Ensure we have the required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if all(col in df.columns for col in required_cols):
                stock_data[ticker] = df[required_cols]
                print(f"✓ {len(df)} days")
            else:
                print(f"✗ Missing columns")
                
        except Exception as e:
            print(f"✗ Error: {str(e)}")
            continue
    
    print("=" * 60)
    print(f"Successfully downloaded data for {len(stock_data)} stocks")
    return stock_data

def calculate_sma(df, window=SMA_WINDOW):
    """
    Calculate Simple Moving Average using pandas rolling()
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with 'Close' column
    window : int
        Rolling window size
    
    Returns:
    --------
    pd.Series
        SMA values
    """
    return df['Close'].rolling(window=window).mean()

def calculate_rsi(df, period=RSI_PERIOD):
    """
    Calculate Relative Strength Index (RSI)
    
    Formula:
    RSI = 100 - (100 / (1 + RS))
    where RS = Average Gain / Average Loss
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with 'Close' column
    period : int
        RSI calculation period (typically 14)
    
    Returns:
    --------
    pd.Series
        RSI values (0-100)
    """
    # Calculate price changes
    delta = df['Close'].diff()
    
    # Separate gains and losses
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    # Calculate RS (Relative Strength)
    rs = gain / loss
    
    # Calculate RSI
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def engineer_features(stock_data, sma_window=SMA_WINDOW, rsi_period=RSI_PERIOD):
    """
    Add technical indicators to stock data and clean NaN values
    
    Parameters:
    -----------
    stock_data : dict
        Dictionary of DataFrames keyed by ticker
    sma_window : int
        SMA window size
    rsi_period : int
        RSI period
    
    Returns:
    --------
    dict
        Dictionary with engineered features
    """
    engineered_data = {}
    
    print("\n" + "=" * 60)
    print("Engineering Features (SMA and RSI)")
    print("=" * 60)
    
    for ticker, df in stock_data.items():
        df = df.copy()
        
        # Calculate indicators
        df['SMA'] = calculate_sma(df, sma_window)
        df['RSI'] = calculate_rsi(df, rsi_period)
        
        # Calculate daily returns (for later use)
        df['Daily_Return'] = df['Close'].pct_change()
        
        # Drop NaN values (resulting from rolling calculations)
        # The first (max(sma_window, rsi_period)) rows will have NaN
        initial_length = len(df)
        df = df.dropna(subset=['SMA', 'RSI'])
        dropped_rows = initial_length - len(df)
        
        print(f"{ticker}:")
        print(f"  Original rows: {initial_length}")
        print(f"  Dropped rows: {dropped_rows} (NaN from rolling calculations)")
        print(f"  Final rows: {len(df)}")
        print(f"  Date range: {df.index[0].date()} to {df.index[-1].date()}")
        
        engineered_data[ticker] = df
    
    print("=" * 60)
    return engineered_data

def display_sample_data(engineered_data, ticker=None, n_rows=5):
    """
    Display sample of engineered data
    
    Parameters:
    -----------
    engineered_data : dict
        Dictionary of DataFrames
    ticker : str, optional
        Specific ticker to display. If None, displays first ticker
    n_rows : int
        Number of rows to display
    """
    if not engineered_data:
        print("No data to display")
        return
    
    if ticker is None:
        ticker = list(engineered_data.keys())[0]
    
    if ticker not in engineered_data:
        print(f"Ticker {ticker} not found")
        return
    
    df = engineered_data[ticker]
    
    print(f"\n{'=' * 60}")
    print(f"Sample Data for {ticker}")
    print(f"{'=' * 60}")
    print(f"\nFirst {n_rows} rows:")
    print(df.head(n_rows).to_string())
    print(f"\nLast {n_rows} rows:")
    print(df.tail(n_rows).to_string())
    print(f"\nDataFrame Info:")
    print(f"  Shape: {df.shape}")
    print(f"  Columns: {list(df.columns)}")
    print(f"  Memory usage: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")

if __name__ == "__main__":
    # Day 1 Execution
    print("=" * 60)
    print("DAY 1: Data Acquisition and Feature Engineering")
    print("=" * 60)
    
    # Step 1: Download data
    print("\nStep 1: Downloading stock data...")
    raw_data = download_stock_data(STOCKS, START_DATE_STR, END_DATE_STR)
    
    if not raw_data:
        print("\nERROR: No data downloaded. Please check:")
        print("  1. Internet connection")
        print("  2. Stock ticker symbols in config.py")
        print("  3. Date range")
        exit(1)
    
    # Step 2: Engineer features
    print("\nStep 2: Calculating technical indicators...")
    engineered_data = engineer_features(raw_data, sma_window=SMA_WINDOW, rsi_period=RSI_PERIOD)
    
    if not engineered_data:
        print("\nERROR: Feature engineering failed")
        exit(1)
    
    # Step 3: Display summary
    print("\nStep 3: Data Summary")
    print(f"\nTotal stocks processed: {len(engineered_data)}")
    
    # Display sample for first stock
    display_sample_data(engineered_data)
    
    # Save data to disk (automatic)
    try:
        from data_storage import save_data_pickle, save_data_csv, save_metadata
        
        print("\nStep 4: Saving data to disk...")
        
        # Save as pickle (fast, preserves DataFrames)
        save_data_pickle(engineered_data, "engineered_data.pkl")
        
        # Save as CSV (human-readable, can open in Excel)
        save_data_csv(engineered_data, "csv")
        
        # Save metadata
        save_metadata(engineered_data, "metadata.json")
        
        print("\n✓ All data saved successfully!")
        print(f"  Data location: data/ directory")
        
    except ImportError:
        print("\n⚠ Data storage module not available. Data not saved.")
        print("  (This is optional - data is still available in memory)")
    except Exception as e:
        print(f"\n⚠ Error saving data: {str(e)}")
        print("  (This is optional - data is still available in memory)")
    
    print("\n" + "=" * 60)
    print("DAY 1 COMPLETE!")
    print("=" * 60)
    print("\nNext step: Run strategy.py (Day 2)")

