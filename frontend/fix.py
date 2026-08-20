import os

login_code = """import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError('Invalid credentials. Please try again.');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="w-full max-w-md neo-card p-10 flex flex-col items-center">
        <div className="w-12 h-12 border border-charcoal-900 rounded-full flex items-center justify-center mb-6">
          <span className="font-serif text-xl italic">L</span>
        </div>
        <h1 className="text-3xl mb-2 text-center">Sign In</h1>
        <p className="text-marble-300 mb-8 font-serif italic">Last-Mile Logistics Portal</p>
        {error && <div className="text-red-700 text-sm mb-4 font-medium">{error}</div>}
        <form onSubmit={handleSubmit} className="w-full flex flex-col gap-6">
          <div className="flex flex-col">
            <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Email Address</label>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required className="w-full" />
          </div>
          <div className="flex flex-col">
            <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Password</label>
            <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required className="w-full" />
          </div>
          <button type="submit" className="neo-btn-primary mt-4">Authenticate</button>
        </form>
        <div className="mt-8 pt-6 border-t border-marble-200 w-full text-center">
          <p className="text-xs text-charcoal-800 uppercase tracking-widest">Demo Credentials</p>
          <p className="text-sm font-serif italic text-marble-300 mt-2">admin@unthinkable.com / admin123</p>
        </div>
      </div>
    </div>
  );
}
"""

dashboard_code = """import React from 'react';
import { useAuth } from '../contexts/AuthContext';

export default function Dashboard() {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen p-8">
      <header className="flex justify-between items-center mb-12 border-b border-charcoal-900 pb-4">
        <h1 className="text-2xl">Logistics Overview</h1>
        <div className="flex items-center gap-6">
          <span className="text-sm tracking-widest uppercase">Role: {user?.role}</span>
          <button onClick={logout} className="neo-btn-outline">Sign Out</button>
        </div>
      </header>
      <div className="neo-card">
        <p className="font-serif italic">Welcome to the portal. Your specific dashboard widgets will load here.</p>
      </div>
    </div>
  );
}
"""

with open("src/pages/Login.tsx", "w") as f:
    f.write(login_code)
with open("src/pages/Dashboard.tsx", "w") as f:
    f.write(dashboard_code)

print("Files successfully written with all HTML tags intact!")
