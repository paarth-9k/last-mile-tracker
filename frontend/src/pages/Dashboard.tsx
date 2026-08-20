import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [orders, setOrders] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // NEW: Filter state
  const [statusFilter, setStatusFilter] = useState('ALL');

  const fetchOrders = async () => {
    try {
      const res = await api.get('/orders/');
      setOrders(Array.isArray(res.data) ? res.data : []);
    } catch (err: any) {
      setError('Could not connect to the logistics engine.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  // NEW: Admin Override Function
  const handleAdminOverride = async (orderId: number, newStatus: string) => {
    try {
      await api.patch(`/orders/${orderId}/status`, { new_status: newStatus, notes: "Admin Manual Override" });
      fetchOrders(); // Refresh the table
    } catch (err: any) {
      alert("Override failed.");
    }
  };

  // NEW: Apply the filter to the data
  const filteredOrders = orders.filter(order => {
    if (statusFilter === 'ALL') return true;
    const currentStatus = String(order.status || 'PENDING').replace('OrderStatus.', '');
    return currentStatus === statusFilter;
  });

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      <header className="flex justify-between items-end mb-12 border-b border-charcoal-900 pb-4">
        <div>
          <h1 className="text-3xl mb-1">Logistics Overview</h1>
          <p className="font-serif italic text-marble-300">Authorized Access: {user?.role}</p>
        </div>
        <button onClick={logout} className="neo-btn-outline">Sign Out</button>
      </header>

      <div className="flex justify-between items-center mb-6">
        <div className="flex items-center gap-4">
          <h2 className="text-xl">Active Consignments</h2>
          {/* NEW: Filter Dropdown */}
          <select 
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="border border-marble-300 px-3 py-1 text-sm bg-white"
          >
            <option value="ALL">All Statuses</option>
            <option value="PENDING">Pending</option>
            <option value="PICKED_UP">Picked Up</option>
            <option value="IN_TRANSIT">In Transit</option>
            <option value="OUT_FOR_DELIVERY">Out for Delivery</option>
            <option value="DELIVERED">Delivered</option>
            <option value="FAILED">Failed</option>
          </select>
        </div>
        
        {user?.role === 'ADMIN' && (
          <button onClick={() => navigate('/create-order')} className="neo-btn-primary">+ Create Order</button>
        )}
      </div>
      
      {error && <div className="bg-red-50 text-red-800 p-4 mb-6 text-sm">{error}</div>}

      <div className="neo-card p-0 overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-marble-200 bg-marble-50">
              <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Order ID</th>
              <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Route</th>
              <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Type</th>
              <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Weight</th>
              <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Charge</th>
              <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Status / Override</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={6} className="py-8 text-center italic text-marble-300">Fetching...</td></tr>
            ) : filteredOrders.length === 0 ? (
              <tr><td colSpan={6} className="py-8 text-center italic text-marble-300">No records found.</td></tr>
            ) : (
              filteredOrders.map(order => {
                const pickup = order.pickup_pincode || order.pickup || 'N/A';
                const drop = order.drop_pincode || order.drop || 'N/A';
                const type = order.order_type || order.type || 'N/A';
                const weight = Number(order.billed_weight || order.actual_weight || order.weight || 0);
                const charge = Number(order.calculated_charge || 0);
                const statusStr = String(order.status || 'PENDING').replace('OrderStatus.', '');
                
                return (
                  <tr key={order.id} className="border-b border-marble-200 hover:bg-marble-50">
                    <td className="py-4 px-6 font-serif">#{order.id}</td>
                    <td className="py-4 px-6 text-sm">{pickup} &rarr; {drop}</td>
                    <td className="py-4 px-6 text-sm">{type}</td>
                    <td className="py-4 px-6 text-sm">{weight.toFixed(2)} kg</td>
                    <td className="py-4 px-6 font-serif">&#8377;{charge.toFixed(2)}</td>
                    <td className="py-4 px-6 flex items-center gap-3">
                      <span className={`text-xs uppercase px-2 py-1 border ${statusStr === 'FAILED' ? 'border-red-700 text-red-700' : 'border-charcoal-900 text-charcoal-900'}`}>
                        {statusStr}
                      </span>
                      {/* NEW: Admin Override Dropdown */}
                      <select 
                        onChange={(e) => handleAdminOverride(order.id, e.target.value)}
                        className="text-xs border border-marble-200 bg-transparent py-1 px-2 hover:border-charcoal-900 transition-colors"
                        defaultValue=""
                      >
                        <option value="" disabled>Override...</option>
                        <option value="PENDING">Force Pending</option>
                        <option value="IN_TRANSIT">Force In Transit</option>
                        <option value="OUT_FOR_DELIVERY">Force Out for Delivery</option>
                        <option value="DELIVERED">Force Delivered</option>
                      </select>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}