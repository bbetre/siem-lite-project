import React from 'react';
import './AlertList.css';

function AlertList({ alerts }) {
  const getSeverityClass = (severity) => {
    switch (severity) {
      case 'critical':
        return 'severity-critical';
      case 'high':
        return 'severity-high';
      case 'medium':
        return 'severity-medium';
      case 'low':
        return 'severity-low';
      default:
        return 'severity-medium';
    }
  };

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  return (
    <div className="alert-list">
      <h2>Real-Time Security Alerts</h2>
      {alerts.length === 0 ? (
        <div className="no-alerts">No alerts detected. System is secure.</div>
      ) : (
        <div className="alerts-container">
          {alerts.map((alert, index) => (
            <div key={alert.id || index} className={`alert-item ${getSeverityClass(alert.severity)}`}>
              <div className="alert-header">
                <span className="alert-severity">{alert.severity?.toUpperCase()}</span>
                <span className="alert-time">{formatTimestamp(alert.timestamp)}</span>
              </div>
              
              <div className="alert-body">
                {alert.threats && alert.threats.length > 0 && (
                  <div className="alert-threats">
                    {alert.threats.map((threat, idx) => (
                      <div key={idx} className="threat-item">
                        <strong>{threat.type}:</strong> {threat.description}
                      </div>
                    ))}
                  </div>
                )}
                
                {alert.is_anomaly && (
                  <div className="alert-anomaly">
                    <strong>Anomaly Detected:</strong> Unusual traffic pattern identified
                  </div>
                )}
                
                {alert.log && (
                  <div className="alert-details">
                    <div className="detail-row">
                      <span className="detail-label">IP:</span>
                      <span className="detail-value">{alert.log.ip}</span>
                    </div>
                    <div className="detail-row">
                      <span className="detail-label">Path:</span>
                      <span className="detail-value">{alert.log.path}</span>
                    </div>
                    <div className="detail-row">
                      <span className="detail-label">Method:</span>
                      <span className="detail-value">{alert.log.method}</span>
                    </div>
                    <div className="detail-row">
                      <span className="detail-label">Status:</span>
                      <span className="detail-value">{alert.log.status}</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default AlertList;
