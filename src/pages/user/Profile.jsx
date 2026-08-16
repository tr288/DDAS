import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { dashboardAPI } from '../../services/api';

function Profile() {
  const { user } = useAuth();
  const [userStats, setUserStats] = useState(null);

  useEffect(() => {
    const fetchStats = async () => {
      if (user) {
        const stats = await dashboardAPI.getUserStats(user);
        setUserStats(stats);
      }
    };
    fetchStats();
  }, [user]);

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Researcher Profile</h1>
          <p>Your institutional user details and activity overview</p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.5rem' }}>
        {/* Profile Card */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">User Information</h3>
          </div>

          <div className="details-grid" style={{ gridTemplateColumns: '1fr' }}>
            <div className="details-item">
              <label>Full Name</label>
              <span>{user?.fullName || 'Institutional Researcher'}</span>
            </div>

            <div className="details-item">
              <label>Institutional Email</label>
              <span>{user?.email}</span>
            </div>

            <div className="details-item">
              <label>Department / Node</label>
              <span>{user?.department || 'Computer Science & Engineering'}</span>
            </div>

            <div className="details-item">
              <label>Access Role</label>
              <span>
                <span className="role-badge role-badge-user">{user?.role || 'USER'}</span>
              </span>
            </div>

            <div className="details-item">
              <label>Account Status</label>
              <span style={{ color: 'var(--color-success)' }}>● Active & Accredited</span>
            </div>
          </div>
        </div>

        {/* Personal Activity Card */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Personal Metrics Overview</h3>
          </div>

          <div className="details-grid" style={{ gridTemplateColumns: '1fr' }}>
            <div className="details-item">
              <label>My Downloads</label>
              <span>{userStats?.myDownloadsCount || 0} Dataset Files</span>
            </div>

            <div className="details-item">
              <label>Duplicates Prevented</label>
              <span>{userStats?.duplicatesPrevented || 0} Flagged Duplicates</span>
            </div>

            <div className="details-item">
              <label>Personal Bandwidth Saved</label>
              <span>{userStats?.storageSavedGB || '0.0 GB'}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Profile;
