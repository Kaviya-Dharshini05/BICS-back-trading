"""
Day 3-4: Backtesting and Performance Metrics
Calculates strategy returns, cumulative returns, and key performance indicators
"""
import pandas as pd
import numpy as np

# Risk-free rate for Sharpe Ratio calculation (annual, default 2%)
RISK_FREE_RATE = 0.02

def calculate_strategy_returns(df):
    """
    Calculate strategy returns and cumulative returns
    
    Strategy Returns: Daily return * Position (only earn returns when holding)
    Cumulative Returns: Compound returns over time for both strategy and buy & hold
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with 'Daily_Return' and 'Position' columns
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with strategy returns and cumulative returns added
    """
    df = df.copy()
    
    # Validate required columns
    if 'Daily_Return' not in df.columns:
        raise ValueError("DataFrame must contain 'Daily_Return' column")
    if 'Position' not in df.columns:
        raise ValueError("DataFrame must contain 'Position' column")
    
    # Strategy returns: daily return * position
    # Only earn returns on days when we have a position (Position = 1)
    df['Strategy_Return'] = df['Daily_Return'] * df['Position']
    
    # Cumulative returns for Buy & Hold (baseline)
    # Compound daily returns: (1 + r1) * (1 + r2) * ... - 1
    df['Cumulative_Return'] = (1 + df['Daily_Return']).cumprod() - 1
    
    # Cumulative returns for Strategy
    df['Cumulative_Strategy_Return'] = (1 + df['Strategy_Return']).cumprod() - 1
    
    return df

def calculate_sharpe_ratio(returns, risk_free_rate=RISK_FREE_RATE, periods_per_year=252):
    """
    Calculate Sharpe Ratio (risk-adjusted return)
    
    Formula: Sharpe = sqrt(periods_per_year) * (mean(excess_returns) / std(returns))
    where excess_returns = returns - risk_free_rate
    
    Parameters:
    -----------
    returns : pd.Series
        Series of daily returns
    risk_free_rate : float
        Annual risk-free rate (default 0.02 = 2%)
    periods_per_year : int
        Number of trading periods per year (252 for daily data)
    
    Returns:
    --------
    float
        Sharpe Ratio (higher is better, typically > 1 is good)
    """
    if len(returns) == 0:
        return 0.0
    
    # Handle division by zero
    if returns.std() == 0:
        return 0.0
    
    # Calculate excess returns (returns above risk-free rate)
    daily_risk_free = risk_free_rate / periods_per_year
    excess_returns = returns - daily_risk_free
    
    # Annualized Sharpe Ratio
    sharpe = np.sqrt(periods_per_year) * excess_returns.mean() / returns.std()
    
    return sharpe

def calculate_max_drawdown(cumulative_returns):
    """
    Calculate Maximum Drawdown (MaxDD)
    
    Maximum Drawdown is the largest peak-to-trough decline during a period.
    It measures the worst-case loss from a peak.
    
    Parameters:
    -----------
    cumulative_returns : pd.Series
        Series of cumulative returns (as decimals, e.g., 0.1 = 10%)
    
    Returns:
    --------
    float
        Maximum Drawdown as positive percentage (e.g., 0.15 = 15%)
    """
    if len(cumulative_returns) == 0:
        return 0.0
    
    # Calculate running maximum (peak)
    running_max = cumulative_returns.expanding().max()
    
    # Calculate drawdown: (current - peak) / (1 + peak)
    # This gives the percentage decline from peak
    drawdown = (cumulative_returns - running_max) / (1 + running_max)
    
    # Maximum drawdown is the most negative value (convert to positive)
    max_drawdown = abs(drawdown.min())
    
    return max_drawdown

def calculate_win_rate(strategy_returns):
    """
    Calculate win rate (percentage of profitable trades)
    
    Parameters:
    -----------
    strategy_returns : pd.Series
        Series of strategy returns (only non-zero on trading days)
    
    Returns:
    --------
    float
        Win rate as percentage (0-100)
    """
    # Filter only trading days (where position was taken, return != 0)
    trading_returns = strategy_returns[strategy_returns != 0]
    
    if len(trading_returns) == 0:
        return 0.0
    
    # Count profitable trades (returns > 0)
    profitable_trades = (trading_returns > 0).sum()
    total_trades = len(trading_returns)
    
    win_rate = (profitable_trades / total_trades) * 100
    
    return win_rate

