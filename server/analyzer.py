from integrator import AIIntegrator
from agents.log_collector import LogCollector
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import logging
from threading import Thread
import time
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import agents

# Import AI integrator (handle dash in directory name)
sys.path.append(os.path.join(os.path.dirname(
    os.path.dirname(__file__)), 'ai-integration'))

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='../dashboard/build', static_url_path='')
CORS(app, origins=["http://localhost:3000", "http://localhost:5000"])

# Global variables
log_collector = None
ai_integrator = None


def init_database():
    """Initialize SQLite database for storing logs and alerts."""
    conn = sqlite3.connect('siem_data.db')
    c = conn.cursor()

    # Create logs table
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ip TEXT,
            method TEXT,
            path TEXT,
            status_code INTEGER,
            user_agent TEXT,
            severity TEXT DEFAULT 'info',
            processed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create alerts table
    c.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            source TEXT,
            resolved BOOLEAN DEFAULT FALSE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    logger.info("Database initialized")


def analyze_log_entry(log_data):
    """Analyze individual log entry for threats."""
    alerts = []

    # Check for suspicious patterns
    if log_data.get('status_code') == '404':
        if '/admin' in log_data.get('path', '') or '/wp-admin' in log_data.get('path', ''):
            alerts.append({
                'severity': 'medium',
                'message': f'Suspicious admin path access attempt: {log_data.get("path")}',
                'source': log_data.get('ip'),
                'timestamp': log_data.get('timestamp')
            })

    if log_data.get('status_code') == '401':
        alerts.append({
            'severity': 'high',
            'message': 'Unauthorized access attempt detected',
            'source': log_data.get('ip'),
            'timestamp': log_data.get('timestamp')
        })

    # Check for brute force attempts
    if log_data.get('status_code') in ['401', '403']:
        ip = log_data.get('ip')
        if ip:
            # Simple brute force detection (would be more sophisticated in real implementation)
            alerts.append({
                'severity': 'medium',
                'message': f'Potential brute force attempt from {ip}',
                'source': ip,
                'timestamp': log_data.get('timestamp')
            })

    return alerts


def store_alerts(alerts):
    """Store alerts in database."""
    if not alerts:
        return

    conn = sqlite3.connect('siem_data.db')
    c = conn.cursor()

    for alert in alerts:
        c.execute('''
            INSERT INTO alerts (timestamp, severity, message, source)
            VALUES (?, ?, ?, ?)
        ''', (alert['timestamp'], alert['severity'], alert['message'], alert['source']))

    conn.commit()
    conn.close()


def log_processing_worker():
    """Background worker to process logs continuously."""
    global log_collector
    while True:
        try:
            if log_collector:
                # Process new logs
                df = log_collector.process_logs()
                if not df.empty:
                    # Store logs in database
                    conn = sqlite3.connect('siem_data.db')
                    df.to_sql('logs', conn, if_exists='append', index=False)
                    conn.close()

                    # Analyze each log entry for threats
                    all_alerts = []
                    for _, row in df.iterrows():
                        log_data = row.to_dict()
                        alerts = analyze_log_entry(log_data)
                        all_alerts.extend(alerts)

                    # Store alerts
                    store_alerts(all_alerts)

                    logger.info(
                        f"Processed {len(df)} logs, generated {len(all_alerts)} alerts")

            time.sleep(10)  # Process every 10 seconds
        except Exception as e:
            logger.error(f"Error in log processing worker: {e}")
            time.sleep(30)


@app.route('/')
def serve_dashboard():
    """Serve the React dashboard."""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


