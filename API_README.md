# Trading Strategy Backtesting API

FastAPI integration for the algorithmic trading strategy backtesting project.

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the API Server

```bash
python run_api.py
```

The server will start at: **http://localhost:8080** (default port)

### 3. Access API Documentation

- **Swagger UI**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc
- **Health Check**: http://localhost:8080/health

**Note**: If port 8080 is also in use, you can specify a different port:
```bash
python run_api.py 5000  # Use port 5000
```

## API Endpoints

### Data Endpoints (`/data`)

#### Download Stock Data
```bash
POST /data/download
```
Request body:
```json
{
  "tickers": ["AAPL", "MSFT"],
  "start_date": "2020-01-01",
  "end_date": "2023-12-31"
}
```

#### Get Available Tickers
```bash
GET /data/tickers
```

### Strategy Endpoints (`/strategy`)

#### Generate Trading Signals
```bash
POST /strategy/signals
```
Request body:
```json
{
  "ticker": "AAPL",
  "start_date": "2023-01-01",
  "end_date": "2023-12-31",
  "sma_window": 20,
  "rsi_oversold": 30
}
```

#### Get Default Parameters
```bash
GET /strategy/parameters
```

### Backtesting Endpoints (`/backtest`)

#### Run Custom Backtest
```bash
POST /backtest/run
```
Request body:
```json
{
  "tickers": ["AAPL", "MSFT", "GOOGL"],
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "sma_window": 20,
  "rsi_period": 14,
  "rsi_oversold": 30
}
```

#### Quick Backtest (Default Parameters)
```bash
GET /backtest/quick
```

## Example Usage

### Using cURL

#### Quick Backtest
```bash
curl http://localhost:8080/backtest/quick
```

#### Custom Backtest
```bash
curl -X POST "http://localhost:8080/backtest/run" \
  -H "Content-Type: application/json" \
  -d '{
    "tickers": ["AAPL", "MSFT"],
    "start_date": "2020-01-01",
    "end_date": "2023-12-31",
    "sma_window": 20,
    "rsi_oversold": 30
  }'
```

#### Get Trading Signals
```bash
curl -X POST "http://localhost:8080/strategy/signals" \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "AAPL",
    "start_date": "2023-01-01",
    "end_date": "2023-12-31",
    "sma_window": 20,
    "rsi_oversold": 30
  }'
```

### Using Python

```python
import requests

# Quick backtest
response = requests.get("http://localhost:8080/backtest/quick")
print(response.json())

# Custom backtest
data = {
    "tickers": ["AAPL", "MSFT"],
    "start_date": "2020-01-01",
    "end_date": "2023-12-31",
    "sma_window": 20,
    "rsi_oversold": 30
}
response = requests.post("http://localhost:8080/backtest/run", json=data)
print(response.json())
```

## Response Format

### Backtest Response
```json
{
  "success": true,
  "message": "Backtest completed successfully",
  "execution_time": 12.34,
  "portfolio_metrics": {
    "Total_Strategy_Return": 45.67,
    "Total_BuyHold_Return": 38.90,
    "Sharpe_Ratio": 1.23,
    "Max_Drawdown": 12.34,
    "Win_Rate": 65.43
  },
  "stock_metrics": [
    {
      "ticker": "AAPL",
      "Total_Strategy_Return": 50.12,
      "Sharpe_Ratio": 1.45,
      ...
    }
  ]
}
```

## Project Structure

```
BICS/
├── api/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   └── endpoints/
│       ├── __init__.py
│       ├── data.py          # Data endpoints
│       ├── strategy.py      # Strategy endpoints
│       └── backtest.py      # Backtesting endpoints
├── config.py
├── data_acquisition.py
├── strategy.py
├── backtesting.py
├── run_api.py              # Server launcher
└── requirements.txt
```

## Features

- ✅ RESTful API for all backtesting operations
- ✅ Automatic API documentation (Swagger/OpenAPI)
- ✅ Request/Response validation with Pydantic
- ✅ CORS enabled for frontend integration
- ✅ Error handling and validation
- ✅ Health check endpoint

## Next Steps

1. Build a frontend dashboard (React/Vue)
2. Add authentication (JWT tokens)
3. Add caching for faster responses
4. Add database storage for results
5. Add WebSocket support for real-time updates

