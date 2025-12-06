"""
Script to check if the server is running and accessible
"""
import requests
import socket
import sys

def check_port(port):
    """Check if a port is open"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result == 0

def test_server(port):
    """Test if server is responding"""
    try:
        response = requests.get(f"http://localhost:{port}/health", timeout=2)
        return response.status_code == 200, response.json()
    except requests.exceptions.ConnectionError:
        return False, None
    except Exception as e:
        return False, str(e)

if __name__ == "__main__":
    print("=" * 60)
    print("Server Connection Checker")
    print("=" * 60)
    
    # Check common ports
    ports_to_check = [5000, 8080, 8000, 3000, 9000]
    
    print("\nChecking if server is running on common ports...")
    for port in ports_to_check:
        is_open = check_port(port)
        if is_open:
            print(f"✓ Port {port} is OPEN")
            # Test if it's our API
            is_api, response = test_server(port)
            if is_api:
                print(f"  ✓ API is responding on port {port}")
                print(f"  ✓ Health check: {response}")
                print(f"\n  Access your API at: http://localhost:{port}/docs")
                sys.exit(0)
            else:
                print(f"  ✗ Port {port} is open but not our API")
        else:
            print(f"✗ Port {port} is CLOSED")
    
    print("\n" + "=" * 60)
    print("No server found running!")
    print("=" * 60)
    print("\nTo start the server:")
    print("  1. Open a terminal")
    print("  2. Navigate to the project directory")
    print("  3. Run: python run_api.py")
    print("\nOr specify a port:")
    print("  python run_api.py 5000")
    print("=" * 60)