def calculate_performance_metrics(df):
    """
    Calculate all performance metrics for a strategy
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with returns and cumulative returns
    
    Returns:
    --------
    dict
        Dictionary of performance metrics
    """
    metrics = {}
    
    # Strategy metrics
    strategy_returns = df['Strategy_Return']
    cumulative_strategy = df['Cumulative_Strategy_Return']
    
    metrics['Total_Strategy_Return'] = cumulative_strategy.iloc[-1] * 100
    metrics['Sharpe_Ratio'] = calculate_sharpe_ratio(strategy_returns)
    metrics['Max_Drawdown'] = calculate_max_drawdown(cumulative_strategy) * 100
    metrics['Win_Rate'] = calculate_win_rate(strategy_returns)
    metrics['Total_Trades'] = (strategy_returns != 0).sum()
    
    # Buy & Hold metrics (baseline for comparison)
    buy_hold_returns = df['Daily_Return']
    cumulative_buy_hold = df['Cumulative_Return']
    
    metrics['Total_BuyHold_Return'] = cumulative_buy_hold.iloc[-1] * 100
    metrics['BuyHold_Sharpe_Ratio'] = calculate_sharpe_ratio(buy_hold_returns)
    metrics['BuyHold_Max_Drawdown'] = calculate_max_drawdown(cumulative_buy_hold) * 100
    
    # Additional metrics
    metrics['Excess_Return'] = metrics['Total_Strategy_Return'] - metrics['Total_BuyHold_Return']
    
    # Annualized volatility
    metrics['Volatility'] = strategy_returns.std() * np.sqrt(252) * 100  # Annualized
    
    # Average return per trade
    if metrics['Total_Trades'] > 0:
        metrics['Avg_Return_Per_Trade'] = (strategy_returns.sum() / metrics['Total_Trades']) * 100
    else:
        metrics['Avg_Return_Per_Trade'] = 0.0
    
    return metrics

