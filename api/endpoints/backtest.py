"""
API endpoints for backtesting operations
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any, List
import time

from api.models import BacktestRequest, BacktestResponse, PerformanceMetrics
from data_acquisition import download_stock_data, engineer_features
from strategy import apply_strategy_to_all_stocks
from backtesting import backtest_all_stocks, display_performance_summary

router = APIRouter(prefix="/backtest", tags=["Backtesting"])

@router.post("/run", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """
    Run a complete backtest with custom parameters
    
    Returns performance metrics for strategy vs buy & hold
    """
    start_time = time.time()
    
    try:
        # Step 1: Download data
        raw_data = download_stock_data(
            request.tickers,
            request.start_date,
            request.end_date
        )
        
        if not raw_data:
            raise HTTPException(
                status_code=404, 
                detail="No data downloaded for specified tickers"
            )
        
        # Step 2: Engineer features
        engineered_data = engineer_features(
            raw_data,
            sma_window=request.sma_window,
            rsi_period=14  # RSI period is typically fixed
        )
        
        if not engineered_data:
            raise HTTPException(
                status_code=500,
                detail="Feature engineering failed"
            )
        
        # Step 3: Apply strategy
        strategy_data = apply_strategy_to_all_stocks(
            engineered_data,
            sma_window=request.sma_window,
            rsi_oversold=request.rsi_oversold
        )
        
        if not strategy_data:
            raise HTTPException(
                status_code=500,
                detail="Strategy application failed"
            )
        
        # Step 4: Backtest
        metrics_dict, returns_list = backtest_all_stocks(strategy_data)
        
        if not metrics_dict:
            raise HTTPException(
                status_code=500,
                detail="Backtesting failed"
            )
        
        # Format response
        execution_time = time.time() - start_time
        
        # Extract portfolio metrics
        portfolio_metrics = None
        if 'PORTFOLIO' in metrics_dict:
            portfolio_metrics = metrics_dict['PORTFOLIO']
        
        # Extract stock metrics
        stock_metrics = []
        for ticker, metrics in metrics_dict.items():
            if ticker != 'PORTFOLIO':
                stock_metrics.append({
                    "ticker": ticker,
                    **metrics
                })
        
        return BacktestResponse(
            success=True,
            message="Backtest completed successfully",
            portfolio_metrics=portfolio_metrics,
            stock_metrics=stock_metrics,
            execution_time=round(execution_time, 2)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Backtest error: {str(e)}"
        )

@router.get("/quick")
async def quick_backtest():
    """
    Run a quick backtest with default parameters and stocks
    """
    from config import STOCKS, START_DATE_STR, END_DATE_STR, SMA_WINDOW, RSI_OVERSOLD
    
    request = BacktestRequest(
        tickers=STOCKS,
        start_date=START_DATE_STR,
        end_date=END_DATE_STR,
        sma_window=SMA_WINDOW,
        rsi_oversold=RSI_OVERSOLD
    )
    
    return await run_backtest(request)

