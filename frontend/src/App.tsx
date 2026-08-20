import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import CreateOrder from './pages/CreateOrder';
import AgentDashboard from './pages/AgentDashboard';
import CustomerDashboard from './pages/CustomerDashboard';

const RoleBasedDashboard = () => {
  const { user } = useAuth();
  if (user?.role === 'AGENT') return <AgentDashboard />;
  if (user?.role === 'CUSTOMER') return <CustomerDashboard />;
  return <Dashboard />; 
};

// FIXED: Using React.ReactNode instead of JSX.Element
const ProtectedRoute = ({ children, allowedRoles }: { children: React.ReactNode; allowedRoles?: string[] }) => {
  const { token, user } = useAuth();
  
  if (!token) return <Navigate to="/login" />;
  
  if (allowedRoles && user?.role && !allowedRoles.includes(user.role)) {
    return <Navigate to="/" />;
  }
  
  return <>{children}</>;
};

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><RoleBasedDashboard /></ProtectedRoute>} />
          <Route 
            path="/create-order" 
            element={
              <ProtectedRoute allowedRoles={['ADMIN', 'CUSTOMER']}>
                <CreateOrder />
              </ProtectedRoute>
            } 
          />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}