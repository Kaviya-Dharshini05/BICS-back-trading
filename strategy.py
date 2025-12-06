"""
Day 2: Strategy Development (The "Alpha")
Implements mean-reversion trading strategy with entry/exit signals
"""
import pandas as pd
import numpy as np
from config import RSI_OVERSOLD, SMA_WINDOW

def generate_signals(df, sma_window, rsi_oversold=RSI_OVERSOLD):
    """
    Generate entry/exit signals for mean-reversion strategy
    
    Strategy Logic:
    - Entry Signal (Buy): When Close < SMA AND RSI < threshold (oversold)
    - Exit Signal (Sell/Hold): Otherwise
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with 'Close', 'SMA', 'RSI' columns
    sma_window : int
        SMA window used (for reference/validation)
    rsi_oversold : int
        RSI threshold for oversold condition (typically 30)
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with 'Signal' and 'Position' columns added
    """
    df = df.copy()
    
    # Validate required columns
    required_cols = ['Close', 'SMA', 'RSI']
    if not all(col in df.columns for col in required_cols):
        raise ValueError(f"DataFrame must contain columns: {required_cols}")
    
    # Entry Signal: Buy when stock is oversold
    # Condition: Price is below SMA (below average) AND RSI is low (oversold)
    entry_condition = (df['Close'] < df['SMA']) & (df['RSI'] < rsi_oversold)
    
    # Create Signal column: 1 = Buy, 0 = Hold/Sell
    df['Signal'] = np.where(entry_condition, 1, 0)
    
    # Position: Shift signal by 1 day (buy the day after signal is generated)
    # This simulates realistic trading where you act on the signal the next day
    df['Position'] = df['Signal'].shift(1).fillna(0)
    
    # Ensure Position is integer (0 or 1)
    df['Position'] = df['Position'].astype(int)
    
    return df

def analyze_signals(df, ticker):
    """
    Analyze and display signal statistics
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with 'Signal' and 'Position' columns
    ticker : str
        Stock ticker symbol
    """
    total_days = len(df)
    total_signals = df['Signal'].sum()
    total_positions = df['Position'].sum()
    
    # Calculate signal frequency
    signal_frequency = (total_signals / total_days) * 100 if total_days > 0 else 0
    
    # Find signal dates
    signal_dates = df[df['Signal'] == 1].index.tolist()
    
    print(f"\n{ticker} Signal Analysis:")
    print(f"  Total trading days: {total_days}")
    print(f"  Buy signals generated: {total_signals}")
    print(f"  Positions taken: {total_positions}")
    print(f"  Signal frequency: {signal_frequency:.2f}% of days")
    
    if signal_dates:
        print(f"  First signal: {signal_dates[0].date()}")
        print(f"  Last signal: {signal_dates[-1].date()}")
        print(f"  Recent signals (last 5):")
        for date in signal_dates[-5:]:
            row = df.loc[date]
            print(f"    {date.date()}: Close=${row['Close']:.2f}, "
                  f"SMA=${row['SMA']:.2f}, RSI={row['RSI']:.2f}")

def apply_strategy_to_all_stocks(engineered_data, sma_window=SMA_WINDOW, rsi_oversold=RSI_OVERSOLD):
    """
    Apply mean-reversion strategy to all stocks in the dataset
    
    Parameters:
    -----------
    engineered_data : dict
        Dictionary of DataFrames with engineered features (from Day 1)
    sma_window : int
        SMA window used
    rsi_oversold : int
        RSI oversold threshold
    
    Returns:
    --------
    dict
        Dictionary of DataFrames with signals and positions
    """
    strategy_data = {}
    
    print("=" * 60)
    print("Applying Mean-Reversion Strategy")
    print("=" * 60)
    print(f"Parameters:")
    print(f"  SMA Window: {sma_window} days")
    print(f"  RSI Oversold Threshold: {rsi_oversold}")
    print(f"  Entry Condition: Close < SMA AND RSI < {rsi_oversold}")
    print("=" * 60)
    
    for ticker, df in engineered_data.items():
        try:
            print(f"\nProcessing {ticker}...")
            
            # Generate signals
            df_with_signals = generate_signals(df, sma_window, rsi_oversold)
            strategy_data[ticker] = df_with_signals
            
            # Analyze signals
            analyze_signals(df_with_signals, ticker)
            
        except Exception as e:
            print(f"  ✗ Error processing {ticker}: {str(e)}")
            continue
    
    print("\n" + "=" * 60)
    print(f"Strategy applied to {len(strategy_data)} stocks")
    print("=" * 60)
    
    return strategy_data

