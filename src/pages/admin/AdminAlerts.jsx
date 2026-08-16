import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { alertsAPI } from '../../services/api';

function AdminAlerts() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchSystemAlerts = async () => {
      try {
        setLoading(true);
        const data = await alertsAPI.getSystemAlerts();
        setAlerts(data);
      } catch (err) {
        console.error('Error fetching system alerts:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchSystemAlerts();
  }, []);

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>System-wide Duplication Alerts</h1>
          <p>Institutional audit trail of all duplicate dataset download requests across campus laboratories</p>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading system alert log...</p>
        </div>
      ) : alerts.length === 0 ? (
        <div className="card state-container">
          <h3>No Duplication Alerts</h3>
          <p style={{ marginTop: '0.25rem' }}>No duplication alerts recorded in the system.</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Alert ID</th>
                <th>Dataset Name</th>
                <th>Alert Type</th>
                <th>Similarity %</th>
                <th>Timestamp</th>
                <th>Requesting User</th>
                <th>Existing Copy Holder & Location</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map(alert => {
                const targetPath = `/datasets/${alert.datasetSlug || alert.datasetId}`;
                return (
                  <tr key={alert.id}>
                    <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', fontWeight: '600' }}>
                      {alert.id}
                    </td>
                    <td style={{ fontWeight: '600' }}>{alert.datasetName}</td>
                    <td style={{ fontSize: '0.8rem' }}>{alert.alertType}</td>
                    <td>
                      <span className="badge badge-gold">{alert.similarityScore}</span>
                    </td>
                    <td style={{ fontSize: '0.8rem' }}>{alert.timestamp}</td>
                    <td>
                      <div><strong>{alert.requestingUser}</strong></div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>{alert.requestingDept}</div>
                    </td>
                    <td>
                      <div><strong>{alert.existingUser}</strong></div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--color-text-muted)' }}>{alert.existingLocation}</div>
                    </td>
                    <td>
                      <span className={`badge ${alert.status === 'Prevented' ? 'badge-success' : 'badge-warning'}`}>
                        {alert.status}
                      </span>
                    </td>
                    <td>
                      <Link to={targetPath} className="btn btn-primary btn-sm">
                        View Dataset
                      </Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default AdminAlerts;
