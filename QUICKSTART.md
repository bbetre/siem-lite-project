# SIEM-Lite Quick Start Guide

## 1. Deploy with Docker (Fastest)

```bash
cd siem-lite
docker-compose up -d --build
```

Access at: http://localhost:3000

## 2. Development Setup

```bash
cd siem-lite
./start-dev.sh
```

Or manually:

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## 3. Generate Test Logs

```bash
cd siem-lite
./generate-test-logs.sh
```

This creates sample malicious traffic for testing.

## 4. Monitor Your Web Server

### For Nginx
```bash
# Option 1: Copy logs to siem-lite
cp /var/log/nginx/access.log siem-lite/logs/

# Option 2: Configure Nginx to write directly
# Add to nginx.conf:
access_log /path/to/siem-lite/logs/access.log combined;
```

### For Apache
```bash
# Copy logs
cp /var/log/apache2/access.log siem-lite/logs/

# Or configure Apache httpd.conf:
CustomLog /path/to/siem-lite/logs/access.log combined
```

## 5. Key URLs

- Dashboard: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- WebSocket: ws://localhost:8000/ws

## 6. Common Commands

### Docker
```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

### API Testing
```bash
# Check status
curl http://localhost:8000/

# Get alerts
curl http://localhost:8000/api/alerts

# Get statistics
curl http://localhost:8000/api/statistics
```

## 7. Customization

### Adjust Threat Detection
Edit `backend/threat_detector.py`:
```python
self.suspicious_paths = ['/admin', '/your-path']
```

### Adjust Anomaly Sensitivity
Edit `backend/anomaly_detector.py`:
```python
self.anomaly_threshold = 2.5  # Lower = more sensitive
```

## 8. Troubleshooting

### Port already in use
```bash
# Backend (8000)
lsof -ti:8000 | xargs kill -9

# Frontend (3000)
lsof -ti:3000 | xargs kill -9
```

### Clear logs
```bash
rm -f logs/*.log
```

### Reset everything
```bash
docker-compose down -v
rm -rf logs/* data/*
docker-compose up -d --build
```

## 9. Production Checklist

- [ ] Enable HTTPS
- [ ] Add authentication
- [ ] Configure firewall
- [ ] Set up log rotation
- [ ] Configure environment variables
- [ ] Monitor system resources
- [ ] Set up backup procedures

## 10. Getting Help

Check the full README.md for detailed documentation.

API documentation available at: http://localhost:8000/docs
