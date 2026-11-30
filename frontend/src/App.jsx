import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import Dashboard from './pages/Dashboard';
import Stations from './pages/Stations';
import Chargers from './pages/Chargers';
import Sessions from './pages/Sessions';
import Customers from './pages/Customers';
import Payments from './pages/Payments';
import Settings from './pages/Settings';
import Login from './pages/Login';
import { useAuth } from './context/AuthContext';

function ProtectedRoute({ children, requiredRoles = [] }) {
  const { isAuthenticated, loading, roleName } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-900 text-slate-400 text-sm">
        Loading VoltCharge Console...
      </div>
    );
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRoles.length > 0 && !requiredRoles.includes(roleName)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="stations" element={<Stations />} />
        <Route path="chargers" element={<Chargers />} />
        <Route path="sessions" element={<Sessions />} />
        <Route 
          path="customers" 
          element={
            <ProtectedRoute requiredRoles={['ADMIN', 'STAFF']}>
              <Customers />
            </ProtectedRoute>
          } 
        />
        <Route path="payments" element={<Payments />} />
        <Route path="settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Route>
    </Routes>
  );
}
