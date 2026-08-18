import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useTheme } from '../../context/ThemeContext';

function Navbar() {
  const { user, isAuthenticated, isAdmin, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleLogout = () => {
    logout();
    setMobileMenuOpen(false);
    navigate('/login');
  };

  const closeMenu = () => {
    setMobileMenuOpen(false);
  };

  return (
    <nav className="navbar">
      <NavLink to={isAdmin ? "/admin/dashboard" : "/dashboard"} className="navbar-brand" onClick={closeMenu}>
        <span>DDAS</span>
        <span className="navbar-brand-tag">Data Download Duplication Alert System</span>
      </NavLink>

      <button
        className="mobile-nav-toggle"
        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        aria-label="Toggle navigation menu"
      >
        {mobileMenuOpen ? '✕' : '☰'}
      </button>

      <ul className={`navbar-links ${mobileMenuOpen ? 'open' : ''}`}>
        {isAuthenticated && !isAdmin && (
          <>
            <li>
              <NavLink to="/dashboard" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Dashboard
              </NavLink>
            </li>
            <li>
              <NavLink to="/datasets" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Datasets
              </NavLink>
            </li>
            <li>
              <NavLink to="/downloads" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                My Downloads
              </NavLink>
            </li>
            <li>
              <NavLink to="/alerts" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                My Alerts
              </NavLink>
            </li>
            <li>
              <NavLink to="/file-compare" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                File Compare Lab
              </NavLink>
            </li>
            <li>
              <NavLink to="/profile" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Profile
              </NavLink>
            </li>
          </>
        )}

        {isAuthenticated && isAdmin && (
          <>
            <li>
              <NavLink to="/admin/dashboard" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Admin Dashboard
              </NavLink>
            </li>
            <li>
              <NavLink to="/admin/datasets" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Manage Datasets
              </NavLink>
            </li>
            <li>
              <NavLink to="/admin/users" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Manage Users
              </NavLink>
            </li>
            <li>
              <NavLink to="/admin/activity" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Download Activity
              </NavLink>
            </li>
            <li>
              <NavLink to="/admin/alerts" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                System Alerts
              </NavLink>
            </li>
          </>
        )}

        {/* Theme Toggle Button */}
        <li>
          <button
            type="button"
            className="theme-toggle-btn"
            onClick={toggleTheme}
            title="Toggle Light/Dark Theme"
          >
            {theme === 'dark' ? '☀️ Light' : '🌙 Dark'}
          </button>
        </li>

        {isAuthenticated ? (
          <li className="nav-user-info">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span style={{ fontWeight: '600' }}>{user?.fullName || user?.email}</span>
              <span className={`role-badge ${isAdmin ? 'role-badge-admin' : 'role-badge-user'}`}>
                {user?.role || 'USER'}
              </span>
            </div>
            <button
              onClick={handleLogout}
              className="btn btn-outline btn-sm"
              style={{ color: '#F7F7F3', borderColor: 'rgba(255, 255, 255, 0.4)' }}
            >
              Sign Out
            </button>
          </li>
        ) : (
          <>
            <li>
              <NavLink to="/login" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Sign In
              </NavLink>
            </li>
            <li>
              <NavLink to="/signup" className={({ isActive }) => (isActive ? 'active' : '')} onClick={closeMenu}>
                Register Account
              </NavLink>
            </li>
          </>
        )}
      </ul>
    </nav>
  );
}

export default Navbar;