def display_strategy_sample(strategy_data, ticker=None, n_rows=10):
    """
    Display sample of strategy data with signals
    
    Parameters:
    -----------
    strategy_data : dict
        Dictionary of DataFrames with signals
    ticker : str, optional
        Specific ticker to display
    n_rows : int
        Number of rows to display
    """
    if not strategy_data:
        print("No strategy data to display")
        return
    
    if ticker is None:
        ticker = list(strategy_data.keys())[0]
    
    if ticker not in strategy_data:
        print(f"Ticker {ticker} not found")
        return
    
    df = strategy_data[ticker]
    
    # Show only relevant columns
    display_cols = ['Close', 'SMA', 'RSI', 'Signal', 'Position']
    
    print(f"\n{'=' * 80}")
    print(f"Strategy Data Sample for {ticker}")
    print(f"{'=' * 80}")
    
    # Show rows where signal = 1 (buy signals)
    buy_signals = df[df['Signal'] == 1]
    
    if len(buy_signals) > 0:
        print(f"\nBuy Signal Examples (showing up to {n_rows}):")
        print(buy_signals[display_cols].head(n_rows).to_string())
    else:
        print("\nNo buy signals generated for this stock")
    
    # Show recent data
    print(f"\nRecent Data (last {n_rows} rows):")
    print(df[display_cols].tail(n_rows).to_string())
    
    # Summary statistics
    print(f"\nSummary Statistics:")
    print(f"  Total rows: {len(df)}")
    print(f"  Buy signals: {df['Signal'].sum()}")
    print(f"  Positions: {df['Position'].sum()}")
    print(f"  Avg Close Price: ${df['Close'].mean():.2f}")
    print(f"  Avg SMA: ${df['SMA'].mean():.2f}")
    print(f"  Avg RSI: {df['RSI'].mean():.2f}")

if __name__ == "__main__":
    # Day 2 Execution
    print("=" * 60)
    print("DAY 2: Strategy Development")
    print("=" * 60)
    
    # Note: This requires engineered_data from Day 1
    # Option 1: Import and run Day 1 first
    try:
        from data_acquisition import download_stock_data, engineer_features
        from config import STOCKS, START_DATE_STR, END_DATE_STR, SMA_WINDOW
        
        print("\nStep 1: Loading data (running Day 1 steps)...")
        raw_data = download_stock_data(STOCKS, START_DATE_STR, END_DATE_STR)
        
        if not raw_data:
            print("\nERROR: No data available. Please run data_acquisition.py first.")
            exit(1)
        
        print("\nStep 2: Engineering features...")
        engineered_data = engineer_features(raw_data, sma_window=SMA_WINDOW)
        
        if not engineered_data:
            print("\nERROR: Feature engineering failed.")
            exit(1)
        
    except ImportError as e:
        print(f"\nERROR: Could not import Day 1 modules: {e}")
        print("Please ensure data_acquisition.py and config.py are in the same directory")
        exit(1)
    
    # Step 3: Apply strategy
    print("\nStep 3: Applying mean-reversion strategy...")
    strategy_data = apply_strategy_to_all_stocks(
        engineered_data, 
        sma_window=SMA_WINDOW, 
        rsi_oversold=RSI_OVERSOLD
    )
    
    if not strategy_data:
        print("\nERROR: Strategy application failed")
        exit(1)
    
    # Step 4: Display sample
    print("\nStep 4: Strategy Data Sample")
    display_strategy_sample(strategy_data)
    
    # Save strategy data (optional)
    # import pickle
    # with open('strategy_data.pkl', 'wb') as f:
    #     pickle.dump(strategy_data, f)
    # print("\nStrategy data saved to 'strategy_data.pkl'")
    
    print("\n" + "=" * 60)
    print("DAY 2 COMPLETE!")
    print("=" * 60)
    print("\nNext step: Run backtesting.py (Day 3-4)")

