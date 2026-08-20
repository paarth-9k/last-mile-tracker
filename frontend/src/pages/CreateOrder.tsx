import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

export default function CreateOrder() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const [formData, setFormData] = useState({
    pickup_pincode: '600127',
    drop_pincode: '110001',
    length: 10,
    breadth: 10,
    height: 10,
    actual_weight: 1.5,
    order_type: 'B2C',
    payment_type: 'PREPAID'
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      await api.post('/orders/', {
        ...formData,
        length: Number(formData.length),
        breadth: Number(formData.breadth),
        height: Number(formData.height),
        actual_weight: Number(formData.actual_weight)
      });
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create order. Check pincode coverage.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen p-8 max-w-3xl mx-auto">
      <header className="mb-12 border-b border-charcoal-900 pb-4 flex justify-between items-end">
        <div>
          <h1 className="text-3xl mb-1">New Consignment</h1>
          <p className="font-serif italic text-marble-300">Enter package metrics and routing details</p>
        </div>
        <button type="button" onClick={() => navigate('/')} className="neo-btn-outline">Cancel</button>
      </header>

      {error && <div className="bg-red-50 border border-red-200 text-red-800 p-4 mb-6 rounded-sm text-sm">{error}</div>}

      <form onSubmit={handleSubmit} className="neo-card flex flex-col gap-8">
        <div>
          <h3 className="text-lg mb-4 border-b border-marble-200 pb-2">Routing Configuration</h3>
          <div className="grid grid-cols-2 gap-6">
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Pickup Pincode</label>
              <input name="pickup_pincode" value={formData.pickup_pincode} onChange={handleChange} required />
            </div>
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Drop Pincode</label>
              <input name="drop_pincode" value={formData.drop_pincode} onChange={handleChange} required />
            </div>
          </div>
        </div>

        <div>
          <h3 className="text-lg mb-4 border-b border-marble-200 pb-2">Package Metrics (cm/kg)</h3>
          <div className="grid grid-cols-4 gap-4">
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Length</label>
              <input type="number" step="0.1" name="length" value={formData.length} onChange={handleChange} required />
            </div>
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Breadth</label>
              <input type="number" step="0.1" name="breadth" value={formData.breadth} onChange={handleChange} required />
            </div>
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Height</label>
              <input type="number" step="0.1" name="height" value={formData.height} onChange={handleChange} required />
            </div>
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Weight</label>
              <input type="number" step="0.1" name="actual_weight" value={formData.actual_weight} onChange={handleChange} required />
            </div>
          </div>
        </div>

        <div>
          <h3 className="text-lg mb-4 border-b border-marble-200 pb-2">Service Type</h3>
          <div className="grid grid-cols-2 gap-6">
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Category</label>
              <select name="order_type" value={formData.order_type} onChange={handleChange} className="py-2">
                <option value="B2C">B2C (Retail)</option>
                <option value="B2B">B2B (Bulk)</option>
              </select>
            </div>
            <div className="flex flex-col">
              <label className="text-xs uppercase tracking-widest text-charcoal-800 mb-1">Payment</label>
              <select name="payment_type" value={formData.payment_type} onChange={handleChange} className="py-2">
                <option value="PREPAID">Prepaid</option>
                <option value="COD">Cash on Delivery (COD)</option>
              </select>
            </div>
          </div>
        </div>

        <div className="pt-4 mt-2 border-t border-marble-200 flex justify-end">
          <button type="submit" disabled={loading} className="neo-btn-primary">
            {loading ? 'Calculating...' : 'Generate Consignment'}
          </button>
        </div>
      </form>
    </div>
  );
}