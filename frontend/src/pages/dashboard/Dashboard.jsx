import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { dashboardAPI, alertsAPI } from '../../services/api';
import DuplicateRiskRadar from '../../components/datasets/DuplicateRiskRadar';

function Dashboard() {
  const { user } = useAuth();
  const [stats, setStats] = useState(null);
  const [myRecentAlerts, setMyRecentAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUserDashboardData = async () => {
      try {
        setLoading(true);
        const [statsData, alertsData] = await Promise.all([
          dashboardAPI.getUserStats(user),
          alertsAPI.getMyAlerts(user?.email, user?.fullName),
        ]);
        setStats(statsData);
        setMyRecentAlerts(alertsData.slice(0, 3));
      } catch (err) {
        console.error('Failed to load user dashboard metrics:', err);
      } finally {
        setLoading(false);
      }
    };

    if (user) {
      fetchUserDashboardData();
    }
  }, [user]);

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Personal Research Dashboard</h1>
          <p>Welcome, {user?.fullName || 'Researcher'}. Track your dataset downloads and duplicate prevention records.</p>
        </div>
        <div>
          <Link to="/datasets" className="btn btn-primary btn-sm" style={{ marginRight: '0.5rem' }}>
            Browse Datasets Catalog
          </Link>
          <Link to="/file-compare" className="btn btn-outline btn-sm">
            File Compare Lab
          </Link>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading personal metrics...</p>
        </div>
      ) : (
        <>
          {/* Key Personal Metrics Grid */}
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-title">Repository Datasets</div>
              <div className="stat-value">{stats?.totalDatasets || 0}</div>
              <div className="stat-desc">Available for search & download</div>
            </div>

            <div className="stat-card secondary">
              <div className="stat-title">My Downloads</div>
              <div className="stat-value">{stats?.myDownloadsCount || 0}</div>
              <div className="stat-desc">Requested dataset files</div>
            </div>

            <div className="stat-card accent">
              <div className="stat-title">Duplicates Prevented</div>
              <div className="stat-value">{stats?.duplicatesPrevented || 0}</div>
              <div className="stat-desc">Redundant transfers flagged</div>
            </div>

            <div className="stat-card accent">
              <div className="stat-title">Personal Bandwidth Saved</div>
              <div className="stat-value">{stats?.storageSavedGB || '0.0 GB'}</div>
              <div className="stat-desc">Network bandwidth conserved</div>
            </div>
          </div>

          {/* Personal Recent Alerts */}
          <div className="card">
            <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 className="card-title">My Duplication Alerts</h3>
              <Link to="/alerts" className="btn btn-outline btn-sm">View All My Alerts</Link>
            </div>

            {myRecentAlerts.length === 0 ? (
              <div style={{ padding: '1rem 0', color: 'var(--color-text-muted)', fontSize: '0.85rem' }}>
                No duplication alerts recorded for your account yet.
              </div>
            ) : (
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Dataset Title</th>
                      <th>Similarity</th>
                      <th>Existing Copy Location</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {myRecentAlerts.map(alert => (
                      <tr key={alert.id}>
                        <td>
                          <Link to={`/datasets/${alert.datasetSlug || alert.datasetId}`} style={{ fontWeight: '600' }}>
                            {alert.datasetName}
                          </Link>
                        </td>
                        <td>
                          <span className="badge badge-gold">{alert.similarityScore}</span>
                        </td>
                        <td style={{ fontSize: '0.8rem' }}>{alert.existingLocation}</td>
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
            )}
          </div>

          <DuplicateRiskRadar />
        </>
      )}
    </div>
  );
}

export default Dashboard;
