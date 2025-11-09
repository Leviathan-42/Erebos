#!/usr/bin/env python3
"""Test GeForce Now through the proxy."""
import urllib.request
import urllib.error
import sys

url = "http://localhost:8080/proxy?url=https://play.geforcenow.com"
print(f"Testing: {url}")

req = urllib.request.Request(url)
req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

try:
    with urllib.request.urlopen(req, timeout=10) as response:
        print(f"[OK] Status: {response.getcode()}")
        data = response.read()
        print(f"[OK] Response length: {len(data)} bytes")
        print(f"[OK] Content-Type: {response.headers.get('Content-Type', 'unknown')}")
        print("\nFirst 500 characters:")
        print(data[:500].decode('utf-8', errors='ignore'))
except urllib.error.URLError as e:
    print(f"[ERROR] URLError: {e}")
    if hasattr(e, 'reason'):
        print(f"  Reason: {e.reason}")
except Exception as e:
    print(f"[ERROR] {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

