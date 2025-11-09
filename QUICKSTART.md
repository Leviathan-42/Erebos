# 🚀 Erebos Quick Start Guide

## Installation & Setup (5 minutes)

### Step 1: Verify Python Version
```bash
python --version
```
Must be **Python 3.9.0**

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```
> Note: Erebos has zero external dependencies, but running this command ensures consistency.

### Step 3: Start the Server
```bash
python erebos.py
```

You should see:
```
╔═══════════════════════════════════════════════════╗
║                                                   ║
║          ╦╔═╗╦╔═╗╦╔═╗ ╔═╗╔═╗                      ║
║          ║║ ║╠╣ ║╠╣ ║ ╚═╗║ ║                      ║
║          ╩╚═╝╩╚═╝╩╚═╝ ╚═╝╚═╝                      ║
║                                                   ║
║    In the shadows, every connection finds its path ║
║                                                   ║
╚═══════════════════════════════════════════════════╝

🌑 Proxy Server: http://localhost:8080
🌐 Dashboard: http://localhost:8081
```

### Step 4: Open Dashboard
1. Open your browser
2. Navigate to: **http://localhost:8081**
3. Enter a URL and click "Forward Request"

## Quick Test

### Test via Dashboard
1. Open http://localhost:8081
2. Enter: `https://httpbin.org/get`
3. Click "Forward Request"
4. View the response

### Test via Command Line
```bash
curl "http://localhost:8080/proxy?url=https://httpbin.org/get"
```

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

## Troubleshooting

**Port already in use?**
- Edit `erebos.py` and change `PROXY_PORT` and `WEB_PORT`

**Can't connect?**
- Make sure the server is running
- Verify you're using `localhost` (not `127.0.0.1` or external IP)

**Dashboard not loading?**
- Check that `web/dashboard.html` exists
- Clear browser cache
- Try a different browser

---

**That's it!** You're now using Erebos. 🌑

