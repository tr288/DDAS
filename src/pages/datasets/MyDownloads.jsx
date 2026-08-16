import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { downloadsAPI } from '../../services/api';

function MyDownloads() {
  const { user } = useAuth();
  const [downloads, setDownloads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterStatus, setFilterStatus] = useState('All');

  useEffect(() => {
    const fetchDownloads = async () => {
      try {
        setLoading(true);
        const data = await downloadsAPI.getMyDownloads(user?.email);
        setDownloads(data);
      } catch (err) {
        console.error('Error loading downloads:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDownloads();
  }, [user]);

  const filteredDownloads = filterStatus === 'All'
    ? downloads
    : downloads.filter(d => d.status.toLowerCase().includes(filterStatus.toLowerCase()));

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>My Download Requests & Cache History</h1>
          <p>Track your dataset download history and DDAS duplicate prevention records</p>
        </div>
        <div>
          <select
            className="form-select"
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            style={{ width: 'auto' }}
          >
            <option value="All">All Download Statuses</option>
            <option value="Downloaded">Clean Downloads</option>
            <option value="anyway">Downloaded Anyway</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Fetching download log records...</p>
        </div>
      ) : filteredDownloads.length === 0 ? (
        <div className="card state-container">
          <h3>No Downloads Logged</h3>
          <p style={{ marginTop: '0.25rem' }}>You have not requested any dataset downloads yet.</p>
          <Link to="/datasets" className="btn btn-primary btn-sm" style={{ marginTop: '1rem' }}>
            Browse Datasets Repository
          </Link>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Dataset Name</th>
                <th>Download Timestamp</th>
                <th>Size</th>
                <th>Format</th>
                <th>Download Status</th>
                <th>DDAS Duplicate Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {filteredDownloads.map(item => {
                const targetPath = `/datasets/${item.datasetSlug || item.datasetId}`;
                return (
                  <tr key={item.id}>
                    <td>
                      <Link to={targetPath} style={{ fontWeight: '600' }}>
                        {item.datasetName}
                      </Link>
                    </td>
                    <td>{item.downloadedAt}</td>
                    <td>{item.size}</td>
                    <td>{item.format}</td>
                    <td>
                      <span className={`badge ${item.status === 'Downloaded anyway' ? 'badge-gold' : 'badge-success'}`}>
                        {item.status}
                      </span>
                    </td>
                    <td style={{ fontSize: '0.8rem' }}>
                      {item.duplicatePreventionStatus}
                    </td>
                    <td>
                      <Link to={targetPath} className="btn btn-outline btn-sm">
                        Inspect Dataset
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

export default MyDownloads;
