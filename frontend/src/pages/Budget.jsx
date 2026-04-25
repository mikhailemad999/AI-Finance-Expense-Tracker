import { useState, useEffect } from 'react';
import { Plus, X, Loader2, Edit2, Trash2, Wallet, Settings, Check, Trash } from 'lucide-react';
import toast from 'react-hot-toast';
import axiosClient from '../api/axiosClient';

export default function Budget() {
  const [budgets, setBudgets] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showCatManager, setShowCatManager] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [catSubmitting, setCatSubmitting] = useState(false);
  
  const currentDate = new Date();
  const [filterMonth, setFilterMonth] = useState(currentDate.getMonth() + 1);
  const [filterYear, setFilterYear] = useState(currentDate.getFullYear());

  const [formData, setFormData] = useState({
    category: '',
    monthly_limit: '',
    month: filterMonth,
    year: filterYear
  });

  const [newCat, setNewCat] = useState({ name: '', color: '#6366f1' });

  useEffect(() => {
    fetchData();
  }, [filterMonth, filterYear]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [bRes, cRes] = await Promise.all([
        axiosClient.get(`/budgets/?month=${filterMonth}&year=${filterYear}`),
        axiosClient.get('/categories/')
      ]);
      setBudgets(bRes.data.data);
      setCategories(cRes.data.data);
    } catch (e) {
      toast.error('Failed to load budget data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.category || !formData.monthly_limit) return toast.error('Fill required fields');
    
    setSubmitting(true);
    try {
      await axiosClient.post('/budgets/', {
        ...formData,
        monthly_limit: parseFloat(formData.monthly_limit)
      });
      toast.success('Budget saved');
      setShowModal(false);
      fetchData();
    } catch (e) {
      toast.error(e.response?.data?.message || 'Failed to save');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id) => {
    if(!confirm('Delete this budget rule?')) return;
    try {
      await axiosClient.delete(`/budgets/${id}/`);
      setBudgets(b => b.filter(x => x.id !== id));
      toast.success('Deleted');
    } catch {
      toast.error('Failed to delete');
    }
  };

  const handleAddCategory = async (e) => {
    e.preventDefault();
    if (!newCat.name) return toast.error('Name required');
    setCatSubmitting(true);
    try {
      const { data } = await axiosClient.post('/categories/', newCat);
      setCategories([...categories, data.data]);
      setNewCat({ name: '', color: '#6366f1' });
      toast.success('Category added');
    } catch (e) {
      toast.error('Failed to add category');
    } finally {
      setCatSubmitting(false);
    }
  };

  const handleDeleteCategory = async (id) => {
    if (!confirm('Are you sure? This will also delete any budgets linked to this category.')) return;
    try {
      await axiosClient.delete(`/categories/${id}/`);
      setCategories(categories.filter(c => c.id !== id));
      setBudgets(budgets.filter(b => b.category !== id));
      toast.success('Category deleted');
    } catch (e) {
      toast.error('Failed to delete category');
    }
  };

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold">Month Budget</h1>
          <p className="text-white/50 text-sm">Set limits and track category spending.</p>
        </div>
        
        <div className="flex items-center gap-3 w-full md:w-auto">
          <select 
            value={filterMonth} onChange={(e) => setFilterMonth(parseInt(e.target.value))}
            className="input-field py-2 flex-1 md:w-40 bg-surface-800"
          >
            {Array.from({length: 12}, (_, i) => i + 1).map(m => (
              <option key={m} value={m}>{new Date(2000, m - 1).toLocaleString('default', { month: 'long' })}</option>
            ))}
          </select>
          <input 
            type="number" value={filterYear} onChange={(e) => setFilterYear(parseInt(e.target.value))}
            className="input-field py-2 w-24 bg-surface-800 text-center" min="2000"
          />
          <button onClick={() => {
            setFormData({...formData, month: filterMonth, year: filterYear, category: '', monthly_limit: '', id: null});
            setShowModal(true);
          }} className="btn-primary py-2 px-4 whitespace-nowrap">
            <Plus className="w-4 h-4 inline-block mr-1" /> Add
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {loading ? (
          <div className="col-span-full py-12 flex justify-center"><Loader2 className="w-8 h-8 animate-spin text-brand-400" /></div>
        ) : budgets.length === 0 ? (
          <div className="col-span-full py-12 glass-card border-dashed border-white/20 text-center text-white/50">
            No budgets configured for this month. 
          </div>
        ) : budgets.map(b => (
          <div key={b.id} className="glass-card p-5 relative group overflow-hidden">
            {/* Progress bg */}
            <div 
              className="absolute bottom-0 left-0 h-1 transition-all duration-500"
              style={{
                width: `${Math.min(100, b.percentage)}%`,
                backgroundColor: b.percentage >= 100 ? '#ef4444' : b.percentage >= 80 ? '#f59e0b' : '#10b981'
              }}
            />
            
            <div className="flex justify-between items-start mb-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl flex items-center justify-center bg-white/5" style={{color: b.category_color}}>
                  <Wallet className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="font-semibold">{b.category_name}</h3>
                  <p className="text-xs text-white/40">{b.percentage}% Used</p>
                </div>
              </div>
              <div className="opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
                <button onClick={() => {
                  setFormData({category: b.category, monthly_limit: b.monthly_limit, month: b.month, year: b.year, id: b.id});
                  setShowModal(true);
                }} className="p-1.5 rounded bg-white/5 hover:bg-white/10 text-white/50 hover:text-white"><Edit2 className="w-3.5 h-3.5" /></button>
                <button onClick={() => handleDelete(b.id)} className="p-1.5 rounded bg-red-500/10 hover:bg-red-500/20 text-red-400"><Trash2 className="w-3.5 h-3.5" /></button>
              </div>
            </div>
            
            <div className="flex justify-between items-end mt-6">
              <div>
                <p className="text-2xl font-bold">${b.spent.toFixed(2)}</p>
                <p className="text-xs text-white/40 mt-0.5">spent</p>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-white/70">/ ${parseFloat(b.monthly_limit).toFixed(2)}</p>
                <p className={`text-xs mt-0.5 font-medium ${b.remaining < 0 ? 'text-red-400' : 'text-emerald-400'}`}>
                  ${Math.abs(b.remaining).toFixed(2)} {b.remaining < 0 ? 'over' : 'left'}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="glass-card w-full max-w-md p-6 relative animate-scale-in">
            <button onClick={() => { setShowModal(false); setShowCatManager(false); }} className="absolute top-4 right-4 text-white/50 hover:text-white">
              <X className="w-5 h-5" />
            </button>
            <h2 className="text-xl font-bold mb-6">
              {showCatManager ? 'Manage Categories' : (formData.id ? 'Edit Budget' : 'Set Budget Limit')}
            </h2>
            
            {!showCatManager ? (
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <div className="flex justify-between items-center mb-1">
                    <label className="text-xs font-medium text-white/50">Category</label>
                    <button 
                      type="button" onClick={() => setShowCatManager(true)}
                      className="text-[10px] uppercase tracking-wider text-brand-400 hover:text-brand-300 flex items-center gap-1"
                    >
                      <Settings className="w-2.5 h-2.5" /> Manage
                    </button>
                  </div>
                  <select 
                    className="input-field bg-surface-800" required 
                    value={formData.category} onChange={e => setFormData({...formData, category: e.target.value})}
                    disabled={formData.id}
                  >
                    <option value="">Select Category</option>
                    {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                  </select>
                </div>
                <div>
                  <label className="text-xs font-medium text-white/50 mb-1 block">Monthly Limit ($)</label>
                  <input 
                    type="number" className="input-field" required step="0.01" min="1"
                    value={formData.monthly_limit} onChange={e => setFormData({...formData, monthly_limit: e.target.value})}
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs font-medium text-white/50 mb-1 block">Month</label>
                    <input type="number" className="input-field bg-surface-800/50" disabled value={formData.month} />
                  </div>
                  <div>
                    <label className="text-xs font-medium text-white/50 mb-1 block">Year</label>
                    <input type="number" className="input-field bg-surface-800/50" disabled value={formData.year} />
                  </div>
                </div>
                
                <button type="submit" disabled={submitting} className="btn-primary w-full mt-4 flex items-center justify-center">
                  {submitting ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Save Budget'}
                </button>
              </form>
            ) : (
              <div className="space-y-6">
                <form onSubmit={handleAddCategory} className="flex gap-2">
                  <div className="flex-1 space-y-2">
                    <input 
                      type="text" className="input-field py-2" placeholder="New category name..."
                      value={newCat.name} onChange={e => setNewCat({...newCat, name: e.target.value})}
                    />
                    <div className="flex gap-2 overflow-x-auto pb-1">
                      {['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4'].map(color => (
                        <button 
                          key={color} type="button" onClick={() => setNewCat({...newCat, color})}
                          className={`w-6 h-6 rounded-full flex-shrink-0 border-2 ${newCat.color === color ? 'border-white' : 'border-transparent'}`}
                          style={{ backgroundColor: color }}
                        />
                      ))}
                    </div>
                  </div>
                  <button type="submit" disabled={catSubmitting} className="btn-primary px-3 self-start py-2">
                    {catSubmitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Plus className="w-4 h-4" />}
                  </button>
                </form>

                <div className="space-y-2 max-h-60 overflow-y-auto pr-2">
                  <p className="text-[10px] uppercase tracking-widest text-white/30 font-bold">Existing Categories</p>
                  {categories.map(c => (
                    <div key={c.id} className="flex items-center justify-between p-3 rounded-xl bg-white/5 border border-white/5 group">
                      <div className="flex items-center gap-3">
                        <div className="w-3 h-3 rounded-full" style={{ backgroundColor: c.color }} />
                        <span className="text-sm font-medium">{c.name}</span>
                      </div>
                      <button 
                        onClick={() => handleDeleteCategory(c.id)}
                        className="opacity-0 group-hover:opacity-100 p-1 text-red-400 hover:bg-red-500/10 rounded transition-all"
                      >
                        <Trash className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  ))}
                </div>

                <button 
                  onClick={() => setShowCatManager(false)}
                  className="w-full btn-secondary text-sm flex items-center justify-center gap-2"
                >
                  <Check className="w-4 h-4" /> Done
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