@app.route('/api/dashboard')
def get_dashboard_data():
    """Get dashboard data including alerts, logs, and system metrics."""
    try:
        conn = sqlite3.connect('siem_data.db')

        # Get alert statistics
        alert_stats = pd.read_sql_query('''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN severity = 'high' THEN 1 ELSE 0 END) as high,
                SUM(CASE WHEN severity = 'medium' THEN 1 ELSE 0 END) as medium,
                SUM(CASE WHEN severity = 'low' THEN 1 ELSE 0 END) as low
            FROM alerts WHERE created_at > datetime('now', '-24 hours')
        ''', conn)

        # Get recent alerts
        recent_alerts = pd.read_sql_query('''
            SELECT id, severity, message, source, timestamp, created_at
            FROM alerts 
            ORDER BY created_at DESC 
            LIMIT 10
        ''', conn)

        # Get log statistics
        log_stats = pd.read_sql_query('''
            SELECT 
                COUNT(*) as processed,
                SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) as errors
            FROM logs WHERE processed_at > datetime('now', '-24 hours')
        ''', conn)

        conn.close()

        # Safely extract stats, providing defaults for empty results
        def safe_int_extract(df, col_name, default=0):
            if df.empty or col_name not in df.columns:
                return default
            value = df.iloc[0][col_name]
            return int(value) if value is not None else default

        total_alerts = safe_int_extract(alert_stats, 'total', 0)
        high_alerts = safe_int_extract(alert_stats, 'high', 0)
        medium_alerts = safe_int_extract(alert_stats, 'medium', 0)
        low_alerts = safe_int_extract(alert_stats, 'low', 0)

        processed = safe_int_extract(log_stats, 'processed', 0)
        errors = safe_int_extract(log_stats, 'errors', 0)

        success_rate = ((processed - errors) / processed *
                        100) if processed > 0 else 100

        # Prepare dashboard data
        dashboard_data = {
            "alerts": {
                "total": total_alerts,
                "high": high_alerts,
                "medium": medium_alerts,
                "low": low_alerts,
                "recent": recent_alerts.to_dict('records') if not recent_alerts.empty else []
            },
            "logs": {
                "processed": processed,
                "errors": errors,
                "success_rate": round(success_rate, 2)
            },
            "threats": {
                # "blocked" can be considered the total number of alerts generated
                "blocked": total_alerts,
                # "allowed" is a conceptual number, representing non-alerting traffic
                "allowed": processed - total_alerts,
                "categories": ["Brute Force", "Admin Access", "Unauthorized Access", "Suspicious Patterns"]
            },
            "system": {
                "cpu": 45,  # Mock data - would be real system metrics
                "memory": 67,
                "disk": 23,
                "uptime": "15d 7h 23m"
            }
        }

        return jsonify(dashboard_data)

    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        return jsonify({"error": "Failed to fetch dashboard data"}), 500


@app.route('/api/alerts')
def get_alerts():
    """Get all alerts with pagination."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        severity = request.args.get('severity', '')

        conn = sqlite3.connect('siem_data.db')

        query = '''
            SELECT id, timestamp, severity, message, source, resolved, created_at
            FROM alerts
        '''
        params = []

        if severity:
            query += ' WHERE severity = ?'
            params.append(severity)

        query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
        params.extend([per_page, (page - 1) * per_page])

        alerts = pd.read_sql_query(query, conn, params=params)

        # Get total count
        count_query = 'SELECT COUNT(*) as total FROM alerts'
        if severity:
            count_query += ' WHERE severity = ?'
            total_count = pd.read_sql_query(count_query, conn, params=[
                                            severity] if severity else [])
        else:
            total_count = pd.read_sql_query(count_query, conn)

        conn.close()

        return jsonify({
            "alerts": alerts.to_dict('records'),
            "total": int(total_count.iloc[0]['total']),
            "page": page,
            "per_page": per_page
        })

    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        return jsonify({"error": "Failed to fetch alerts"}), 500


@app.route('/api/logs')
def get_logs():
    """Get processed logs with pagination."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)

        conn = sqlite3.connect('siem_data.db')

        logs = pd.read_sql_query('''
            SELECT id, timestamp, ip, method, path, status_code, user_agent, processed_at
            FROM logs
            ORDER BY processed_at DESC
            LIMIT ? OFFSET ?
        ''', conn, params=[per_page, (page - 1) * per_page])

        # Get total count
        total_count = pd.read_sql_query(
            'SELECT COUNT(*) as total FROM logs', conn)

        conn.close()

        return jsonify({
            "logs": logs.to_dict('records'),
            "total": int(total_count.iloc[0]['total']),
            "page": page,
            "per_page": per_page
        })

    except Exception as e:
        logger.error(f"Error getting logs: {e}")
        return jsonify({"error": "Failed to fetch logs"}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze_custom_log():
    """Analyze custom log data."""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400

        alerts = analyze_log_entry(data)

        # Store the analysis results
        store_alerts(alerts)

        return jsonify({
            "alerts_generated": len(alerts),
            "alerts": alerts
        })

    except Exception as e:
        logger.error(f"Error analyzing custom log: {e}")
        return jsonify({"error": "Failed to analyze log"}), 500


def initialize_components():
    """Initialize all SIEM components."""
    global log_collector, ai_integrator

    try:
        # Initialize database
        init_database()

        # Initialize log collector
        log_collector = LogCollector()
        logger.info("Log collector initialized")

        # Initialize AI integrator
        try:
            ai_integrator = AIIntegrator()
            logger.info("AI integrator initialized")
        except Exception as e:
            logger.warning(f"AI integrator initialization failed: {e}")

        # Start log processing worker
        worker_thread = Thread(target=log_processing_worker, daemon=True)
        worker_thread.start()
        logger.info("Log processing worker started")

    except Exception as e:
        logger.error(f"Failed to initialize components: {e}")
        raise


if __name__ == '__main__':
    try:
        initialize_components()
        logger.info("Starting SIEM Lite server...")
        app.run(host='0.0.0.0', port=5000, debug=True)
    except Exception as e:
        logger.error(f"Failed to start server: {e}")
        sys.exit(1)
