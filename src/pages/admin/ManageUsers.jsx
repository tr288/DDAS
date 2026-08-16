import React, { useState, useEffect } from 'react';
import { adminAPI } from '../../services/api';

function ManageUsers() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchUsers = async () => {
      try {
        setLoading(true);
        const data = await adminAPI.getUsers();
        setUsers(data);
      } catch (err) {
        console.error('Error loading users:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchUsers();
  }, []);

  return (
    <div className="page-container">
      <div className="page-header">
        <div className="page-header-title">
          <h1>Institutional User Management</h1>
          <p>Directory of registered researchers, faculty leads, and administrators</p>
        </div>
      </div>

      {loading ? (
        <div className="state-container">
          <div className="spinner"></div>
          <p>Loading institutional user directory...</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>User ID</th>
                <th>Full Name</th>
                <th>Institutional Email</th>
                <th>Department / Lab Node</th>
                <th>Role</th>
              </tr>
            </thead>
            <tbody>
              {users.map(u => (
                <tr key={u.id}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.8rem', fontWeight: '600' }}>{u.id}</td>
                  <td style={{ fontWeight: '600' }}>{u.fullName}</td>
                  <td>{u.email}</td>
                  <td>{u.department}</td>
                  <td>
                    <span className={`role-badge ${u.role === 'ADMIN' ? 'role-badge-admin' : 'role-badge-user'}`}>
                      {u.role}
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

export default ManageUsers;