def backtest_all_stocks(strategy_data):
    """
    Backtest strategy on all stocks and aggregate results
    
    Parameters:
    -----------
    strategy_data : dict
        Dictionary of DataFrames with signals and positions (from Day 2)
    
    Returns:
    --------
    tuple
        (metrics_dict, returns_list) where:
        - metrics_dict: Dictionary with per-stock and portfolio metrics
        - returns_list: List of DataFrames with returns calculated
    """
    all_metrics = {}
    all_returns = []
    
    print("=" * 70)
    print("Backtesting Strategy on All Stocks")
    print("=" * 70)
    
    for ticker, df in strategy_data.items():
        print(f"\nBacktesting {ticker}...")
        
        try:
            # Calculate returns
            df_with_returns = calculate_strategy_returns(df)
            all_returns.append(df_with_returns)
            
            # Calculate metrics
            metrics = calculate_performance_metrics(df_with_returns)
            all_metrics[ticker] = metrics
            
            # Display key metrics
            print(f"  Strategy Return: {metrics['Total_Strategy_Return']:.2f}%")
            print(f"  Buy & Hold Return: {metrics['Total_BuyHold_Return']:.2f}%")
            print(f"  Sharpe Ratio: {metrics['Sharpe_Ratio']:.2f}")
            print(f"  Max Drawdown: {metrics['Max_Drawdown']:.2f}%")
            print(f"  Win Rate: {metrics['Win_Rate']:.2f}%")
            print(f"  Total Trades: {metrics['Total_Trades']}")
            
        except Exception as e:
            print(f"  ✗ Error backtesting {ticker}: {str(e)}")
            continue
    
    # Calculate portfolio-level metrics (equal-weighted portfolio)
    if all_returns:
        print("\n" + "=" * 70)
        print("Calculating Portfolio-Level Metrics (Equal-Weighted)")
        print("=" * 70)
        
        # Align all returns by date (some stocks may have different date ranges)
        portfolio_returns_dict = {}
        for ticker, df in zip(strategy_data.keys(), all_returns):
            portfolio_returns_dict[ticker] = df['Strategy_Return']
        
        # Create DataFrame with all returns aligned by date
        portfolio_returns_df = pd.DataFrame(portfolio_returns_dict)
        
        # Equal-weighted portfolio: average of all stock returns
        portfolio_daily_return = portfolio_returns_df.mean(axis=1)
        
        # Calculate portfolio cumulative returns
        portfolio_cumulative = (1 + portfolio_daily_return).cumprod() - 1
        
        # Calculate portfolio metrics
        portfolio_metrics = {
            'Total_Strategy_Return': portfolio_cumulative.iloc[-1] * 100,
            'Sharpe_Ratio': calculate_sharpe_ratio(portfolio_daily_return),
            'Max_Drawdown': calculate_max_drawdown(portfolio_cumulative) * 100,
            'Win_Rate': calculate_win_rate(portfolio_daily_return),
            'Total_Trades': (portfolio_daily_return != 0).sum(),
            'Volatility': portfolio_daily_return.std() * np.sqrt(252) * 100,
        }
        
        # Calculate portfolio buy & hold (equal-weighted)
        buy_hold_returns_dict = {}
        for ticker, df in zip(strategy_data.keys(), all_returns):
            buy_hold_returns_dict[ticker] = df['Daily_Return']
        
        portfolio_buyhold_df = pd.DataFrame(buy_hold_returns_dict)
        portfolio_buyhold_daily = portfolio_buyhold_df.mean(axis=1)
        portfolio_buyhold_cumulative = (1 + portfolio_buyhold_daily).cumprod() - 1
        
        portfolio_metrics['Total_BuyHold_Return'] = portfolio_buyhold_cumulative.iloc[-1] * 100
        portfolio_metrics['BuyHold_Sharpe_Ratio'] = calculate_sharpe_ratio(portfolio_buyhold_daily)
        portfolio_metrics['BuyHold_Max_Drawdown'] = calculate_max_drawdown(portfolio_buyhold_cumulative) * 100
        portfolio_metrics['Excess_Return'] = portfolio_metrics['Total_Strategy_Return'] - portfolio_metrics['Total_BuyHold_Return']
        
        all_metrics['PORTFOLIO'] = portfolio_metrics
        
        print(f"\nPortfolio Performance:")
        print(f"  Strategy Return: {portfolio_metrics['Total_Strategy_Return']:.2f}%")
        print(f"  Buy & Hold Return: {portfolio_metrics['Total_BuyHold_Return']:.2f}%")
        print(f"  Excess Return: {portfolio_metrics['Excess_Return']:.2f}%")
        print(f"  Sharpe Ratio: {portfolio_metrics['Sharpe_Ratio']:.2f}")
        print(f"  Max Drawdown: {portfolio_metrics['Max_Drawdown']:.2f}%")
        print(f"  Win Rate: {portfolio_metrics['Win_Rate']:.2f}%")
    
    return all_metrics, all_returns

