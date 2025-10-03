import React, { useMemo } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './ThreatChart.css';

function ThreatChart({ alerts }) {
  const chartData = useMemo(() => {
    const threatCounts = {};
    
    alerts.forEach(alert => {
      if (alert.threats && alert.threats.length > 0) {
        alert.threats.forEach(threat => {
          const type = threat.type || 'Unknown';
          threatCounts[type] = (threatCounts[type] || 0) + 1;
        });
      }
    });
    
    return Object.entries(threatCounts).map(([name, count]) => ({
      name,
      count
    })).sort((a, b) => b.count - a.count);
  }, [alerts]);

  const severityData = useMemo(() => {
    const severityCounts = {
      critical: 0,
      high: 0,
      medium: 0,
      low: 0
    };
    
    alerts.forEach(alert => {
      const severity = alert.severity || 'medium';
      if (severityCounts[severity] !== undefined) {
        severityCounts[severity]++;
      }
    });
    
    return Object.entries(severityCounts).map(([name, count]) => ({
      name: name.charAt(0).toUpperCase() + name.slice(1),
      count
    }));
  }, [alerts]);

  return (
    <div className="threat-chart">
      <h2>Threat Analysis</h2>
      
      <div className="chart-container">
        <h3>Threats by Type</h3>
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="count" fill="#e74c3c" />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="no-data">No threat data available</div>
        )}
      </div>
      
      <div className="chart-container">
        <h3>Alerts by Severity</h3>
        {alerts.length > 0 ? (
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={severityData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="count" fill="#3498db" />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <div className="no-data">No alert data available</div>
        )}
      </div>
    </div>
  );
}

export default ThreatChart;
