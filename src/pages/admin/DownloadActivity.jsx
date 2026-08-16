import React, { useState, useEffect } from 'react';
import { adminAPI } from '../../services/api';

function DownloadActivity() {
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('alerts'); // 'alerts' | 'downloads'

  useEffect(() => {
    const fetchActivity = async () => {
      try {
        setLoading(true);
        const data = await adminAPI.getActivity();
        setActivity(data);
      } catch (err) {
        console.error('Error fetching download activity:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchActivity();
  }, []);

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Download Activity & Duplication Monitoring</h1>
          <p>Real-time audit log of institutional network transfer requests and duplication prevention actions</p>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button
            className={`btn btn-sm ${activeTab === 'alerts' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setActiveTab('alerts')}
          >
            Duplication Alerts ({activity?.alerts?.length || 0})
          </button>
          <button
            className={`btn btn-sm ${activeTab === 'downloads' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setActiveTab('downloads')}
          >
            All Download Records ({activity?.downloads?.length || 0})
          </button>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading activity logs...</p>
        </div>
      ) : activeTab === 'alerts' ? (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Alert ID</th>
                <th>Dataset Name</th>
                <th>Alert Type</th>
                <th>Match %</th>
                <th>Timestamp</th>
                <th>Requestor</th>
                <th>Existing Holder</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {activity?.alerts?.map(alert => (
                <tr key={alert.id}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', fontWeight: '600' }}>{alert.id}</td>
                  <td style={{ fontWeight: '600' }}>{alert.datasetName}</td>
                  <td style={{ fontSize: '0.8rem' }}>{alert.alertType}</td>
                  <td><span className="badge badge-gold">{alert.similarityScore}</span></td>
                  <td style={{ fontSize: '0.8rem' }}>{alert.timestamp}</td>
                  <td>{alert.requestingUser} ({alert.requestingDept})</td>
                  <td>{alert.existingUser} ({alert.existingLocation})</td>
                  <td>
                    <span className={`badge ${alert.status === 'Prevented' ? 'badge-success' : 'badge-warning'}`}>
                      {alert.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Download ID</th>
                <th>Dataset Name</th>
                <th>Timestamp</th>
                <th>User Email</th>
                <th>Size</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {activity?.downloads?.map(dl => (
                <tr key={dl.id}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', fontWeight: '600' }}>{dl.id}</td>
                  <td style={{ fontWeight: '600' }}>{dl.datasetName}</td>
                  <td style={{ fontSize: '0.8rem' }}>{dl.downloadedAt}</td>
                  <td>{dl.userEmail}</td>
                  <td>{dl.size}</td>
                  <td>
                    <span className={`badge ${dl.status === 'Downloaded anyway' ? 'badge-gold' : 'badge-success'}`}>
                      {dl.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default DownloadActivity;
