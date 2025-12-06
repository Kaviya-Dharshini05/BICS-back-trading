"""
API endpoints for trading strategy operations
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
import pandas as pd

from api.models import SignalRequest, SignalResponse
from data_acquisition import download_stock_data, engineer_features
from strategy import generate_signals, analyze_signals

router = APIRouter(prefix="/strategy", tags=["Strategy"])

@router.post("/signals", response_model=SignalResponse)
async def get_signals(request: SignalRequest):
    """
    Generate trading signals for a single stock
    
    Returns buy/sell signals based on mean-reversion strategy
    """
    try:
        # Download and engineer data
        raw_data = download_stock_data(
            [request.ticker], 
            request.start_date, 
            request.end_date
        )
        
        if request.ticker not in raw_data:
            raise HTTPException(
                status_code=404, 
                detail=f"No data found for ticker: {request.ticker}"
            )
        
        engineered_data = engineer_features(raw_data)
        
        if request.ticker not in engineered_data:
            raise HTTPException(
                status_code=500, 
                detail="Feature engineering failed"
            )
        
        # Generate signals
        df = engineered_data[request.ticker]
        df_with_signals = generate_signals(
            df, 
            sma_window=request.sma_window, 
            rsi_oversold=request.rsi_oversold
        )
        
        # Get signal statistics
        total_signals = df_with_signals['Signal'].sum()
        total_positions = df_with_signals['Position'].sum()
        signal_frequency = (total_signals / len(df_with_signals)) * 100
        
        # Get recent signals
        buy_signals = df_with_signals[df_with_signals['Signal'] == 1]
        recent_signals = []
        
        for date in buy_signals.index[-5:]:
            row = df_with_signals.loc[date]
            recent_signals.append({
                "date": str(date.date()),
                "close": float(row['Close']),
                "sma": float(row['SMA']),
                "rsi": float(row['RSI'])
            })
        
        return SignalResponse(
            ticker=request.ticker,
            total_signals=int(total_signals),
            total_positions=int(total_positions),
            signal_frequency=round(signal_frequency, 2),
            recent_signals=recent_signals
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating signals: {str(e)}")

@router.get("/parameters")
async def get_default_parameters():
    """
    Get default strategy parameters
    """
    from config import SMA_WINDOW, RSI_PERIOD, RSI_OVERSOLD
    return {
        "sma_window": SMA_WINDOW,
        "rsi_period": RSI_PERIOD,
        "rsi_oversold": RSI_OVERSOLD
    }

