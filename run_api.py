"""
Run the FastAPI server
"""
import uvicorn
import sys

# Default port, can be overridden with command line argument
DEFAULT_PORT = 8080

if __name__ == "__main__":
    # Allow port to be specified as command line argument
    port = int(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_PORT
    
    print(f"Starting server on port {port}...")
    print(f"API Documentation: http://localhost:{port}/docs")
    print(f"Health Check: http://localhost:{port}/health")
    print("Press CTRL+C to stop the server\n")
    
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )

