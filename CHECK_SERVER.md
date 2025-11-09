# 🔍 How to Check if Erebos is Running on Port 8080

## Quick Check Methods

### Method 1: Using the Test Script
Run this in Command Prompt (from your project folder):
```bash
python test_server.py
```

This will:
- ✅ Tell you if the server is running
- ✅ Show if CORS headers are working
- ✅ Test a real proxy request

### Method 2: Check Port in Windows
Run this command:
```bash
netstat -an | findstr ":8080"
```

If you see output like `TCP    0.0.0.0:8080    0.0.0.0:0    LISTENING`, the server is running!

Or double-click: `check_port.bat` (I created this for you)

### Method 3: Test in Browser
1. Open your browser
2. Go to: `http://localhost:8080/proxy?url=https://httpbin.org/get`
3. If you see JSON data, the server is running!
4. If you see "Cannot connect", the server is NOT running

### Method 4: Test with curl (if installed)
```bash
curl "http://localhost:8080/proxy?url=https://httpbin.org/get"
```

## If Server is NOT Running

1. Open Command Prompt
2. Navigate to your project folder:
   ```bash
   cd "C:\Users\levi\localy hosted proxy with py 3.9.0"
   ```
3. Start the server:
   ```bash
   python erebos.py
   ```
4. You should see the Erebos logo and:
   ```
   🌑 Proxy Server: http://localhost:8080
   🌐 Dashboard: http://localhost:8081
   ```

## If Server IS Running but CORS Errors Persist

1. **Stop the server** (Ctrl+C in the terminal)
2. **Restart it** with `python erebos.py`
3. **Hard refresh** your browser (Ctrl+Shift+R or Ctrl+F5)
4. **Clear browser cache** (optional but recommended)

The CORS fix should work after restarting!

