#!/usr/bin/env python3
"""
Erebos - A lightweight, localhost-based proxy server.
In the shadows, every connection finds its path.
"""

import http.server
import socketserver
import urllib.request
import urllib.parse
import json
import hashlib
import hmac
import base64
import gzip
import zlib
import re
import socket
import threading
from datetime import datetime
from typing import Optional, Tuple

# Configuration
PROXY_HOST = 'localhost'
PROXY_PORT = 8080
WEB_PORT = 8081

# Encryption key (in production, this should be configurable)
ENCRYPTION_KEY = b'erebos_shadow_key_2024'


class EncryptedProxyHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler with encrypted routing capabilities."""
    
    def log_message(self, format, *args):
        """Suppress default logging for stealth operation."""
        pass
    
    def _get_encryption_token(self, path: str) -> str:
        """Generate encryption token for path routing."""
        timestamp = datetime.now().strftime('%Y%m%d%H')
        message = f"{path}:{timestamp}".encode()
        token = hmac.new(ENCRYPTION_KEY, message, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(token).decode()[:16]
    
    def _decrypt_path(self, encrypted_path: str) -> Optional[str]:
        """Decrypt and validate routing path."""
        # Simple validation - in production, implement proper decryption
        if not encrypted_path or len(encrypted_path) < 3:
            return None
        return encrypted_path
    
    def do_GET(self):
        """Handle GET requests."""
        self._proxy_request()
    
    def do_POST(self):
        """Handle POST requests."""
        self._proxy_request()
    
    def do_PUT(self):
        """Handle PUT requests."""
        self._proxy_request()
    
    def do_DELETE(self):
        """Handle DELETE requests."""
        self._proxy_request()
    
    def do_HEAD(self):
        """Handle HEAD requests."""
        self._proxy_request()
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests (CORS preflight)."""
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()
        # Send empty body
        self.wfile.write(b'')
    
    def _is_websocket_upgrade(self) -> bool:
        """Check if this is a WebSocket upgrade request."""
        connection = self.headers.get('Connection', '').lower()
        upgrade = self.headers.get('Upgrade', '').lower()
        return 'upgrade' in connection and 'websocket' in upgrade
    
    def _generate_websocket_accept(self, key: str) -> str:
        """Generate WebSocket accept key for handshake."""
        websocket_magic = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
        accept_string = key + websocket_magic
        accept_bytes = hashlib.sha1(accept_string.encode()).digest()
        return base64.b64encode(accept_bytes).decode()
    
    def _handle_websocket_upgrade(self):
        """Handle WebSocket upgrade request and proxy the connection."""
        try:
            # Parse target URL
            parsed_path = urllib.parse.urlparse(self.path)
            query_params = urllib.parse.parse_qs(parsed_path.query)
            
            target_url = None
            if 'url' in query_params:
                target_url = query_params['url'][0]
            
            if not target_url:
                # Try to infer from Referer
                referer = self.headers.get('Referer', '')
                if referer:
                    try:
                        referer_parsed = urllib.parse.urlparse(referer)
                        if 'url=' in referer_parsed.query:
                            ref_params = urllib.parse.parse_qs(referer_parsed.query)
                            if 'url' in ref_params:
                                original_url = ref_params['url'][0]
                                original_parsed = urllib.parse.urlparse(original_url)
                                target_url = f"{original_parsed.scheme}://{original_parsed.netloc}{parsed_path.path}"
                                if parsed_path.query:
                                    target_url += f"?{parsed_path.query}"
                    except:
                        pass
            
            if not target_url or not target_url.startswith(('http://', 'https://', 'ws://', 'wss://')):
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'WebSocket proxy error: Invalid target URL')
                return
            
            # Convert http/https to ws/wss
            if target_url.startswith('https://'):
                ws_url = target_url.replace('https://', 'wss://', 1)
            elif target_url.startswith('http://'):
                ws_url = target_url.replace('http://', 'ws://', 1)
            else:
                ws_url = target_url
            
            # Parse WebSocket URL
            parsed_ws = urllib.parse.urlparse(ws_url)
            host = parsed_ws.hostname
            port = parsed_ws.port or (443 if parsed_ws.scheme == 'wss' else 80)
            path = parsed_ws.path or '/'
            if parsed_ws.query:
                path += '?' + parsed_ws.query
            
            # Get WebSocket key from headers
            ws_key = self.headers.get('Sec-WebSocket-Key', '')
            if not ws_key:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'WebSocket proxy error: Missing Sec-WebSocket-Key')
                return
            
            # Create socket connection to target
            try:
                if parsed_ws.scheme == 'wss':
                    import ssl
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(10)
                    sock.connect((host, port))
                    context = ssl.create_default_context()
                    sock = context.wrap_socket(sock, server_hostname=host)
                else:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(10)
                    sock.connect((host, port))
                
                # Build WebSocket upgrade request
                upgrade_request = f"GET {path} HTTP/1.1\r\n"
                upgrade_request += f"Host: {host}:{port}\r\n"
                
                # Forward relevant headers
                headers_to_forward = [
                    'Upgrade', 'Connection', 'Sec-WebSocket-Key', 'Sec-WebSocket-Version',
                    'Sec-WebSocket-Protocol', 'Sec-WebSocket-Extensions', 'Origin'
                ]
                for header in headers_to_forward:
                    value = self.headers.get(header)
                    if value:
                        upgrade_request += f"{header}: {value}\r\n"
                
                upgrade_request += "\r\n"
                
                # Send upgrade request
                sock.sendall(upgrade_request.encode())
                
                # Read response
                response_data = b''
                while b'\r\n\r\n' not in response_data:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    response_data += chunk
                
                # Parse response
                response_lines = response_data.split(b'\r\n\r\n', 1)
                response_header = response_lines[0].decode('utf-8', errors='ignore')
                response_body = response_lines[1] if len(response_lines) > 1 else b''
                
                # Check if upgrade was successful
                if '101' in response_header or 'Switching Protocols' in response_header:
                    # Send upgrade response to client
                    self.send_response(101, 'Switching Protocols')
                    self.send_header('Upgrade', 'websocket')
                    self.send_header('Connection', 'Upgrade')
                    
                    # Extract and forward Sec-WebSocket-Accept from server response
                    for line in response_header.split('\r\n'):
                        if line.lower().startswith('sec-websocket-accept:'):
                            accept_value = line.split(':', 1)[1].strip()
                            self.send_header('Sec-WebSocket-Accept', accept_value)
                        elif line.lower().startswith('sec-websocket-protocol:'):
                            protocol_value = line.split(':', 1)[1].strip()
                            self.send_header('Sec-WebSocket-Protocol', protocol_value)
                    
                    self.end_headers()
                    
                    # Now proxy WebSocket frames bidirectionally
                    self._proxy_websocket_frames(sock)
                else:
                    # Forward the error response
                    self.send_response(502)
                    self.end_headers()
                    self.wfile.write(response_data)
                    
            except Exception as e:
                self.send_response(502)
                self.end_headers()
                self.wfile.write(f'WebSocket proxy error: {str(e)}'.encode())
                
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(f'WebSocket error: {str(e)}'.encode())
    
    def _proxy_websocket_frames(self, remote_sock):
        """Proxy WebSocket frames bidirectionally between client and server."""
        # Get the raw socket from the connection
        # After sending 101 response, we need to use the raw socket
        client_sock = self.connection
        client_sock.settimeout(0.1)
        remote_sock.settimeout(0.1)
        
        # Flush any remaining data
        try:
            self.wfile.flush()
        except:
            pass
        
        def forward_data(source, dest, name):
            """Forward data from source to destination."""
            try:
                while True:
                    data = source.recv(4096)
                    if not data:
                        break
                    dest.sendall(data)
            except (socket.timeout, OSError, ConnectionError, BrokenPipeError):
                pass
            except Exception:
                pass
        
        # Start forwarding threads
        client_to_server = threading.Thread(
            target=forward_data,
            args=(client_sock, remote_sock, 'client->server'),
            daemon=True
        )
        server_to_client = threading.Thread(
            target=forward_data,
            args=(remote_sock, client_sock, 'server->client'),
            daemon=True
        )
        
        client_to_server.start()
        server_to_client.start()
        
        # Wait for threads to complete (with timeout)
        client_to_server.join(timeout=3600)  # 1 hour max
        server_to_client.join(timeout=1)  # Short timeout after first thread ends
        
        # Clean up - only close remote socket, not client socket
        # The HTTP server framework manages the client connection
        try:
            remote_sock.close()
        except:
            pass
        # Don't close client_sock - let the HTTP server handle it
    
    def _send_cors_headers(self):
        """Send CORS headers to allow cross-origin requests."""
        origin = self.headers.get('Origin')
        # Use specific origin if provided, otherwise use * (but not with credentials)
        if origin and ('localhost' in origin or '127.0.0.1' in origin):
            self.send_header('Access-Control-Allow-Origin', origin)
            self.send_header('Access-Control-Allow-Credentials', 'true')
        else:
            self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, HEAD, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Proxy-Request, Accept, User-Agent, Upgrade, Connection, Sec-WebSocket-Key, Sec-WebSocket-Version, Sec-WebSocket-Protocol, Sec-WebSocket-Extensions')
        self.send_header('Access-Control-Expose-Headers', 'Upgrade, Connection, Sec-WebSocket-Accept, Sec-WebSocket-Protocol')
        self.send_header('Access-Control-Max-Age', '3600')
    
    def _rewrite_html_urls(self, html_content: str, base_url: str) -> str:
        """Rewrite URLs in HTML to go through the proxy."""
        try:
            parsed_base = urllib.parse.urlparse(base_url)
            base_domain = f"{parsed_base.scheme}://{parsed_base.netloc}"
            
            def proxy_url(match):
                """Convert a URL to proxy URL format."""
                url = match.group(1) or match.group(2) or match.group(3)
                if not url:
                    return match.group(0)
                
                # Skip data URLs, javascript:, mailto:, etc.
                if any(url.startswith(prefix) for prefix in ['data:', 'javascript:', 'mailto:', '#', 'about:']):
                    return match.group(0)
                
                # Convert relative URLs to absolute
                if url.startswith('//'):
                    url = parsed_base.scheme + ':' + url
                elif url.startswith('/'):
                    url = base_domain + url
                elif not url.startswith(('http://', 'https://')):
                    # Relative URL - make absolute
                    url = urllib.parse.urljoin(base_url, url)
                
                # Ensure URL is absolute
                if url.startswith(('http://', 'https://')):
                    # Convert to proxy URL
                    proxy_path = f"http://localhost:8080/proxy?url={urllib.parse.quote(url, safe='')}"
                    return match.group(0).replace(url, proxy_path)
                
                return match.group(0)
            
            # Rewrite src attributes (including script tags with type="module")
            html_content = re.sub(
                r'(src=["\'])(https?://[^"\']+)(["\'])',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(m.group(2), safe="")}{m.group(3)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Also rewrite relative paths in src (like /runtime.js) - these need the full proxy URL
            html_content = re.sub(
                r'(src=["\'])(/[^"\']+\.(js|mjs|css))(["\'])',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(base_domain + m.group(2), safe="")}{m.group(4)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Rewrite href attributes
            html_content = re.sub(
                r'(href=["\'])(https?://[^"\']+)(["\'])',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(m.group(2), safe="")}{m.group(3)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Rewrite action attributes (forms)
            html_content = re.sub(
                r'(action=["\'])(https?://[^"\']+)(["\'])',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(m.group(2), safe="")}{m.group(3)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Rewrite relative URLs in src and href - use full proxy URLs with ?url= parameter
            # This ensures we always have context about the original domain
            html_content = re.sub(
                r'(src=["\'])(/[^"\']+)(["\'])',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(base_domain + m.group(2), safe="")}{m.group(3)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            html_content = re.sub(
                r'(href=["\'])(/[^"\']+)(["\'])',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(base_domain + m.group(2), safe="")}{m.group(3)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Also rewrite URLs in inline styles and data attributes
            html_content = re.sub(
                r'(url\(["\']?)(/[^"\'()]+)(["\']?\))',
                lambda m: f'{m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(base_domain + m.group(2), safe="")}{m.group(3)}',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Remove integrity attributes from script/link tags (they break when content is proxied)
            # Use more aggressive pattern to catch all variations
            html_content = re.sub(
                r'\s+integrity\s*=\s*["\'][^"\']+["\']',
                '',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Also remove any remaining integrity attributes that might have different spacing
            html_content = re.sub(
                r'\s+integrity\s*=\s*["\'][^"\']+["\']',
                '',
                html_content,
                flags=re.IGNORECASE
            )
            
            # Remove crossorigin="anonymous" that might interfere - only from script/link tags
            html_content = re.sub(
                r'(<script[^>]*)\s+crossorigin=["\'][^"\']*["\']',
                r'\1',
                html_content,
                flags=re.IGNORECASE
            )
            
            html_content = re.sub(
                r'(<link[^>]*)\s+crossorigin=["\'][^"\']*["\']',
                r'\1',
                html_content,
                flags=re.IGNORECASE
            )
            
        except Exception as e:
            # If rewriting fails, return original
            pass
        
        return html_content
    
    def _rewrite_js_urls(self, js_content: str, base_url: str) -> str:
        """Rewrite URLs in JavaScript to go through the proxy - be very careful not to break syntax."""
        try:
            parsed_base = urllib.parse.urlparse(base_url)
            base_domain = f"{parsed_base.scheme}://{parsed_base.netloc}"
            
            # Be very conservative with JavaScript rewriting to avoid syntax errors
            # Only rewrite obvious URL patterns that are safe
            
            # Rewrite fetch() calls - be careful with quotes
            js_content = re.sub(
                r"fetch\((['\"])(https?://[^'\"]+?)(['\"])",
                lambda m: f"fetch({m.group(1)}http://localhost:8080/proxy?url={urllib.parse.quote(m.group(2), safe='')}{m.group(3)})",
                js_content
            )
            
            # Rewrite XMLHttpRequest.open() - be careful with method and URL
            js_content = re.sub(
                r"(\.open\(['\"])(GET|POST|PUT|DELETE|HEAD|OPTIONS)(['\"],\s*['\"])(https?://[^'\"]+?)(['\"])",
                lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)}http://localhost:8080/proxy?url={urllib.parse.quote(m.group(4), safe='')}{m.group(5)}",
                js_content
            )
            
            # Skip rewriting URLs in complex expressions that might break syntax
            # Don't rewrite URLs in template literals, comments, or complex expressions
            
        except Exception as e:
            # If rewriting fails, return original to avoid breaking JavaScript
            pass
        
        return js_content
    
    def _rewrite_css_urls(self, css_content: str, base_url: str) -> str:
        """Rewrite URLs in CSS to go through the proxy."""
        try:
            parsed_base = urllib.parse.urlparse(base_url)
            base_domain = f"{parsed_base.scheme}://{parsed_base.netloc}"
            
            # Rewrite url() in CSS
            css_content = re.sub(
                r"url\((['\"]?)(https?://[^'\")]+)(['\"]?)\)",
                lambda m: f"url('http://localhost:8080/proxy?url={urllib.parse.quote(m.group(2), safe='')}')",
                css_content,
                flags=re.IGNORECASE
            )
            
            # Rewrite relative URLs
            css_content = re.sub(
                r"url\((['\"]?)(/[^'\")]+)(['\"]?)\)",
                lambda m: f"url('http://localhost:8080/proxy?url={urllib.parse.quote(base_domain + m.group(2), safe='')}')",
                css_content,
                flags=re.IGNORECASE
            )
            
        except:
            pass
        
        return css_content
    
    def _detect_mime_type(self, url: str, original_content_type: str = None) -> str:
        """Detect MIME type from file extension."""
        try:
            parsed = urllib.parse.urlparse(url)
            path = parsed.path.lower()
            
            # MIME type mapping
            mime_types = {
                '.js': 'application/javascript; charset=utf-8',
                '.mjs': 'application/javascript; charset=utf-8',
                '.json': 'application/json; charset=utf-8',
                '.html': 'text/html; charset=utf-8',
                '.htm': 'text/html; charset=utf-8',
                '.css': 'text/css; charset=utf-8',
                '.png': 'image/png',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.gif': 'image/gif',
                '.svg': 'image/svg+xml',
                '.webp': 'image/webp',
                '.woff': 'font/woff',
                '.woff2': 'font/woff2',
                '.ttf': 'font/ttf',
                '.otf': 'font/otf',
                '.eot': 'application/vnd.ms-fontobject',
                '.ico': 'image/x-icon',
                '.xml': 'application/xml',
                '.txt': 'text/plain; charset=utf-8',
                '.pdf': 'application/pdf',
                '.zip': 'application/zip',
            }
            
            # Check file extension
            for ext, mime in mime_types.items():
                if path.endswith(ext):
                    # If original content type is wrong (like text/plain for .js), override it
                    if original_content_type:
                        orig_lower = original_content_type.lower()
                        # Don't override if original is already correct
                        if mime.split(';')[0].lower() in orig_lower:
                            return original_content_type
                        # Override if original is obviously wrong
                        if 'javascript' in mime.lower() and ('text/plain' in orig_lower or 'application/json' in orig_lower):
                            return mime
                        if 'text/plain' in orig_lower and ext in ['.js', '.mjs', '.css', '.html']:
                            return mime
                    return mime
            
            # If no match and original exists, use it
            if original_content_type:
                return original_content_type
                
        except:
            pass
        
        return None
    
    def _proxy_request(self):
        """Core proxy logic - forwards requests silently."""
        try:
            # Check for WebSocket upgrade requests first
            if self._is_websocket_upgrade():
                self._handle_websocket_upgrade()
                return
            
            # Parse target URL from request path
            # Format: /proxy?url=<target_url>
            parsed_path = urllib.parse.urlparse(self.path)
            query_params = urllib.parse.parse_qs(parsed_path.query)
            
            # Check if this is a dashboard request
            if parsed_path.path == '/' or parsed_path.path == '/dashboard':
                self._serve_dashboard()
                return
            
            # Get target URL - check query param first
            target_url = None
            if 'url' in query_params:
                target_url = query_params['url'][0]
            else:
                # No URL param - might be a relative resource request
                # Try to infer from Referer header
                referer = self.headers.get('Referer', '')
                if referer:
                    try:
                        # Extract the original URL from the Referer
                        referer_parsed = urllib.parse.urlparse(referer)
                        
                        # Check if Referer is a proxy URL
                        if 'url=' in referer_parsed.query:
                            # Referer is a proxy URL - extract original
                            ref_params = urllib.parse.parse_qs(referer_parsed.query)
                            if 'url' in ref_params:
                                original_url = ref_params['url'][0]
                                original_parsed = urllib.parse.urlparse(original_url)
                                # Construct full URL for the resource
                                if parsed_path.path.startswith('/'):
                                    target_url = f"{original_parsed.scheme}://{original_parsed.netloc}{parsed_path.path}"
                                    if parsed_path.query:
                                        target_url += f"?{parsed_path.query}"
                        elif referer_parsed.netloc and referer_parsed.netloc.endswith(':8080'):
                            # Referer is localhost:8080 - might be a rewritten URL or direct request
                            # If Referer path contains proxy?url=, extract it
                            if 'proxy?url=' in referer or 'proxy?url=' in referer_parsed.query:
                                ref_params = urllib.parse.parse_qs(referer_parsed.query)
                                if 'url' in ref_params:
                                    original_url = ref_params['url'][0]
                                    original_parsed = urllib.parse.urlparse(original_url)
                                    if parsed_path.path.startswith('/'):
                                        target_url = f"{original_parsed.scheme}://{original_parsed.netloc}{parsed_path.path}"
                                        if parsed_path.query:
                                            target_url += f"?{parsed_path.query}"
                            # If Referer is just localhost:8080/path (no proxy query), try to infer
                            # by checking if path looks like it came from a known domain
                            elif parsed_path.path.startswith(('/youtubei/', '/s/', '/api/', '/_/')) or \
                                 any(domain in referer for domain in ['youtube.com', 'google.com', 'gstatic.com']):
                                # Looks like YouTube/Google resource - try common domains
                                # This is a heuristic - not perfect but better than nothing
                                if '/youtubei/' in parsed_path.path or '/s/' in parsed_path.path:
                                    target_url = f"https://www.youtube.com{parsed_path.path}"
                                    if parsed_path.query:
                                        target_url += f"?{parsed_path.query}"
                                elif any(ext in parsed_path.path.lower() for ext in ['.js', '.css', '.json', '.svg', '.png']):
                                    # Looks like a static resource - try google.com/gstatic.com
                                    if 'gstatic.com' in referer:
                                        target_url = f"https://www.gstatic.com{parsed_path.path}"
                                    elif 'google.com' in referer or 'youtube.com' in referer:
                                        # Try to infer from referer domain
                                        referer_domain = referer_parsed.netloc.replace(':8080', '').replace('localhost', '')
                                        if 'gstatic' in referer or 'gstatic' in referer_domain:
                                            target_url = f"https://www.gstatic.com{parsed_path.path}"
                                        else:
                                            target_url = f"https://www.youtube.com{parsed_path.path}"
                                    if parsed_path.query:
                                        target_url += f"?{parsed_path.query}" if '?' not in target_url else f"&{parsed_path.query}"
                    except Exception as e:
                        # Silently fail - will return error below
                        pass
            
            # If still no target URL, try to infer from common patterns (like GeForce Now)
            if not target_url:
                path_lower = parsed_path.path.lower()
                
                # Try common domain patterns for known apps
                # GeForce Now uses play.geforcenow.com
                # Check for GeForce Now patterns - expanded list
                geforce_patterns = [
                    'runtime.', 'polyfills.', 'vendor', 'main.',
                    'handle-', 'gfn-', 'gfn-service-worker',
                    'service-worker', 'sw.js'
                ]
                
                if any(pattern in path_lower for pattern in geforce_patterns):
                    # Looks like GeForce Now resources
                    target_url = f"https://play.geforcenow.com{parsed_path.path}"
                    if parsed_path.query:
                        target_url += f"?{parsed_path.query}"
                elif path_lower.startswith('/assets/'):
                    # Common asset path - try GeForce Now
                    target_url = f"https://play.geforcenow.com{parsed_path.path}"
                    if parsed_path.query:
                        target_url += f"?{parsed_path.query}"
                elif path_lower.endswith(('.js', '.mjs', '.css', '.woff', '.woff2', '.ttf', '.otf', '.webp', '.png', '.jpg', '.svg')):
                    # Any resource file without context - assume GeForce Now if we're on localhost:8080
                    # This is a heuristic but better than failing
                    target_url = f"https://play.geforcenow.com{parsed_path.path}"
                    if parsed_path.query:
                        target_url += f"?{parsed_path.query}"
            
            # If still no target URL, return error (but don't send JSON for JS/CSS files - send proper error)
            if not target_url:
                # Check if this looks like a resource file that should have been proxied
                path_lower = parsed_path.path.lower()
                if path_lower.endswith(('.js', '.mjs', '.css', '.json', '.woff', '.woff2', '.ttf', '.png', '.jpg', '.svg')):
                    # This is a resource file that should have been proxied but we lost context
                    # Send a more helpful error
                    self.send_response(400)
                    self._send_cors_headers()
                    # Send as the expected type, not JSON
                    if path_lower.endswith(('.js', '.mjs')):
                        self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                    elif path_lower.endswith('.css'):
                        self.send_header('Content-Type', 'text/css; charset=utf-8')
                    elif path_lower.endswith('.json'):
                        self.send_header('Content-Type', 'application/json')
                    else:
                        self.send_header('Content-Type', 'text/plain')
                    self.end_headers()
                    error_msg = "// Proxy Error: Missing URL context. Please reload the main page through the proxy."
                    self.wfile.write(error_msg.encode('utf-8'))
                else:
                    self.send_response(400)
                    self._send_cors_headers()
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Missing 'url' parameter"}).encode())
                return
            
            # Validate URL
            if not target_url.startswith(('http://', 'https://')):
                self.send_response(400)
                self._send_cors_headers()
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid URL format"}).encode())
                return
            
            # Read request body if present
            content_length = int(self.headers.get('Content-Length', 0))
            request_body = None
            if content_length > 0:
                request_body = self.rfile.read(content_length)
            
            # Create proxy request
            # Forward Connection: Upgrade headers for streaming/upgrade requests
            headers_to_exclude = ['host', 'content-length']
            connection_header = self.headers.get('Connection', '').lower()
            # Don't exclude Connection header if it contains 'upgrade' (needed for streaming)
            if 'upgrade' not in connection_header:
                headers_to_exclude.append('connection')
            
            # Build headers from client request
            # IMPORTANT: Forward cookies - GeForce Now requires authentication cookies
            proxy_headers = {k: v for k, v in self.headers.items() 
                           if k.lower() not in headers_to_exclude}
            
            # Ensure cookies are forwarded (critical for GeForce Now)
            if 'Cookie' in self.headers:
                proxy_headers['Cookie'] = self.headers['Cookie']
            
            # Ensure we have a User-Agent (some sites like GeForce Now require it)
            if 'User-Agent' not in proxy_headers:
                proxy_headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            
            # Parse URL path early so we can use it for header decisions
            url_path = urllib.parse.urlparse(target_url).path.lower()
            
            # Add Referer header if missing - GeForce Now often checks this
            # Scramjet forces Referer to the client URL, but we'll use the target domain for same-origin
            if 'Referer' not in proxy_headers:
                # Set Referer to the GeForce Now domain for same-origin requests
                parsed_target = urllib.parse.urlparse(target_url)
                if 'geforcenow.com' in parsed_target.netloc:
                    # For GeForce Now, use the main page as referer for resources
                    if url_path.endswith(('.js', '.mjs', '.css', '.woff', '.woff2', '.png', '.jpg', '.svg')):
                        # Resource request - refer to the main page
                        proxy_headers['Referer'] = f"{parsed_target.scheme}://{parsed_target.netloc}/"
                    else:
                        # Main page request
                        proxy_headers['Referer'] = f"{parsed_target.scheme}://{parsed_target.netloc}/"
            
            # Add Origin header if missing
            if 'Origin' not in proxy_headers:
                parsed_target = urllib.parse.urlparse(target_url)
                if 'geforcenow.com' in parsed_target.netloc:
                    proxy_headers['Origin'] = f"{parsed_target.scheme}://{parsed_target.netloc}"
            
            # Add Accept headers for better compatibility
            if url_path.endswith(('.js', '.mjs')):
                if 'Accept' not in proxy_headers:
                    proxy_headers['Accept'] = '*/*'
                # Add Sec-Fetch-* headers for JavaScript files (critical for modern sites)
                if 'Sec-Fetch-Dest' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Dest'] = 'script'
                if 'Sec-Fetch-Mode' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Mode'] = 'no-cors' if self.command == 'GET' else 'cors'
                if 'Sec-Fetch-Site' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Site'] = 'cross-site'
            elif url_path.endswith(('.css')):
                if 'Accept' not in proxy_headers:
                    proxy_headers['Accept'] = 'text/css,*/*;q=0.1'
                if 'Sec-Fetch-Dest' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Dest'] = 'style'
                if 'Sec-Fetch-Mode' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Mode'] = 'no-cors'
                if 'Sec-Fetch-Site' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Site'] = 'cross-site'
            elif url_path.endswith(('.woff', '.woff2', '.ttf', '.otf')):
                if 'Accept' not in proxy_headers:
                    proxy_headers['Accept'] = '*/*'
                if 'Sec-Fetch-Dest' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Dest'] = 'font'
                if 'Sec-Fetch-Mode' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Mode'] = 'no-cors'
                if 'Sec-Fetch-Site' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Site'] = 'cross-site'
            elif 'Accept' not in proxy_headers:
                proxy_headers['Accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
                if 'Sec-Fetch-Dest' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Dest'] = 'document'
                if 'Sec-Fetch-Mode' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Mode'] = 'navigate'
                if 'Sec-Fetch-Site' not in proxy_headers:
                    proxy_headers['Sec-Fetch-Site'] = 'cross-site'
            
            # Ensure Sec-Fetch-User is set for navigation requests
            if url_path.endswith(('.html', '.htm')) or not url_path or url_path == '/':
                if 'Sec-Fetch-User' not in proxy_headers:
                    proxy_headers['Sec-Fetch-User'] = '?1'
            
            proxy_req = urllib.request.Request(
                target_url,
                data=request_body,
                headers=proxy_headers
            )
            proxy_req.get_method = lambda: self.command
            
            # Forward request
            try:
                # Check if this is a binary file BEFORE making the request
                url_path = urllib.parse.urlparse(target_url).path.lower()
                is_binary_request = url_path.endswith(('.woff', '.woff2', '.ttf', '.otf', '.eot', '.png', '.jpg', 
                                                      '.jpeg', '.gif', '.webp', '.ico', '.bmp', '.mp4', '.mp3', 
                                                      '.wav', '.ogg', '.wasm', '.bin', '.zip', '.gz', '.tar', '.7z', '.pdf'))
                
                # Use standard opener - urllib will handle compression automatically
                # For binary files (fonts), urllib's automatic decompression is fine
                # because the browser will use the decompressed font data
                opener = urllib.request.build_opener()
                if not is_binary_request:
                    proxy_req.add_header('Accept-Encoding', 'gzip, deflate')
                
                with opener.open(proxy_req, timeout=15) as response:
                    # Read response body - for binary files, this should be raw bytes
                    # Read response body - handle chunked encoding and potential errors
                    try:
                        response_body = response.read()
                    except Exception as read_error:
                        # For chunked responses, urllib might raise IncompleteRead
                        # Try to get what we can
                        response_body = b''
                        try:
                            # Try reading in chunks
                            while True:
                                chunk = response.read(8192)
                                if not chunk:
                                    break
                                response_body += chunk
                        except:
                            pass
                        
                        # If we still have nothing and it's a read error, that's OK
                        # We'll send what we have (empty is fine for some responses)
                        if 'IncompleteRead' not in str(type(read_error).__name__):
                            # Only raise if it's not an IncompleteRead (which is sometimes OK)
                            pass
                    
                    # Get content type from response
                    content_type_check = response.headers.get('Content-Type', '').lower()
                    is_binary_content = (
                        is_binary_request or
                        'font/' in content_type_check or 'image/' in content_type_check or 
                        'video/' in content_type_check or 'audio/' in content_type_check or
                        'application/octet-stream' in content_type_check or 'application/wasm' in content_type_check
                    )
                    
                    # For binary files: urllib automatically decompresses if Content-Encoding was set
                    # This is correct - we want the decompressed font/image data
                    # Just pass binary files through without any modification
                    
                    # For text files: handle compression manually if needed
                    content_encoding = response.headers.get('Content-Encoding', '').lower().strip()
                    if not is_binary_content and content_encoding:
                        # urllib should have already decompressed, but double-check for text files
                        if content_encoding == 'gzip' and len(response_body) > 2 and response_body[:2] == b'\x1f\x8b':
                            try:
                                # Still compressed - decompress it
                                response_body = gzip.decompress(response_body)
                            except:
                                pass  # Already decompressed or invalid
                        elif content_encoding == 'deflate':
                            try:
                                response_body = zlib.decompress(response_body)
                            except:
                                pass
                    
                    # Send response headers
                    self.send_response(response.getcode())
                    
                    # Get content type
                    content_type = response.headers.get('Content-Type', '').lower()
                    # Also check file extension for better detection - THIS IS CRITICAL
                    url_path = urllib.parse.urlparse(target_url).path.lower()
                    
                    # Check file extension FIRST (more reliable than content-type header)
                    # This is the PRIMARY way to determine file type
                    is_js = url_path.endswith(('.js', '.mjs'))
                    is_css = url_path.endswith('.css')
                    is_html = url_path.endswith(('.html', '.htm'))
                    
                    # Also check content-type as secondary indicator (for files without extensions)
                    if not is_js:
                        is_js = ('application/javascript' in content_type or 
                                'text/javascript' in content_type or 
                                'application/x-javascript' in content_type)
                    if not is_css:
                        is_css = 'text/css' in content_type
                    if not is_html:
                        is_html = 'text/html' in content_type
                    
                    # CRITICAL: ALWAYS treat .js/.mjs files as JavaScript regardless of content-type
                    # This overrides any content-type header from the server
                    if url_path.endswith(('.js', '.mjs')):
                        is_js = True
                        # Force is_js even if content-type says otherwise
                    
                    # Check if this is a binary file that shouldn't be modified
                    is_binary = (
                        # Binary file extensions
                        url_path.endswith(('.woff', '.woff2', '.ttf', '.otf', '.eot',  # Fonts
                                         '.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.ico', '.bmp',  # Images
                                         '.mp4', '.mp3', '.wav', '.ogg',  # Media
                                         '.wasm', '.bin',  # Binary data
                                         '.zip', '.gz', '.tar', '.7z',  # Archives
                                         '.pdf', '.exe', '.dll')) or
                        # Binary content types
                        'font/' in content_type or
                        'image/' in content_type or
                        'video/' in content_type or
                        'audio/' in content_type or
                        'application/octet-stream' in content_type or
                        'application/wasm' in content_type or
                        'application/pdf' in content_type or
                        'application/zip' in content_type or
                        'application/x-font-' in content_type
                    )
                    
                    # CRITICAL: Binary files must pass through EXACTLY as received
                    # No decoding, no encoding, no modification whatsoever
                    if not is_binary:
                        # Only process text files
                        try:
                            content = response_body.decode('utf-8', errors='ignore')
                            
                            if is_html:
                                content = self._rewrite_html_urls(content, target_url)
                            # DISABLE JavaScript rewriting - it's too risky and breaks syntax
                            # elif is_js:
                            #     content = self._rewrite_js_urls(content, target_url)
                            elif is_css:
                                content = self._rewrite_css_urls(content, target_url)
                            
                            response_body = content.encode('utf-8')
                        except:
                            pass  # If rewriting fails, send original content
                    # For binary files: response_body is already correct bytes from urllib
                    # DO NOT TOUCH IT - pass it through exactly as is
                    
                    # Add response headers from target (excluding problematic ones)
                    original_content_type = None
                    content_type_set = False
                    
                    # Check if response was chunked - if so, we've already read it all
                    was_chunked = 'chunked' in response.headers.get('Transfer-Encoding', '').lower()
                    
                    for header, value in response.headers.items():
                        header_lower = header.lower()
                        # Skip headers that interfere with CORS, connection, encoding, or security
                        # BUT forward Set-Cookie headers - critical for authentication
                        if header_lower not in [
                            'connection', 
                            'transfer-encoding',  # Always remove - we read the full response
                            'access-control-allow-origin',
                            'access-control-allow-methods',
                            'access-control-allow-headers',
                            'content-encoding',  # Remove this since we're decompressing
                            'content-length',    # Will be wrong after decompression or chunked
                            'content-security-policy',  # Remove CSP for proxy compatibility
                            'content-security-policy-report-only',
                            'x-frame-options',  # Allow embedding
                            'x-content-type-options',
                            'content-type'  # We'll set this manually below
                        ]:
                            # Forward Set-Cookie headers - critical for GeForce Now authentication
                            if header_lower == 'set-cookie':
                                # Forward Set-Cookie but adjust domain/path if needed
                                # Remove domain restrictions so cookies work with localhost
                                cookie_value = value
                                # Remove domain= restriction if present (allows cookie to work with localhost)
                                cookie_value = re.sub(r';\s*[Dd]omain=[^;]+', '', cookie_value)
                                # Change path if it's too restrictive
                                if 'Path=' not in cookie_value:
                                    cookie_value += '; Path=/'
                                self.send_header('Set-Cookie', cookie_value)
                            else:
                                self.send_header(header, value)
                        elif header_lower == 'content-type':
                            # Save original but don't send it yet
                            original_content_type = value
                    
                    # Fix Content-Type based on file extension if header is wrong or missing
                    mime_type = self._detect_mime_type(target_url, original_content_type)
                    
                    # Set Content-Type (override if we detected a better one)
                    # CRITICAL: Always override wrong MIME types for JavaScript files
                    # Priority: file extension > detected MIME > original content-type
                    # IMPORTANT: Check URL path again to be absolutely sure
                    content_type_set = False
                    if url_path.endswith(('.js', '.mjs')) or is_js:
                        # Force JavaScript MIME type - never allow text/plain or application/json for .js files
                        self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                        content_type_set = True
                    elif is_css:
                        # Force CSS MIME type
                        self.send_header('Content-Type', 'text/css; charset=utf-8')
                        content_type_set = True
                    elif mime_type:
                        # Use detected MIME type from file extension
                        self.send_header('Content-Type', mime_type)
                        content_type_set = True
                    elif original_content_type:
                        # Use original but fix if obviously wrong
                        content_type_lower = original_content_type.lower()
                        # Double-check - if it's a JS/CSS file, always use correct MIME type
                        if is_js:
                            self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                        elif is_css:
                            self.send_header('Content-Type', 'text/css; charset=utf-8')
                        elif 'text/plain' in content_type_lower and url_path.endswith(('.js', '.mjs', '.css')):
                            # Override text/plain for JS/CSS files
                            if url_path.endswith(('.js', '.mjs')):
                                self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                            elif url_path.endswith('.css'):
                                self.send_header('Content-Type', 'text/css; charset=utf-8')
                        else:
                            # Use original if it seems correct
                            self.send_header('Content-Type', original_content_type)
                        content_type_set = True
                    
                    # Fallback Content-Type if nothing was set
                    if not content_type_set:
                        if is_js:
                            self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                        elif is_html:
                            self.send_header('Content-Type', 'text/html; charset=utf-8')
                        elif is_css:
                            self.send_header('Content-Type', 'text/css; charset=utf-8')
                        else:
                            self.send_header('Content-Type', 'application/octet-stream')
                    
                    # Update Content-Length after processing
                    self.send_header('Content-Length', str(len(response_body)))
                    
                    # Add CORS headers
                    self._send_cors_headers()
                    
                    # Add custom headers
                    self.send_header('X-Proxy', 'Erebos')
                    self.send_header('X-Powered-By', 'Erebos-Shadow')
                    
                    # CRITICAL: Set Content-Type LAST to ensure it's not overwritten
                    # Double-check for JS files one more time as a safety measure
                    if url_path.endswith(('.js', '.mjs')) and not content_type_set:
                        self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                    elif url_path.endswith('.css') and not content_type_set:
                        self.send_header('Content-Type', 'text/css; charset=utf-8')
                    
                    self.end_headers()
                    
                    # Send decompressed response body
                    self.wfile.write(response_body)
                    
            except urllib.error.HTTPError as e:
                # Check if this is a JS/CSS file and set correct MIME type even for errors
                url_path = urllib.parse.urlparse(target_url).path.lower() if target_url else ''
                parsed_path = urllib.parse.urlparse(self.path)
                path_lower = parsed_path.path.lower()
                
                self.send_response(e.code)
                
                # Set correct Content-Type based on file extension
                if path_lower.endswith(('.js', '.mjs')):
                    self.send_header('Content-Type', 'application/javascript; charset=utf-8')
                elif path_lower.endswith('.css'):
                    self.send_header('Content-Type', 'text/css; charset=utf-8')
                else:
                    self.send_header('Content-Type', 'text/plain')
                
                self._send_cors_headers()
                self.send_header('X-Proxy', 'Erebos')
                self.end_headers()
                self.wfile.write(f"Proxy Error: {e.reason}".encode())
                
            except urllib.error.URLError as e:
                # Handle timeout and connection errors
                error_msg = str(e.reason) if hasattr(e, 'reason') else str(e)
                try:
                    if 'timed out' in error_msg.lower() or 'timeout' in error_msg.lower():
                        self.send_response(504)  # Gateway Timeout
                        self.send_header('Content-Type', 'application/json')
                        self._send_cors_headers()
                        self.send_header('X-Proxy', 'Erebos')
                        self.end_headers()
                        self.wfile.write(json.dumps({"error": "Request timeout", "message": "The target server did not respond in time"}).encode())
                    else:
                        self.send_response(502)  # Bad Gateway
                        self.send_header('Content-Type', 'application/json')
                        self._send_cors_headers()
                        self.send_header('X-Proxy', 'Erebos')
                        self.end_headers()
                        self.wfile.write(json.dumps({"error": "Connection error", "message": error_msg}).encode())
                except:
                    # If sending error response fails, at least try to send something
                    try:
                        self.send_response(500)
                        self._send_cors_headers()
                        self.end_headers()
                    except:
                        pass
                
            except Exception as e:
                try:
                    self._send_error_response(500, f"Proxy Error: {str(e)}")
                except:
                    # Last resort - try to send minimal response
                    try:
                        self.send_response(500)
                        self._send_cors_headers()
                        self.end_headers()
                    except:
                        pass
                
        except Exception as e:
            try:
                self._send_error_response(500, f"Internal Error: {str(e)}")
            except:
                # Last resort - try to send minimal response
                try:
                    self.send_response(500)
                    self._send_cors_headers()
                    self.end_headers()
                except:
                    pass
    
    def _serve_dashboard(self):
        """Serve the Erebos dashboard."""
        try:
            with open('web/dashboard.html', 'r', encoding='utf-8') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(content.encode('utf-8'))
        except FileNotFoundError:
            self._send_error_response(404, "Dashboard not found")
        except Exception as e:
            self._send_error_response(500, f"Error serving dashboard: {str(e)}")
    
    def _send_error_response(self, code: int, message: str):
        """Send error response with dark theme styling."""
        error_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Erebos - Error {code}</title>
            <style>
                body {{
                    background: #0a0a0a;
                    color: #e0e0e0;
                    font-family: 'JetBrains Mono', monospace;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                    margin: 0;
                }}
                .error {{
                    text-align: center;
                    border: 1px solid #2e003e;
                    padding: 2rem;
                    border-radius: 8px;
                    background: #111;
                }}
            </style>
        </head>
        <body>
            <div class="error">
                <h1 style="color: #2e003e;">Erebos</h1>
                <p>Error {code}: {message}</p>
            </div>
        </body>
        </html>
        """
        self.send_response(code)
        self._send_cors_headers()
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(error_html.encode('utf-8'))


class WebDashboardHandler(http.server.SimpleHTTPRequestHandler):
    """Handler for serving the web dashboard."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory='web', **kwargs)
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass
    
    def do_GET(self):
        """Handle GET requests - serve dashboard.html for root path."""
        # If root path, serve dashboard.html
        if self.path == '/' or self.path == '/dashboard' or self.path == '/dashboard.html':
            self.path = '/dashboard.html'
        return super().do_GET()
    
    def end_headers(self):
        """Add CORS headers to dashboard responses."""
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        return super().end_headers()


def run_proxy_server():
    """Start the Erebos proxy server."""
    print(r"""
    ════════════════════════════════════════════════════════
    
          ______ _____ _____ ____  _____  ____ 
         |  ____| ____| ____/ ___|| ____|/ ___|
         |  _| |  _| |  _| \___ \|  _| | |    
         | |___| |___| |___ ___) | |___| |___ 
         |______|_____|_____|____/|_____|\____|
    
          In the shadows, every connection finds its path
    
    ════════════════════════════════════════════════════════
    
    Starting Erebos Proxy Server...
    """)
    print(f"🌑 Proxy Server: http://{PROXY_HOST}:{PROXY_PORT}")
    print(f"🌐 Dashboard: http://{PROXY_HOST}:{WEB_PORT}")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Start proxy server
    try:
        with socketserver.TCPServer((PROXY_HOST, PROXY_PORT), EncryptedProxyHandler) as proxy_server:
            proxy_server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n🌙 Erebos has faded into the shadows. Goodbye.\n")
    except OSError as e:
        if e.errno == 98 or "Address already in use" in str(e):
            print(f"\n❌ Port {PROXY_PORT} is already in use. Please choose a different port.\n")
        else:
            print(f"\n❌ Error starting server: {e}\n")


def run_dashboard_server():
    """Start the web dashboard server."""
    try:
        with socketserver.TCPServer((PROXY_HOST, WEB_PORT), WebDashboardHandler) as dashboard_server:
            dashboard_server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    import threading
    
    # Start dashboard in separate thread
    dashboard_thread = threading.Thread(target=run_dashboard_server, daemon=True)
    dashboard_thread.start()
    
    # Start proxy server (main thread)
    run_proxy_server()

