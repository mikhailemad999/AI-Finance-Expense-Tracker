import { useState, useEffect } from 'react';
import { Loader2 } from 'lucide-react';
import toast from 'react-hot-toast';
import axiosClient from '../api/axiosClient';

export default function TransactionForm({ onSuccess, onCancel }) {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    amount: '',
    description: '',
    date: new Date().toISOString().split('T')[0],
    category: '',
    notes: ''
  });

  useEffect(() => {
    axiosClient.get('/categories/').then(res => setCategories(res.data.data));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    let payload = { ...formData, amount: parseFloat(formData.amount) };
    if (!payload.category) delete payload.category; // Let AI decide if empty

    try {
      const res = await axiosClient.post('/transactions/', payload);
      const tx = res.data.data;
      
      // If classification happened, notify user
      if (!payload.category && tx.ai_category) {
        toast.success(`Classified as ${tx.ai_category} (${(tx.confidence_score*100).toFixed(0)}% confidence)`);
      } else {
        toast.success('Transaction added successfully');
      }
      onSuccess();
    } catch (err) {
      toast.error('Failed to add transaction');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="text-xs font-medium text-white/50 mb-1 block">Amount ($)</label>
        <input 
          type="number" step="0.01" min="0.01" required
          className="input-field" placeholder="25.50"
          value={formData.amount} onChange={e => setFormData({...formData, amount: e.target.value})}
        />
      </div>
      <div>
        <label className="text-xs font-medium text-white/50 mb-1 block">Description</label>
        <input 
          type="text" required
          className="input-field" placeholder="Uber to airport"
          value={formData.description} onChange={e => setFormData({...formData, description: e.target.value})}
        />
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="text-xs font-medium text-white/50 mb-1 block">Date</label>
          <input 
            type="date" required max={new Date().toISOString().split('T')[0]}
            className="input-field"
            value={formData.date} onChange={e => setFormData({...formData, date: e.target.value})}
          />
        </div>
        <div>
          <label className="text-xs font-medium text-white/50 mb-1 block">Category <span className="text-brand-400 text-[10px]">(Optional for AI)</span></label>
          <select 
            className="input-field bg-surface-800"
            value={formData.category} onChange={e => setFormData({...formData, category: e.target.value})}
          >
            <option value="">Auto-categorize</option>
            {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
      </div>
      <div>
        <label className="text-xs font-medium text-white/50 mb-1 block">Notes (Optional)</label>
        <input 
          type="text"
          className="input-field" placeholder="Company trip..."
          value={formData.notes} onChange={e => setFormData({...formData, notes: e.target.value})}
        />
      </div>
      <div className="flex gap-3 pt-4 border-t border-white/10">
        <button type="button" onClick={onCancel} className="btn-secondary flex-1">Cancel</button>
        <button type="submit" disabled={loading} className="btn-primary flex-1 flex justify-center items-center">
          {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Save Transaction'}
        </button>
      </div>
    </form>
  );
}
