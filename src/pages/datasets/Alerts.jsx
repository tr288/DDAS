import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { alertsAPI } from '../../services/api';

function Alerts() {
  const { user } = useAuth();
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUserAlerts = async () => {
      try {
        setLoading(true);
        const data = await alertsAPI.getMyAlerts(user?.email, user?.fullName);
        setAlerts(data);
      } catch (err) {
        console.error('Error fetching personal alerts:', err);
      } finally {
        setLoading(false);
      }
    };

    if (user) {
      fetchUserAlerts();
    }
  }, [user]);

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>My Duplication Alerts</h1>
          <p>Personal audit log of duplicate dataset download attempts flagged by DDAS</p>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Fetching your alert history...</p>
        </div>
      ) : alerts.length === 0 ? (
        <div className="card state-container">
          <h3>No Personal Alerts Logged</h3>
          <p style={{ marginTop: '0.25rem' }}>You have no flagged duplicate dataset download attempts.</p>
          <Link to="/datasets" className="btn btn-primary btn-sm" style={{ marginTop: '1rem' }}>
            Browse Datasets Repository
          </Link>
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
                <th>Existing Copy Holder & Location</th>
                <th>Resolution Status</th>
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
                    <td>
                      <Link to={targetPath} style={{ fontWeight: '600' }}>
                        {alert.datasetName}
                      </Link>
                    </td>
                    <td style={{ fontSize: '0.8rem' }}>{alert.alertType}</td>
                    <td>
                      <span className="badge badge-gold">{alert.similarityScore}</span>
                    </td>
                    <td style={{ fontSize: '0.8rem' }}>{alert.timestamp}</td>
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
                      <Link to={targetPath} className="btn btn-outline btn-sm">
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

export default Alerts;
