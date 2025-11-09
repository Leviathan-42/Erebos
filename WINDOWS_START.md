# 🪟 Windows Quick Start Guide

## Step 1: Open Command Prompt or PowerShell

### Option A: Using Windows Search
1. Press the **Windows key** on your keyboard
2. Type: `cmd` or `powershell`
3. Press **Enter**
4. A black window (Command Prompt) or blue window (PowerShell) will open

### Option B: Using File Explorer
1. Navigate to your project folder: `C:\Users\levi\localy hosted proxy with py 3.9.0`
2. Click in the address bar at the top
3. Type: `cmd` and press **Enter**
4. This opens Command Prompt directly in your project folder!

## Step 2: Verify Python is Installed

In the command window, type:
```bash
python --version
```

**Press Enter**

You should see: `Python 3.9.0`

⚠️ **If you see an error**, Python may not be installed or not in your PATH. You'll need to install Python 3.9.0 first.

## Step 3: Navigate to Your Project (if needed)

If you didn't open Command Prompt in the project folder, type:
```bash
cd "C:\Users\levi\localy hosted proxy with py 3.9.0"
```

**Press Enter**

## Step 4: Install Dependencies

Type this command:
```bash
pip install -r requirements.txt
```

**Press Enter**

> Note: Even though Erebos has no external dependencies, this ensures everything is ready.

## Step 5: Start Erebos

Type this command:
```bash
python erebos.py
```

**Press Enter**

You should see a message like:
```
╔═══════════════════════════════════════════════════╗
║                                                   ║
║          ╦╔═╗╦╔═╗╦╔═╗ ╔═╗╔═╗                      ║
║          ║║ ║╠╣ ║╠╣ ║ ╚═╗║ ║                      ║
║          ╩╚═╝╩╚═╝╩╚═╝ ╚═╝╚═╝                      ║
║                                                   ║
║                                                   ║
║                                                   ║
╚═══════════════════════════════════════════════════╝

🌑 Proxy Server: http://localhost:8080
🌐 Dashboard: http://localhost:8081

Press Ctrl+C to stop the server
```

## Step 6: Open the Dashboard

1. **Keep the command window open** (don't close it!)
2. Open your web browser (Chrome, Edge, Firefox, etc.)
3. In the address bar, type: `http://localhost:8081`
4. Press **Enter**

You should see the Erebos dark-themed dashboard!

## Step 7: Stop the Server

When you're done:
1. Go back to the command window
2. Press: **Ctrl + C**
3. The server will stop

## Quick Reference Commands

Copy and paste these commands one at a time:

```bash
# Check Python version
python --version

# Navigate to project (if needed)
cd "C:\Users\levi\localy hosted proxy with py 3.9.0"

# Install dependencies
pip install -r requirements.txt

# Start Erebos
python erebos.py
```

## Troubleshooting

### "python is not recognized"
- Python might not be installed
- Or Python is not in your system PATH
- Try: `py --version` or `python3 --version`
- If that works, use `py erebos.py` instead of `python erebos.py`

### "pip is not recognized"
- Try: `python -m pip install -r requirements.txt`

### Port already in use
- Another program might be using ports 8080 or 8081
- Close that program or change ports in `erebos.py`

---

**That's it!** 🌑 The server is now running and ready to use.

