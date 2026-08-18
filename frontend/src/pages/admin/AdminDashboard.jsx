import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { adminAPI } from '../../services/api';

function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAdminData = async () => {
      try {
        setLoading(true);
        const [statsData, activityData] = await Promise.all([
          adminAPI.getStats(),
          adminAPI.getActivity(),
        ]);
        setStats(statsData);
        setActivity(activityData);
      } catch (err) {
        console.error('Error loading admin statistics:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchAdminData();
  }, []);

  return (
    <div className="page-container">
      {/* 1. Admin Heading */}
      <div className="page-header">
        <div className="page-header-title">
          <h1>Institutional Admin Console</h1>
          <p>System-wide dataset duplication statistics, storage efficiency, and user access oversight</p>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading admin infrastructure metrics...</p>
        </div>
      ) : (
        /* Single-Column Vertical Flow */
        <div className="vertical-admin-flow">
          {/* 2. Institutional Statistics */}
          <div>
            <h2 style={{ fontSize: '1.1rem', color: 'var(--color-primary-navy)', marginBottom: '0.75rem' }}>
              Institutional Repository Statistics
            </h2>
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-title">Total Datasets</div>
                <div className="stat-value">{stats?.totalDatasets || 0}</div>
                <div className="stat-desc">Registered in repository catalog</div>
              </div>

              <div className="stat-card secondary">
                <div className="stat-title">Active Researchers</div>
                <div className="stat-value">{stats?.totalUsers || 0}</div>
                <div className="stat-desc">Registered institutional accounts</div>
              </div>

              <div className="stat-card accent">
                <div className="stat-title">Duplicates Prevented</div>
                <div className="stat-value">{stats?.duplicatesPrevented || 0}</div>
                <div className="stat-desc">Flagged & redirected downloads</div>
              </div>

              <div className="stat-card accent">
                <div className="stat-title">Storage & Bandwidth Saved</div>
                <div className="stat-value">{stats?.storageSavedGB || '0 GB'}</div>
                <div className="stat-desc">Conserved network WAN traffic</div>
              </div>

              <div className="stat-card">
                <div className="stat-title">Cache Hit Ratio</div>
                <div className="stat-value" style={{ color: 'var(--color-secondary-sage)' }}>
                  {stats?.cacheHitRatio || '0%'}
                </div>
                <div className="stat-desc">Requests served from local node</div>
              </div>
            </div>
          </div>

          {/* 3. Duplication Monitoring */}
          <div className="card">
            <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 className="card-title">Institutional Duplication Monitoring Log</h3>
              <Link to="/admin/alerts" className="btn btn-outline btn-sm">Full System Alerts</Link>
            </div>

            {activity?.alerts?.length === 0 ? (
              <p style={{ color: 'var(--color-text-muted)', fontSize: '0.85rem' }}>No duplication alerts recorded.</p>
            ) : (
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Dataset Title</th>
                      <th>Similarity</th>
                      <th>Requesting User</th>
                      <th>Existing Holder</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {activity?.alerts?.slice(0, 5).map(alert => (
                      <tr key={alert.id}>
                        <td>
                          <Link to={`/datasets/${alert.datasetSlug || alert.datasetId}`} style={{ fontWeight: '600' }}>
                            {alert.datasetName}
                          </Link>
                        </td>
                        <td><span className="badge badge-gold">{alert.similarityScore}</span></td>
                        <td>{alert.requestingUser}</td>
                        <td>{alert.existingUser}</td>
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

          {/* 4. Admin Operations (Single-Column Block) */}
          <div className="card">
            <div className="card-header">
              <h3 className="card-title">Admin Operations & Control Panel</h3>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1rem' }}>
              <Link to="/admin/datasets" className="btn btn-primary">
                📂 Manage Dataset Catalog
              </Link>
              <Link to="/admin/users" className="btn btn-secondary">
                👥 Manage Users & Access
              </Link>
              <Link to="/admin/activity" className="btn btn-accent">
                📊 Download Activity Records
              </Link>
              <Link to="/admin/alerts" className="btn btn-outline">
                ⚠️ System-wide Alerts Audit
              </Link>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AdminDashboard;
