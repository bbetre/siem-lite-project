import React, { useState, useEffect, useCallback } from 'react';
import './App.css';
import AlertList from './components/AlertList';
import Statistics from './components/Statistics';
import ThreatChart from './components/ThreatChart';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const WS_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000/ws';

function App() {
  const [alerts, setAlerts] = useState([]);
  const [statistics, setStatistics] = useState({
    total_requests: 0,
    threats_detected: 0,
    anomalies_detected: 0,
    blocked_ips: []
  });
  const [connected, setConnected] = useState(false);
  const [ws, setWs] = useState(null);

  const fetchAlerts = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/alerts?limit=50`);
      const data = await response.json();
      setAlerts(data.alerts || []);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    }
  }, []);

  const fetchStatistics = useCallback(async () => {
    try {
      const response = await fetch(`${API_URL}/api/statistics`);
      const data = await response.json();
      setStatistics(data);
    } catch (error) {
      console.error('Error fetching statistics:', error);
    }
  }, []);

  useEffect(() => {
    fetchAlerts();
    fetchStatistics();
    const interval = setInterval(() => {
      fetchStatistics();
    }, 5000);

    return () => clearInterval(interval);
  }, [fetchAlerts, fetchStatistics]);

  useEffect(() => {
    const connectWebSocket = () => {
      const websocket = new WebSocket(WS_URL);

      websocket.onopen = () => {
        console.log('WebSocket connected');
        setConnected(true);
      };

      websocket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          if (message.type === 'alert') {
            setAlerts(prev => [message.data, ...prev].slice(0, 50));
            fetchStatistics();
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };

      websocket.onclose = () => {
        console.log('WebSocket disconnected');
        setConnected(false);
        setTimeout(connectWebSocket, 3000);
      };

      websocket.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      setWs(websocket);
    };

    connectWebSocket();

    return () => {
      if (ws) {
        ws.close();
      }
    };
  }, []);

  return (
    <div className="App">
      <header className="App-header">
        <h1>SIEM-Lite Security Monitor</h1>
        <div className="connection-status">
          <span className={connected ? 'status-indicator connected' : 'status-indicator disconnected'}></span>
          <span>{connected ? 'Connected' : 'Disconnected'}</span>
        </div>
      </header>
      
      <main className="App-main">
        <div className="dashboard-grid">
          <div className="stats-section">
            <Statistics data={statistics} />
          </div>
          
          <div className="chart-section">
            <ThreatChart alerts={alerts} />
          </div>
          
          <div className="alerts-section">
            <AlertList alerts={alerts} />
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
