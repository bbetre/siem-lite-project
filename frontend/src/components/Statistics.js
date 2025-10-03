import React from 'react';
import './Statistics.css';

function Statistics({ data }) {
  return (
    <div className="statistics">
      <h2>System Statistics</h2>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{data.total_requests?.toLocaleString() || 0}</div>
          <div className="stat-label">Total Requests</div>
        </div>
        
        <div className="stat-card threats">
          <div className="stat-value">{data.threats_detected?.toLocaleString() || 0}</div>
          <div className="stat-label">Threats Detected</div>
        </div>
        
        <div className="stat-card anomalies">
          <div className="stat-value">{data.anomalies_detected?.toLocaleString() || 0}</div>
          <div className="stat-label">Anomalies</div>
        </div>
        
        <div className="stat-card blocked">
          <div className="stat-value">{data.blocked_ips?.length || 0}</div>
          <div className="stat-label">Blocked IPs</div>
        </div>
      </div>
      
      {data.blocked_ips && data.blocked_ips.length > 0 && (
        <div className="blocked-ips-list">
          <h3>Blocked IP Addresses</h3>
          <div className="ip-list">
            {data.blocked_ips.slice(0, 10).map((ip, index) => (
              <div key={index} className="ip-item">{ip}</div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Statistics;
