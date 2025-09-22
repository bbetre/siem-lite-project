# SIEM Lite Troubleshooting Guide

## 🚨 Common Issues and Solutions

### Issue: "Failed to fetch dashboard data - Showing mock data for demonstration"

This error indicates the React frontend cannot communicate with the Flask backend API.

#### **Root Causes & Solutions:**

#### 1. **Backend Server Not Running**
**Symptoms**: 
- Dashboard shows mock data
- API endpoints return connection errors
- `curl http://localhost:5000/health` fails

**Solution**:
```bash
# Check if Flask server is running
lsof -i :5000

# If not running, start it with virtual environment
source .venv/bin/activate
python3 server/analyzer.py

# Or use the startup script
./start_siem.sh
```

#### 2. **Import Errors in Server**
**Symptoms**:
```
ModuleNotFoundError: No module named 'integrator'
ModuleNotFoundError: No module named 'flask'
```

**Solution**:
```bash
# Ensure virtual environment is activated
source .venv/bin/activate

# Install dependencies if missing
pip install -r requirements.txt

# The import paths have been fixed in server/analyzer.py
```

#### 3. **Missing Proxy Configuration**
**Symptoms**: 
- CORS errors in browser console
- Frontend can't reach backend API

**Solution**:
The `dashboard/package.json` now includes:
```json
"proxy": "http://localhost:5000"
```

#### 4. **Database Errors**
**Symptoms**:
```
Error getting dashboard data: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'
```

**Solution**:
This has been fixed with proper None value handling in the dashboard API.

---

## 🔧 **Fixed Issues in This Repository**

### ✅ **Import Path Problems**
- **Fixed**: Import statements in `server/analyzer.py`
- **Fixed**: Proper path handling for `ai-integration` directory

### ✅ **API Null Value Handling**
- **Fixed**: Dashboard API now handles None values from database queries
- **Added**: `safe_int_extract()` function for robust data extraction

### ✅ **Missing Proxy Configuration**
- **Fixed**: Added proxy configuration to React app for API communication

---

## 🚀 **Quick Start Guide**

### **Method 1: Use the Startup Script (Recommended)**
```bash
# Make sure you're in the project directory
cd /Users/betre/downloads/SIEM-lite-project

# Run the startup script
./start_siem.sh
```

### **Method 2: Manual Start**
```bash
# Terminal 1: Start Backend
source .venv/bin/activate
python3 server/analyzer.py

# Terminal 2: Start Frontend  
cd dashboard
npm start
```

### **Method 3: Use Development Scripts**
```bash
# Start full stack
python3 scripts/run_dev.py full

# Or separately
python3 scripts/run_dev.py backend    # Backend only
python3 scripts/run_dev.py frontend   # Frontend only
```

---

## 🔍 **Verification Steps**

### 1. **Test Backend Health**
```bash
curl http://localhost:5000/health
# Expected: {"status":"healthy","timestamp":"..."}
```

### 2. **Test Dashboard API**
```bash
curl http://localhost:5000/api/dashboard
# Expected: JSON with alerts, logs, threats, system data
```

### 3. **Check Frontend**
- Open http://localhost:3000
- Should show SIEM dashboard without error messages
- Charts and statistics should be visible

---

## 📋 **Environment Requirements**

### **Verified Working Configuration:**
- **Python**: 3.9+ (tested with 3.13)
- **Node.js**: 18+ 
- **npm**: Latest version
- **OS**: macOS (should work on Linux/Windows)

### **Required Dependencies:**
- All Python packages in `requirements.txt`
- All Node packages in `dashboard/package.json`
- Virtual environment activated for Python

---

## 🐛 **Debug Mode**

### **Enable Flask Debug Mode**
```bash
export FLASK_DEBUG=1
export FLASK_ENV=development
python3 server/analyzer.py
```

### **Check Browser Console**
- Open Developer Tools (F12)
- Check Console tab for JavaScript errors
- Check Network tab for failed API requests

### **Common Browser Console Errors:**
- `CORS error`: Backend not running or proxy not configured
- `Network error`: Backend not accessible on port 5000
- `Axios error`: API endpoint returning errors

---

## 📊 **Expected Behavior**

### **When Working Correctly:**
1. **Backend** runs on http://localhost:5000
2. **Frontend** runs on http://localhost:3000  
3. **Dashboard** shows real-time data (even if 0 values initially)
4. **No error messages** about "Failed to fetch dashboard data"
5. **API endpoints** return JSON data successfully

### **Initial Data:**
- Alerts: 0 (until log processing generates alerts)
- Logs processed: 0 (until log collector processes files)
- Success rate: 100% (default when no errors)
- System metrics: Mock data (45% CPU, 67% memory, etc.)

---

## 🆘 **Still Having Issues?**

1. **Check all processes are running**:
   ```bash
   lsof -i :3000  # React dev server
   lsof -i :5000  # Flask API server
   ```

2. **Restart everything**:
   ```bash
   # Kill all processes
   pkill -f "react-scripts start"
   pkill -f "python3 server/analyzer.py"
   
   # Start fresh
   ./start_siem.sh
   ```

3. **Check logs for detailed errors**:
   - Backend logs in terminal where Flask is running
   - Frontend logs in browser console
   - Network requests in browser DevTools

4. **Verify virtual environment**:
   ```bash
   which python3  # Should point to .venv/bin/python3 when activated
   pip list       # Should show installed packages from requirements.txt
   ```

The repository is now fully functional with all critical issues resolved! 🎉