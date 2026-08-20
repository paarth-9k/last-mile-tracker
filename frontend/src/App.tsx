// React import not required with the new JSX transform
// import { ReactNode } from 'react';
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
  return <Dashboard />; // Admin dashboard by default
};

// CHANGED: allowedRole (string) is now allowedRoles (array of strings)
const ProtectedRoute = ({ children, allowedRoles }: { children: JSX.Element; allowedRoles?: string[] }) => {
  const { token, user } = useAuth();
  
  if (!token) return <Navigate to="/login" />;
  
  // If the route has restricted roles, check if the user's role is in the allowed list
  if (allowedRoles && user?.role && !allowedRoles.includes(user.role)) {
    return <Navigate to="/" />;
  }
  
  return children;
};

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><RoleBasedDashboard /></ProtectedRoute>} />
          
          {/* CHANGED: We now pass an array allowing both ADMIN and CUSTOMER to access this page */}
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