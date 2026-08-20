import React, { useEffect, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import api from '../services/api';

export default function AgentDashboard() {
    const { user, logout } = useAuth();
    const [orders, setOrders] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    const fetchOrders = async () => {
        try {
            const res = await api.get('/orders/');
            setOrders(Array.isArray(res.data) ? res.data : []);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => { fetchOrders(); }, []);

    const handleStatusUpdate = async (orderId: number, nextStatus: string) => {
        try {
            await api.patch(`/orders/${orderId}/status`, { new_status: nextStatus });
            fetchOrders();
        } catch (err: any) {
            alert(err.response?.data?.detail || 'State transition failed');
        }
    };

    return (
        <div className="min-h-screen p-8 max-w-7xl mx-auto">
            <header className="flex justify-between items-end mb-12 border-b border-charcoal-900 pb-4">
                <div><h1 className="text-3xl mb-1">Field Agent Portal</h1></div>
                <button onClick={logout} className="neo-btn-outline">Sign Out</button>
            </header>
            <div className="neo-card p-0 overflow-hidden">
                <table className="w-full text-left border-collapse">
                    <thead>
                        <tr className="border-b border-marble-200 bg-marble-50">
                            <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Consignment</th>
                            <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Route</th>
                            <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal">Current State</th>
                            <th className="py-4 px-6 text-xs uppercase tracking-widest font-normal text-right">Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {orders.map(order => {
                            const pickup = order.pickup_pincode || order.pickup || 'N/A';
                            const drop = order.drop_pincode || order.drop || 'N/A';
                            const type = order.order_type || order.type || 'N/A';
                            const statusStr = String(order.status || 'PENDING').replace('OrderStatus.', '');

                            return (
                                <tr key={order.id} className="border-b border-marble-200 hover:bg-marble-50">
                                    <td className="py-4 px-6 font-serif">#{order.id} ({type})</td>
                                    <td className="py-4 px-6 text-sm">{pickup} &rarr; {drop}</td>
                                    <td className="py-4 px-6">
                                        <span className="text-xs uppercase border border-charcoal-900 text-charcoal-900 px-2 py-1">
                                            {statusStr}
                                        </span>
                                    </td>
                                    <td className="py-4 px-6 text-right space-x-2">

                                        {/* Step 1 */}
                                        {(statusStr === 'PENDING' || statusStr === 'ASSIGNED') && (
                                            <button onClick={() => handleStatusUpdate(order.id, 'PICKED_UP')} className="text-xs uppercase underline hover:text-gold">
                                                Pick Up
                                            </button>
                                        )}

                                        {/* Step 2 */}
                                        {statusStr === 'PICKED_UP' && (
                                            <button onClick={() => handleStatusUpdate(order.id, 'IN_TRANSIT')} className="text-xs uppercase underline hover:text-gold">
                                                Mark In Transit
                                            </button>
                                        )}

                                        {/* Step 3 */}
                                        {statusStr === 'IN_TRANSIT' && (
                                            <button onClick={() => handleStatusUpdate(order.id, 'OUT_FOR_DELIVERY')} className="text-xs uppercase underline hover:text-gold">
                                                Out for Delivery
                                            </button>
                                        )}

                                        {/* Step 4 (Final Decision) */}
                                        {statusStr === 'OUT_FOR_DELIVERY' && (
                                            <>
                                                <button onClick={() => handleStatusUpdate(order.id, 'DELIVERED')} className="text-xs uppercase underline hover:text-gold mr-3">
                                                    Deliver
                                                </button>
                                                <button onClick={() => handleStatusUpdate(order.id, 'FAILED')} className="text-xs uppercase underline text-red-700 hover:text-red-500">
                                                    Fail
                                                </button>
                                            </>
                                        )}

                                        {/* Completed */}
                                        {(statusStr === 'DELIVERED' || statusStr === 'FAILED') && (
                                            <span className="text-xs text-marble-300 italic">Task Completed</span>
                                        )}

                                    </td>
                                </tr>
                            )
                        })}
                    </tbody>
                </table>
            </div>
        </div>
    );
}