def display_performance_summary(metrics_dict):
    """
    Display a formatted summary of performance metrics
    
    Parameters:
    -----------
    metrics_dict : dict
        Dictionary with per-stock and portfolio metrics
    """
    print("\n" + "=" * 70)
    print("PERFORMANCE SUMMARY")
    print("=" * 70)
    
    # Individual stocks
    if 'PORTFOLIO' in metrics_dict:
        stock_metrics = {k: v for k, v in metrics_dict.items() if k != 'PORTFOLIO'}
    else:
        stock_metrics = metrics_dict
    
    if stock_metrics:
        print("\nIndividual Stock Performance:")
        print("-" * 70)
        print(f"{'Ticker':<8} {'Strategy %':<12} {'BuyHold %':<12} {'Sharpe':<8} {'MaxDD %':<10} {'Win %':<8}")
        print("-" * 70)
        
        for ticker, metrics in stock_metrics.items():
            print(f"{ticker:<8} "
                  f"{metrics['Total_Strategy_Return']:>10.2f}% "
                  f"{metrics['Total_BuyHold_Return']:>10.2f}% "
                  f"{metrics['Sharpe_Ratio']:>7.2f} "
                  f"{metrics['Max_Drawdown']:>9.2f}% "
                  f"{metrics['Win_Rate']:>7.2f}%")
    
    # Portfolio summary
    if 'PORTFOLIO' in metrics_dict:
        print("\n" + "-" * 70)
        print("PORTFOLIO SUMMARY (Equal-Weighted):")
        print("-" * 70)
        portfolio = metrics_dict['PORTFOLIO']
        print(f"Total Strategy Return:     {portfolio['Total_Strategy_Return']:>10.2f}%")
        print(f"Total Buy & Hold Return:   {portfolio['Total_BuyHold_Return']:>10.2f}%")
        print(f"Excess Return:             {portfolio['Excess_Return']:>10.2f}%")
        print(f"Sharpe Ratio:              {portfolio['Sharpe_Ratio']:>10.2f}")
        print(f"Maximum Drawdown:          {portfolio['Max_Drawdown']:>10.2f}%")
        print(f"Win Rate:                  {portfolio['Win_Rate']:>10.2f}%")
        print(f"Annualized Volatility:     {portfolio['Volatility']:>10.2f}%")
        print(f"Total Trades:              {portfolio['Total_Trades']:>10}")
        
        # Performance comparison
        print("\n" + "-" * 70)
        print("Performance vs Buy & Hold:")
        print("-" * 70)
        if portfolio['Excess_Return'] > 0:
            print(f"✓ Strategy outperformed Buy & Hold by {portfolio['Excess_Return']:.2f}%")
        else:
            print(f"✗ Strategy underperformed Buy & Hold by {abs(portfolio['Excess_Return']):.2f}%")
        
        if portfolio['Sharpe_Ratio'] > portfolio.get('BuyHold_Sharpe_Ratio', 0):
            print(f"✓ Strategy has better risk-adjusted returns (Sharpe Ratio)")
        else:
            print(f"✗ Buy & Hold has better risk-adjusted returns (Sharpe Ratio)")

if __name__ == "__main__":
    # Day 3-4 Execution
    print("=" * 70)
    print("DAY 3-4: Backtesting and Performance Metrics")
    print("=" * 70)
    
    # Import Day 1 and Day 2 modules
    try:
        from data_acquisition import download_stock_data, engineer_features
        from strategy import apply_strategy_to_all_stocks
        from config import STOCKS, START_DATE_STR, END_DATE_STR, SMA_WINDOW, RSI_OVERSOLD
        
        print("\nStep 1: Loading data (running Day 1-2 steps)...")
        raw_data = download_stock_data(STOCKS, START_DATE_STR, END_DATE_STR)
        
        if not raw_data:
            print("\nERROR: No data available. Please run data_acquisition.py first.")
            exit(1)
        
        print("\nStep 2: Engineering features...")
        engineered_data = engineer_features(raw_data, sma_window=SMA_WINDOW)
        
        if not engineered_data:
            print("\nERROR: Feature engineering failed.")
            exit(1)
        
        print("\nStep 3: Applying strategy...")
        strategy_data = apply_strategy_to_all_stocks(
            engineered_data, 
            sma_window=SMA_WINDOW, 
            rsi_oversold=RSI_OVERSOLD
        )
        
        if not strategy_data:
            print("\nERROR: Strategy application failed.")
            exit(1)
        
    except ImportError as e:
        print(f"\nERROR: Could not import required modules: {e}")
        print("Please ensure all Day 1-2 files are in the same directory")
        exit(1)
    
    # Step 4: Backtest
    print("\nStep 4: Backtesting strategy...")
    metrics_dict, returns_list = backtest_all_stocks(strategy_data)
    
    if not metrics_dict:
        print("\nERROR: Backtesting failed")
        exit(1)
    
    # Step 5: Display summary
    print("\nStep 5: Performance Summary")
    display_performance_summary(metrics_dict)
    
    print("\n" + "=" * 70)
    print("DAY 3-4 COMPLETE!")
    print("=" * 70)
    print("\nNext step: Run optimization.py and visualization.py (Day 5-6)")

