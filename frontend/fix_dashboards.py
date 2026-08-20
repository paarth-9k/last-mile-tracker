import os

dashboard_code = """import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchOrders = async () => {
      try {
        const res = await api.get('/orders/');
        setOrders(res.data);
      } catch (err: any) {
        setError('Could not connect to the logistics engine.');
      } finally {
        setLoading(false);
      }
    };
    fetchOrders();
  }, []);

  return (
    
      
        
          Logistics Overview
          Authorized Access: {user?.role}
        
        Sign Out
      

      
        Active Consignments
        {user?.role === 'ADMIN' && (
           navigate('/create-order')} className="neo-btn-primary">+ Create Order
        )}
      
      
      {error && {error}}

      
        
            {loading ? (
              
            ) : orders.length === 0 ? (
              
            ) : (
              orders.map(order => {
                // Defensively grab whatever keys the backend returned
                const route = `${order.pickup_pincode || order.pickup || 'N/A'} -> ${order.drop_pincode || order.drop || 'N/A'}`;
                const type = order.order_type || order.type || 'N/A';
                const weight = Number(order.billed_weight || order.actual_weight || order.weight || 0);
                const charge = Number(order.charge || order.total_charge || order.base_charge || order.final_charge || 0);
                const statusStr = String(order.status || 'PENDING').replace('OrderStatus.', '');
                
                return (
                  
                );
              })
            )}
          
          
            
              Order ID
              Route
              Type
              Weight
              Charge
              Status
            
          
          Fetching...No records found.
                    #{order.id}
                    {route}
                    {type}
                    {weight.toFixed(2)} kg
                    ₹{charge.toFixed(2)}
                    
                      
                        {statusStr}
                      
                    
                  
        
      
    
  );
}
"""

agent_code = """import React, { useEffect, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';

export default function AgentDashboard() {
  const { user, logout } = useAuth();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchOrders = async () => {
    try {
      const res = await api.get('/orders/');
      setOrders(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchOrders(); }, []);

  const handleStatusUpdate = async (orderId: number, nextStatus: string) => {
    try {
      await api.patch(`/orders/${orderId}/status`, { status: nextStatus });
      fetchOrders();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'State transition failed');
    }
  };

  return (
    
      
        Field Agent Portal
        Sign Out
      
      
        
            {orders.map(order => {
              const route = `${order.pickup_pincode || order.pickup || 'N/A'} -> ${order.drop_pincode || order.drop || 'N/A'}`;
              const type = order.order_type || order.type || 'N/A';
              const statusStr = String(order.status || 'PENDING').replace('OrderStatus.', '');
              return (
                
              )
            })}
          
          
            
              Consignment
              Route
              Current State
              Actions
            
          
          
                  #{order.id} ({type})
                  {route}
                  {statusStr}
                  
                     handleStatusUpdate(order.id, 'PICKED_UP')} className="text-xs uppercase underline hover:text-gold mr-2">Pick Up
                     handleStatusUpdate(order.id, 'DELIVERED')} className="text-xs uppercase underline hover:text-gold">Deliver
                  
                
        
      
    
  );
}
"""

customer_code = """import React, { useEffect, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';

export default function CustomerDashboard() {
  const { user, logout } = useAuth();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchCustomerOrders = async () => {
      try {
        const res = await api.get('/orders/');
        setOrders(res.data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchCustomerOrders();
  }, []);

  return (
    
      
        Customer Portal
        Sign Out
      
      
        {loading ? (
           Loading shipments...
        ) : orders.length === 0 ? (
           No shipments found.
        ) : (
          orders.map(order => {
            const route = `${order.pickup_pincode || order.pickup || 'N/A'} -> ${order.drop_pincode || order.drop || 'N/A'}`;
            const type = order.order_type || order.type || 'N/A';
            const weight = Number(order.billed_weight || order.actual_weight || order.weight || 0);
            const charge = Number(order.charge || order.total_charge || order.base_charge || order.final_charge || 0);
            const statusStr = String(order.status || 'PENDING').replace('OrderStatus.', '');
            return (
              
                
                  #{order.id} {type}
                  Route: {route}
                  Weight: {weight.toFixed(2)} kg
                
                
                  Charge
                  ₹{charge.toFixed(2)}
                  {statusStr}
                
              
            )
          })
        )}
      
    
  );
}
"""

os.makedirs('src/pages', exist_ok=True)
with open('src/pages/Dashboard.tsx', 'w') as f: f.write(dashboard_code)
with open('src/pages/AgentDashboard.tsx', 'w') as f: f.write(agent_code)
with open('src/pages/CustomerDashboard.tsx', 'w') as f: f.write(customer_code)

print("Defensive dashboards generated perfectly!")
