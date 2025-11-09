#!/usr/bin/env python3
"""
Quick test to verify Erebos proxy server is running on port 8080.
"""

import urllib.request
import sys

def test_proxy():
    """Test if the proxy server is responding."""
    try:
        # Test basic connection
        proxy_url = "http://localhost:8080/proxy?url=https://httpbin.org/get"
        print("Testing Erebos proxy server...")
        print(f"Request URL: {proxy_url}\n")
        
        req = urllib.request.Request(proxy_url)
        req.add_header('User-Agent', 'Erebos-Test')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            print(f"✅ SUCCESS! Server is running on port 8080")
            print(f"Status Code: {response.getcode()}")
            print(f"Response Headers:")
            
            # Check for CORS headers
            cors_origin = response.headers.get('Access-Control-Allow-Origin', 'NOT FOUND')
            print(f"  - Access-Control-Allow-Origin: {cors_origin}")
            
            if cors_origin == '*':
                print("\n✅ CORS headers are present!")
            else:
                print("\n⚠️  CORS headers might be missing!")
            
            print(f"\nFirst 200 characters of response:")
            print(response.read(200).decode('utf-8', errors='ignore'))
            
    except ConnectionRefusedError:
        print("❌ ERROR: Cannot connect to server on port 8080")
        print("\nMake sure you've started Erebos:")
        print("  python erebos.py")
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"❌ ERROR: {e}")
        print("\nMake sure the server is running on port 8080")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: {e}")
        sys.exit(1)

if __name__ == '__main__':
    test_proxy()

