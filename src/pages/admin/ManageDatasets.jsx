import React, { useState, useEffect } from 'react';
import { adminAPI } from '../../services/api';

function ManageDatasets() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchDatasets = async () => {
      try {
        setLoading(true);
        const data = await adminAPI.getDatasets();
        setDatasets(data);
      } catch (err) {
        console.error('Error fetching admin dataset list:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDatasets();
  }, []);

  const filteredDatasets = datasets.filter(d =>
    d.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    d.category.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Dataset Repository Management</h1>
          <p>Admin control over institutional dataset index, metadata schemas, and local storage nodes</p>
        </div>
        <button className="btn btn-primary btn-sm" onClick={() => alert('Add dataset feature placeholder for FastAPI endpoint.')}>
          + Register New Dataset
        </button>
      </div>

      <div className="form-group" style={{ maxWidth: '400px', marginBottom: '1.25rem' }}>
        <input
          type="text"
          className="form-input"
          placeholder="Filter datasets by name or category..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading dataset administration index...</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Dataset Name</th>
                <th>Category</th>
                <th>Size</th>
                <th>Availability</th>
                <th>SHA-256 Checksum</th>
                <th>Institute Copy</th>
              </tr>
            </thead>
            <tbody>
              {filteredDatasets.map(d => (
                <tr key={d.id}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', fontWeight: '600' }}>{d.id}</td>
                  <td style={{ fontWeight: '600' }}>{d.name}</td>
                  <td><span className="badge badge-navy">{d.category}</span></td>
                  <td>{d.size}</td>
                  <td>{d.availability}</td>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.75rem' }}>{d.checksum}</td>
                  <td>
                    {d.existingCopy?.hasCopy ? (
                      <span className="badge badge-gold">Active Copy</span>
                    ) : (
                      <span className="badge badge-success">Clean</span>
                    )}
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

export default ManageDatasets;
