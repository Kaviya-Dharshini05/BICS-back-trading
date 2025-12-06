"""
Simple script to test API endpoints
"""
import requests
import json

# Change this port if you're using a different port
PORT = 8080
BASE_URL = f"http://localhost:{PORT}"

def test_endpoint(url, method="GET", data=None):
    """Test an API endpoint"""
    try:
        if method == "GET":
            response = requests.get(url, timeout=5)
        else:
            response = requests.post(url, json=data, timeout=5)
        
        print(f"\n{'='*60}")
        print(f"Testing: {url}")
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        return response
    except requests.exceptions.ConnectionError:
        print(f"\n{'='*60}")
        print(f"ERROR: Cannot connect to {url}")
        print("Make sure the server is running:")
        print("  python run_api.py")
        return None
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

if __name__ == "__main__":
    print("Testing Trading Strategy Backtesting API")
    print("="*60)
    
    # Test 1: Health check
    test_endpoint(f"{BASE_URL}/health")
    
    # Test 2: Root endpoint
    test_endpoint(f"{BASE_URL}/")
    
    # Test 3: Get available tickers
    test_endpoint(f"{BASE_URL}/data/tickers")
    
    # Test 4: Get default parameters
    test_endpoint(f"{BASE_URL}/strategy/parameters")
    
    print("\n" + "="*60)
    print(f"To test more endpoints, visit: http://localhost:{PORT}/docs")
    print("="*60)

