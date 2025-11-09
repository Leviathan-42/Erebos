#!/usr/bin/env python3
"""Quick test to see if the proxy server is responding."""
import urllib.request
import urllib.error
import sys

try:
    print("Testing proxy server connection...")
    url = "http://localhost:8080/proxy?url=https://httpbin.org/get"
    print(f"Requesting: {url}")
    
    req = urllib.request.Request(url)
    req.add_header('User-Agent', 'Erebos-Test')
    
    with urllib.request.urlopen(req, timeout=5) as response:
        print(f"[OK] Success! Status: {response.getcode()}")
        data = response.read()
        print(f"[OK] Response length: {len(data)} bytes")
        print(f"[OK] Content-Type: {response.headers.get('Content-Type', 'unknown')}")
        print("\nFirst 200 characters of response:")
        print(data[:200].decode('utf-8', errors='ignore'))
        sys.exit(0)
        
except urllib.error.URLError as e:
    print(f"[ERROR] Connection error: {e}")
    if hasattr(e, 'reason'):
        print(f"  Reason: {e.reason}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Unexpected error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

