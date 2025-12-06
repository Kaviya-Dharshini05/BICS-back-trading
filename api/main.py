"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.endpoints import data, strategy, backtest

# Create FastAPI app
app = FastAPI(
    title="Trading Strategy Backtesting API",
    description="REST API for algorithmic trading strategy backtesting",
    version="1.0.0"
)

# Add CORS middleware (allow frontend to access API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(data.router)
app.include_router(strategy.router)
app.include_router(backtest.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Trading Strategy Backtesting API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "data": "/data",
            "strategy": "/strategy",
            "backtest": "/backtest"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"}
    )

