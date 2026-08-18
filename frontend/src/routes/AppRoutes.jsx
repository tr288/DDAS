import React from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

import Login from '../pages/auth/Login';
import Signup from '../pages/auth/Signup';
import Dashboard from '../pages/dashboard/Dashboard';
import Datasets from '../pages/datasets/Datasets';
import DatasetDetails from '../pages/datasets/DatasetDetails';
import MyDownloads from '../pages/datasets/MyDownloads';
import Alerts from '../pages/datasets/Alerts';
import Profile from '../pages/user/Profile';
import FileCompareLab from '../pages/tools/FileCompareLab';

import AdminDashboard from '../pages/admin/AdminDashboard';
import ManageDatasets from '../pages/admin/ManageDatasets';
import ManageUsers from '../pages/admin/ManageUsers';
import DownloadActivity from '../pages/admin/DownloadActivity';
import AdminAlerts from '../pages/admin/AdminAlerts';

/**
 * Protected Route (Requires Authentication)
 */
function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="state-container" style={{ padding: '4rem 1rem' }}>
        <div className="spinner"></div>
        <p>Verifying authentication status...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
}

/**
 * Admin Protected Route (Requires ADMIN Role)
 */
function AdminRoute({ children }) {
  const { isAuthenticated, isAdmin, loading } = useAuth();

  if (loading) {
    return (
      <div className="state-container" style={{ padding: '4rem 1rem' }}>
        <div className="spinner"></div>
        <p>Verifying administrator privileges...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (!isAdmin) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
}

/**
 * Root Index Redirect
 */
function RootRedirect() {
  const { isAuthenticated, isAdmin, loading } = useAuth();

  if (loading) return null;

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <Navigate to={isAdmin ? "/admin/dashboard" : "/dashboard"} replace />;
}

function AppRoutes() {
  return (
    <Routes>
      {/* Root redirect */}
      <Route path="/" element={<RootRedirect />} />

      {/* Public Auth Routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />

      {/* Regular User Routes */}
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/datasets"
        element={
          <ProtectedRoute>
            <Datasets />
          </ProtectedRoute>
        }
      />
      <Route
        path="/datasets/:slug"
        element={
          <ProtectedRoute>
            <DatasetDetails />
          </ProtectedRoute>
        }
      />
      <Route
        path="/downloads"
        element={
          <ProtectedRoute>
            <MyDownloads />
          </ProtectedRoute>
        }
      />
      <Route
        path="/alerts"
        element={
          <ProtectedRoute>
            <Alerts />
          </ProtectedRoute>
        }
      />
      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <Profile />
          </ProtectedRoute>
        }
      />
      <Route
        path="/file-compare"
        element={
          <ProtectedRoute>
            <FileCompareLab />
          </ProtectedRoute>
        }
      />

      {/* Admin Dedicated Routes */}
      <Route
        path="/admin/dashboard"
        element={
          <AdminRoute>
            <AdminDashboard />
          </AdminRoute>
        }
      />
      <Route
        path="/admin/datasets"
        element={
          <AdminRoute>
            <ManageDatasets />
          </AdminRoute>
        }
      />
      <Route
        path="/admin/users"
        element={
          <AdminRoute>
            <ManageUsers />
          </AdminRoute>
        }
      />
      <Route
        path="/admin/activity"
        element={
          <AdminRoute>
            <DownloadActivity />
          </AdminRoute>
        }
      />
      <Route
        path="/admin/alerts"
        element={
          <AdminRoute>
            <AdminAlerts />
          </AdminRoute>
        }
      />

      {/* Catch-all fallback */}
      <Route path="*" element={<RootRedirect />} />
    </Routes>
  );
}

export default AppRoutes;
