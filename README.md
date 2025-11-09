# 🌑 Erebos

> **In the shadows, every connection finds its path.**

Erebos is a lightweight, localhost-based proxy forged for those who move unseen. Built in Python 3.9.0, it runs entirely on localhost, ensuring total privacy, control, and transparency. Every request is processed in the shadows — silent, efficient, and untraceable.

Named after the Greek god of darkness, Erebos embodies the unseen layer of the web — a silent bridge between you and the world beyond.

![Erebos Logo](assets/logo.svg)

---

## ✨ Features

- **🔐 Encrypted Routing** - Secure path routing with built-in encryption capabilities
- **🏠 Localhost Operation** - Runs entirely on localhost for complete privacy and control
- **🌙 Stealth Mode** - Silent, efficient, and untraceable request processing
- **🎨 Dark Theme UI** - Minimal, sleek, futuristic dashboard interface
- **📊 Real-time Statistics** - Track requests, success rates, and performance metrics
- **📜 Request History** - View and replay previous proxy requests
- **⚡ Zero Dependencies** - Built with Python 3.9.0 standard library only
- **🚀 Lightweight** - Minimal resource footprint, maximum efficiency

---

## 🎨 Design & Theme

Erebos features a dark, futuristic aesthetic designed for extended use:

- **Colors**: Black, dark grey, and deep purple (`#2e003e`)
- **UI Style**: Minimal, sleek, futuristic dark aesthetic
- **Fonts**: JetBrains Mono (monospace), Inter (sans-serif)
- **Logo**: Abstract eclipse/shadow symbol with subtle purple glow

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9.0** (exactly version 3.9.0)
- A modern web browser (for the dashboard interface)

### Installation

1. **Clone or download the Erebos repository**
   ```bash
   git clone <repository-url>
   cd erebos
   ```

2. **Verify Python version**
   ```bash
   python --version
   ```
   Ensure you have Python 3.9.0 installed.

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   > **Note**: Erebos is designed with zero external dependencies. The `requirements.txt` file is included for consistency but should be empty or contain only optional development tools.

4. **Run the proxy server**
   ```bash
   python erebos.py
   ```

5. **Access the dashboard**
   Open your web browser and navigate to:
   ```
   http://localhost:8081
   ```

6. **Proxy endpoint**
   The proxy server is available at:
   ```
   http://localhost:8080
   ```

---

## 💻 Terminal Commands

### Basic Operations

#### Start the Proxy Server
```bash
python erebos.py
```

This command:
- Starts the proxy server on `localhost:8080`
- Launches the web dashboard on `localhost:8081`
- Displays server status and connection information

#### Stop the Server
Press `Ctrl+C` in the terminal to gracefully stop the server.

### Configuration

#### Change Port Numbers
Edit `erebos.py` and modify the configuration constants:
```python
PROXY_PORT = 8080  # Change proxy port
WEB_PORT = 8081    # Change dashboard port
```

### Debugging

#### Enable Verbose Logging
Edit `erebos.py` and modify the `log_message` method in `EncryptedProxyHandler` class:
```python
def log_message(self, format, *args):
    """Enable logging for debugging."""
    print(f"[{datetime.now()}] {format % args}")
```

#### Test Proxy Connection
```bash
curl "http://localhost:8080/proxy?url=https://httpbin.org/get"
```

#### Check Server Status
```bash
# Check if ports are in use
netstat -an | findstr "8080"
netstat -an | findstr "8081"
```

### Optional Commands

#### Run in Background (Linux/Mac)
```bash
nohup python erebos.py > erebos.log 2>&1 &
```

#### Run with Output Logging
```bash
python erebos.py > erebos.log 2>&1
```

---

## 📖 Usage

### Web Dashboard

1. Navigate to `http://localhost:8081` in your browser
2. Enter a target URL in the "Target URL" field
3. Click "Forward Request" to proxy the request
4. View the response in the Response section
5. Check statistics and request history below

### Programmatic Usage

#### HTTP Request
```bash
curl "http://localhost:8080/proxy?url=https://example.com"
```

#### From Python
```python
import urllib.request

proxy_url = "http://localhost:8080/proxy?url=https://example.com"
response = urllib.request.urlopen(proxy_url)
print(response.read())
```

#### From JavaScript
```javascript
const proxyUrl = 'http://localhost:8080/proxy?url=https://example.com';
fetch(proxyUrl)
    .then(response => response.text())
    .then(data => console.log(data));
```

---

## 🔧 Architecture

### Components

- **`erebos.py`** - Main proxy server implementation
- **`web/dashboard.html`** - Web dashboard interface
- **`web/style.css`** - Dark theme stylesheet
- **`web/script.js`** - Dashboard JavaScript logic

### How It Works

1. **Request Reception**: Proxy server receives HTTP requests on `localhost:8080`
2. **URL Parsing**: Extracts target URL from query parameters (`?url=<target>`)
3. **Request Forwarding**: Forwards the request to the target URL
4. **Response Handling**: Returns the response to the client with proxy headers
5. **Encryption**: Path routing includes encryption token generation for secure routing

---

## 🛡️ Security & Privacy

- **Localhost Only**: All traffic stays on your local machine
- **No Data Collection**: Zero telemetry, zero tracking
- **Encrypted Routing**: Built-in encryption for path routing
- **Silent Operation**: Minimal logging for maximum privacy
- **No External Dependencies**: Reduced attack surface

---

## 📝 API Reference

### Proxy Endpoint

**URL**: `http://localhost:8080/proxy`

**Method**: `GET`, `POST`, `PUT`, `DELETE`, `HEAD`, `OPTIONS`

**Parameters**:
- `url` (required): Target URL to proxy

**Example**:
```
GET http://localhost:8080/proxy?url=https://api.example.com/data
```

**Response Headers**:
- `X-Proxy`: "Erebos"
- `X-Powered-By`: "Erebos-Shadow"

---

## 🐛 Troubleshooting

### Port Already in Use
**Error**: `Address already in use`

**Solution**: 
- Change the port numbers in `erebos.py`
- Or stop the application using the port

### Connection Refused
**Error**: Cannot connect to proxy

**Solution**:
- Ensure the server is running (`python erebos.py`)
- Verify you're using `localhost` (not `127.0.0.1` or external IP)
- Check firewall settings

### Dashboard Not Loading
**Error**: Dashboard page not found

**Solution**:
- Verify `web/dashboard.html` exists
- Check that the server started successfully
- Try clearing browser cache

---

## 🤝 Contributing

Erebos is designed to be minimal and focused. Contributions that maintain the project's core principles are welcome:

- Zero external dependencies
- Localhost-only operation
- Dark theme consistency
- Stealth and privacy focus

---

## 📄 License

This project is provided as-is for personal and educational use.

---

## 🌟 Acknowledgments

- Named after **Erebos**, the Greek primordial god of darkness
- Built with Python 3.9.0 standard library
- Inspired by the need for privacy and control in web routing

---

**Erebos** - *The unseen layer of the web*

