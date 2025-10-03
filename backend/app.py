from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List
import asyncio
import json
from datetime import datetime
from log_parser import LogParser
from threat_detector import ThreatDetector
from anomaly_detector import AnomalyDetector

app = FastAPI(title="SIEM-Lite API")

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
log_parser = LogParser()
threat_detector = ThreatDetector()
anomaly_detector = AnomalyDetector()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Storage for alerts and statistics
alerts = []
statistics = {
    "total_requests": 0,
    "threats_detected": 0,
    "anomalies_detected": 0,
    "blocked_ips": set()
}

@app.get("/")
async def root():
    return {"status": "SIEM-Lite API Running", "version": "1.0.0"}

@app.get("/api/alerts")
async def get_alerts(limit: int = 100):
    """Get recent alerts"""
    return {"alerts": alerts[-limit:], "total": len(alerts)}

@app.get("/api/statistics")
async def get_statistics():
    """Get current statistics"""
    return {
        **statistics,
        "blocked_ips": list(statistics["blocked_ips"])
    }

@app.post("/api/analyze-log")
async def analyze_log(log_entry: dict):
    """Analyze a single log entry"""
    parsed_log = log_parser.parse(log_entry)
    threats = threat_detector.detect(parsed_log)
    is_anomaly = anomaly_detector.is_anomaly(parsed_log)
    
    statistics["total_requests"] += 1
    
    if threats or is_anomaly:
        alert = {
            "id": len(alerts) + 1,
            "timestamp": datetime.utcnow().isoformat(),
            "log": parsed_log,
            "threats": threats,
            "is_anomaly": is_anomaly,
            "severity": "high" if threats else "medium"
        }
        alerts.append(alert)
        statistics["threats_detected"] += len(threats)
        
        if is_anomaly:
            statistics["anomalies_detected"] += 1
        
        # Broadcast alert to connected clients
        await manager.broadcast({"type": "alert", "data": alert})
        
        return {"status": "threat_detected", "alert": alert}
    
    return {"status": "ok", "threats": []}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time alerts"""
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Keep connection alive
            await websocket.send_json({"type": "ping", "timestamp": datetime.utcnow().isoformat()})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def monitor_logs():
    """Background task to monitor log files"""
    while True:
        try:
            # Monitor log directory for new entries
            new_logs = log_parser.read_new_logs("/logs")
            for log_entry in new_logs:
                parsed_log = log_parser.parse(log_entry)
                threats = threat_detector.detect(parsed_log)
                is_anomaly = anomaly_detector.is_anomaly(parsed_log)
                
                statistics["total_requests"] += 1
                
                if threats or is_anomaly:
                    alert = {
                        "id": len(alerts) + 1,
                        "timestamp": datetime.utcnow().isoformat(),
                        "log": parsed_log,
                        "threats": threats,
                        "is_anomaly": is_anomaly,
                        "severity": "high" if threats else "medium"
                    }
                    alerts.append(alert)
                    statistics["threats_detected"] += len(threats)
                    
                    if is_anomaly:
                        statistics["anomalies_detected"] += 1
                    
                    await manager.broadcast({"type": "alert", "data": alert})
        except Exception as e:
            print(f"Error monitoring logs: {e}")
        
        await asyncio.sleep(1)

@app.on_event("startup")
async def startup_event():
    """Start background tasks"""
    asyncio.create_task(monitor_logs())
    anomaly_detector.train_initial_model()
