#!/usr/bin/env python3
"""Test what MIME type is actually being sent for JS files."""
import urllib.request
import urllib.error

test_urls = [
    "http://localhost:8080/runtime.8e495aa41e31d636.js",
    "http://localhost:8080/polyfills.6ea2b81353f9008b.js",
    "http://localhost:8080/vendor.9e4fea324c68e490.js",
    "http://localhost:8080/main.3349a703a6f800e6.js",
]

print("Testing MIME types for JavaScript files...")
print("=" * 60)

for url in test_urls:
    try:
        req = urllib.request.Request(url)
        req.add_header('User-Agent', 'Mozilla/5.0')
        
        with urllib.request.urlopen(req, timeout=5) as response:
            content_type = response.headers.get('Content-Type', 'NOT SET')
            status = response.getcode()
            print(f"\n{url}")
            print(f"  Status: {status}")
            print(f"  Content-Type: {content_type}")
            
            # Check if it's correct
            if 'javascript' in content_type.lower():
                print(f"  ✓ CORRECT MIME TYPE")
            elif 'text/plain' in content_type.lower():
                print(f"  ✗ WRONG - Still text/plain!")
            else:
                print(f"  ? Unexpected: {content_type}")
                
    except urllib.error.HTTPError as e:
        print(f"\n{url}")
        print(f"  Status: {e.code}")
        print(f"  Content-Type: {e.headers.get('Content-Type', 'NOT SET')}")
        print(f"  Error: {e.reason}")
    except Exception as e:
        print(f"\n{url}")
        print(f"  Error: {type(e).__name__}: {e}")

print("\n" + "=" * 60)

