# How to Start and Access the API Server

## Step-by-Step Instructions

### Step 1: Open a Terminal/Command Prompt
- Press `Win + R`, type `cmd` or `powershell`, press Enter
- Or open PowerShell/Command Prompt from Start Menu

### Step 2: Navigate to Project Directory
```bash
cd C:\Users\Dell\OneDrive\Desktop\BICS
```

### Step 3: Start the Server

**Option A: Default Port (8080)**
```bash
python run_api.py
```

**Option B: Custom Port (e.g., 5000)**
```bash
python run_api.py 5000
```

### Step 4: Wait for Server to Start

You should see output like:
```
Starting server on port 5000...
API Documentation: http://localhost:5000/docs
Health Check: http://localhost:5000/health
Press CTRL+C to stop the server

INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)
```

**IMPORTANT**: Keep this terminal window open! The server must stay running.

### Step 5: Open Browser

**DO NOT USE**: `http://0.0.0.0:5000` ❌

**USE INSTEAD**: `http://localhost:5000` ✅

Open your web browser and go to:
- **API Docs**: http://localhost:5000/docs
- **Health Check**: http://localhost:5000/health
- **Root**: http://localhost:5000/

## Troubleshooting

### Problem: "Connection Refused" or "Can't Connect"

1. **Check if server is running**
   ```bash
   python check_server.py
   ```

2. **Check if port is already in use**
   - Try a different port: `python run_api.py 3000`
   - Or: `python run_api.py 9000`

3. **Check for errors in terminal**
   - Look for error messages when starting the server
   - Make sure all dependencies are installed: `pip install -r requirements.txt`

4. **Check Windows Firewall**
   - Windows Firewall might be blocking the connection
   - Try temporarily disabling it to test

### Problem: "Module not found" errors

Install dependencies:
```bash
pip install -r requirements.txt
```

### Problem: Port already in use

Try a different port:
```bash
python run_api.py 3000
python run_api.py 9000
python run_api.py 8888
```

## Quick Test

After starting the server, run this in a **NEW terminal**:
```bash
python check_server.py
```

This will tell you if the server is running and accessible.

## Common Mistakes

❌ **Wrong**: Using `http://0.0.0.0:5000` in browser
✅ **Correct**: Using `http://localhost:5000` in browser

❌ **Wrong**: Closing the terminal where server is running
✅ **Correct**: Keep the server terminal open

❌ **Wrong**: Trying to access before server starts
✅ **Correct**: Wait for "Application startup complete" message

## Need Help?

1. Make sure server terminal shows "Application startup complete"
2. Use `localhost` not `0.0.0.0` in browser
3. Check the port number matches (what you see in terminal)
4. Try `python check_server.py` to verify connection

