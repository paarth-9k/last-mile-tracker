import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';

export default function CustomerDashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [orders, setOrders] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchCustomerOrders = async () => {
    try {
      const res = await api.get('/orders/');
      setOrders(Array.isArray(res.data) ? res.data : []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCustomerOrders();
  }, []);

  const handleReschedule = async (orderId: number, dateStr: string) => {
    if (!dateStr) return alert("Please select a date");
    try {
      await api.post(`/orders/${orderId}/reschedule`, { new_date_str: dateStr });
      alert("Delivery successfully rescheduled!");
      fetchCustomerOrders(); 
    } catch (err: any) {
      alert("Failed to reschedule.");
    }
  };

  return (
    <div className="min-h-screen p-8 max-w-7xl mx-auto">
      <header className="flex justify-between items-end mb-12 border-b border-charcoal-900 pb-4">
        <div><h1 className="text-3xl mb-1">Customer Portal</h1></div>
        <button onClick={logout} className="neo-btn-outline">Sign Out</button>
      </header>

      {/* NEW: The Action Bar with the Create Order Button */}
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-xl">My Shipments</h2>
        <button onClick={() => navigate('/create-order')} className="neo-btn-primary">
          + Create Order
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6">
        {loading ? (
           <div className="neo-card text-center font-serif italic text-marble-300 py-12">Loading shipments...</div>
        ) : orders.length === 0 ? (
           <div className="neo-card text-center font-serif italic text-marble-300 py-12">No shipments found.</div>
        ) : (
          orders.map(order => {
            const pickup = order.pickup_pincode || order.pickup || 'N/A';
            const drop = order.drop_pincode || order.drop || 'N/A';
            const type = order.order_type || order.type || 'N/A';
            const weight = Number(order.billed_weight || order.actual_weight || order.weight || 0);
            const charge = Number(order.calculated_charge || 0);
            const statusStr = String(order.status || 'PENDING').replace('OrderStatus.', '');
            
            return (
              <div key={order.id} className="neo-card flex justify-between items-center">
                <div>
                  <h3 className="text-xl font-serif mb-1">#{order.id} <span className="text-xs font-sans uppercase border border-marble-300 px-2 ml-2">{type}</span></h3>
                  <p className="text-sm text-charcoal-800">Route: <span className="font-medium">{pickup} &rarr; {drop}</span></p>
                  <p className="text-xs text-marble-300">Weight: {weight.toFixed(2)} kg</p>
                </div>
                <div className="text-right flex flex-col items-end">
                  <p className="text-xs uppercase tracking-widest text-marble-300">Charge</p>
                  <p className="font-serif text-lg mb-2">&#8377;{charge.toFixed(2)}</p>
                  <span className={`text-xs uppercase border px-2 py-1 ${statusStr === 'FAILED' ? 'border-red-700 text-red-700' : 'border-charcoal-900'}`}>
                    {statusStr}
                  </span>
                  
                  {statusStr === 'FAILED' && (
                    <div className="mt-4 flex items-center gap-2 border-t border-marble-200 pt-3">
                      <input type="date" id={`date-${order.id}`} className="border border-marble-300 px-2 py-1 text-xs" />
                      <button 
                        onClick={() => {
                          const dateInput = document.getElementById(`date-${order.id}`) as HTMLInputElement;
                          handleReschedule(order.id, dateInput.value);
                        }} 
                        className="text-xs bg-charcoal-900 text-white px-3 py-1 hover:bg-gold transition-colors"
                      >
                        Reschedule
                      </button>
                    </div>
                  )}
                </div>
              </div>
            )
          })
        )}
      </div>
    </div>
  );
}