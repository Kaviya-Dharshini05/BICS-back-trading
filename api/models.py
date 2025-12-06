"""
Pydantic models for API request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class BacktestRequest(BaseModel):
    """Request model for backtesting"""
    tickers: List[str] = Field(..., description="List of stock tickers")
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    sma_window: int = Field(20, ge=5, le=100, description="SMA window")
    rsi_period: int = Field(14, ge=5, le=30, description="RSI period")
    rsi_oversold: int = Field(30, ge=10, le=50, description="RSI oversold threshold")

class StockDataRequest(BaseModel):
    """Request model for stock data"""
    tickers: List[str] = Field(..., description="List of stock tickers")
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")

class SignalRequest(BaseModel):
    """Request model for signal generation"""
    ticker: str = Field(..., description="Stock ticker")
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    sma_window: int = Field(20, ge=5, le=100)
    rsi_oversold: int = Field(30, ge=10, le=50)

class PerformanceMetrics(BaseModel):
    """Response model for performance metrics"""
    ticker: str
    total_strategy_return: float
    total_buyhold_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    excess_return: float
    volatility: float

class BacktestResponse(BaseModel):
    """Response model for backtest results"""
    success: bool
    message: str
    portfolio_metrics: Optional[Dict[str, Any]] = None
    stock_metrics: Optional[List[Dict[str, Any]]] = None
    execution_time: Optional[float] = None

class StockDataResponse(BaseModel):
    """Response model for stock data"""
    ticker: str
    date_range: Dict[str, str]
    total_rows: int
    columns: List[str]
    sample_data: Optional[List[Dict[str, Any]]] = None

class SignalResponse(BaseModel):
    """Response model for trading signals"""
    ticker: str
    total_signals: int
    total_positions: int
    signal_frequency: float
    recent_signals: List[Dict[str, Any]]

