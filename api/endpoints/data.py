"""
API endpoints for stock data operations
"""
from fastapi import APIRouter, HTTPException
from typing import List
import pandas as pd
from datetime import datetime

from api.models import StockDataRequest, StockDataResponse
from data_acquisition import download_stock_data, engineer_features
from config import SMA_WINDOW, RSI_PERIOD

router = APIRouter(prefix="/data", tags=["Data"])

@router.post("/download", response_model=List[StockDataResponse])
async def download_data(request: StockDataRequest):
    """
    Download stock data and calculate technical indicators
    
    Returns OHLCV data with SMA and RSI for specified tickers
    """
    try:
        # Download data
        raw_data = download_stock_data(
            request.tickers, 
            request.start_date, 
            request.end_date
        )
        
        if not raw_data:
            raise HTTPException(status_code=404, detail="No data downloaded")
        
        # Engineer features
        engineered_data = engineer_features(
            raw_data, 
            sma_window=SMA_WINDOW, 
            rsi_period=RSI_PERIOD
        )
        
        # Format response
        responses = []
        for ticker, df in engineered_data.items():
            # Convert DataFrame to dict for sample data
            sample_df = df.head(10)
            sample_data = []
            
            for idx, row in sample_df.iterrows():
                record = {
                    'Date': str(idx.date()) if hasattr(idx, 'date') else str(idx),
                    'Open': float(row['Open']),
                    'High': float(row['High']),
                    'Low': float(row['Low']),
                    'Close': float(row['Close']),
                    'Volume': float(row['Volume']),
                    'SMA': float(row['SMA']),
                    'RSI': float(row['RSI']),
                    'Daily_Return': float(row['Daily_Return'])
                }
                sample_data.append(record)
            
            response = StockDataResponse(
                ticker=ticker,
                date_range={
                    "start": str(df.index[0].date()),
                    "end": str(df.index[-1].date())
                },
                total_rows=len(df),
                columns=list(df.columns),
                sample_data=sample_data
            )
            responses.append(response)
        
        return responses
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading data: {str(e)}")

@router.get("/tickers")
async def get_available_tickers():
    """
    Get list of available stock tickers from config
    """
    from config import STOCKS
    return {"tickers": STOCKS, "count": len(STOCKS)}

