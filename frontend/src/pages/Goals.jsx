import { useState, useEffect } from 'react';
import { Plus, X, Loader2, Target, Trophy, Calendar, Trash2, ArrowUpRight } from 'lucide-react';
import toast from 'react-hot-toast';
import axiosClient from '../api/axiosClient';
import SkeletonCard from '../components/SkeletonCard';
import EmptyState from '../components/EmptyState';

const EMOJI_OPTIONS = ['🎯', '🏠', '🚗', '✈️', '💻', '📱', '💍', '🎓', '🏖️', '💰', '🎮', '👶', '🐶', '🏋️', '📚'];

export default function Goals() {
  const [goals, setGoals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [showContributeModal, setShowContributeModal] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [contributeAmount, setContributeAmount] = useState('');
  const [formData, setFormData] = useState({
    name: '', target_amount: '', deadline: '', emoji: '🎯', color: '#6366f1',
  });

  useEffect(() => { fetchGoals(); }, []);

  const fetchGoals = async () => {
    setLoading(true);
    try {
      const res = await axiosClient.get('/goals/');
      setGoals(res.data.data);
    } catch { toast.error('Failed to load goals'); }
    finally { setLoading(false); }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!formData.name || !formData.target_amount) return toast.error('Fill required fields');
    setSubmitting(true);
    try {
      await axiosClient.post('/goals/', { ...formData, target_amount: parseFloat(formData.target_amount) });
      toast.success('Goal created!');
      setShowModal(false);
      setFormData({ name: '', target_amount: '', deadline: '', emoji: '🎯', color: '#6366f1' });
      fetchGoals();
    } catch (e) { toast.error(e.response?.data?.message || 'Failed'); }
    finally { setSubmitting(false); }
  };

  const handleContribute = async (goalId) => {
    if (!contributeAmount || parseFloat(contributeAmount) <= 0) return toast.error('Enter a valid amount');
    setSubmitting(true);
    try {
      const res = await axiosClient.post(`/goals/${goalId}/contribute/`, { amount: parseFloat(contributeAmount) });
      toast.success(res.data.message);
      setShowContributeModal(null);
      setContributeAmount('');
      fetchGoals();
    } catch (e) { toast.error(e.response?.data?.message || 'Failed'); }
    finally { setSubmitting(false); }
  };

  const handleDelete = async (id) => {
    if (!confirm('Delete this goal?')) return;
    try {
      await axiosClient.delete(`/goals/${id}/`);
      setGoals(g => g.filter(x => x.id !== id));
      toast.success('Goal deleted');
    } catch { toast.error('Failed to delete'); }
  };

  // SVG circular progress
  const CircularProgress = ({ progress, color, size = 80 }) => {
    const strokeWidth = 6;
    const radius = (size - strokeWidth) / 2;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (Math.min(100, progress) / 100) * circumference;
    return (
      <svg width={size} height={size} className="transform -rotate-90">
        <circle className="progress-ring-bg" cx={size/2} cy={size/2} r={radius} strokeWidth={strokeWidth} />
        <circle
          className="progress-ring-fill"
          cx={size/2} cy={size/2} r={radius} strokeWidth={strokeWidth}
          stroke={color}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
        <text
          x={size/2} y={size/2}
          className="fill-white text-xs font-bold"
          textAnchor="middle" dominantBaseline="central"
          transform={`rotate(90, ${size/2}, ${size/2})`}
        >
          {Math.round(progress)}%
        </text>
      </svg>
    );
  };

  const totalSaved = goals.reduce((s, g) => s + parseFloat(g.current_amount), 0);
  const totalTarget = goals.reduce((s, g) => s + parseFloat(g.target_amount), 0);
  const completedCount = goals.filter(g => g.is_completed).length;

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold">Savings Goals</h1>
          <p className="text-white/50 text-sm">Track progress toward your financial dreams.</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" /> New Goal
        </button>
      </div>

      {/* Summary Cards */}
      {goals.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="glass-card p-5 flex items-center gap-4">
            <div className="p-3 rounded-xl bg-brand-500/20 text-brand-400"><Target className="w-6 h-6" /></div>
            <div>
              <p className="text-xs text-white/40 uppercase tracking-wider">Total Saved</p>
              <p className="text-2xl font-bold">${totalSaved.toFixed(2)}</p>
            </div>
          </div>
          <div className="glass-card p-5 flex items-center gap-4">
            <div className="p-3 rounded-xl bg-purple-500/20 text-purple-400"><ArrowUpRight className="w-6 h-6" /></div>
            <div>
              <p className="text-xs text-white/40 uppercase tracking-wider">Target Total</p>
              <p className="text-2xl font-bold">${totalTarget.toFixed(2)}</p>
            </div>
          </div>
          <div className="glass-card p-5 flex items-center gap-4">
            <div className="p-3 rounded-xl bg-emerald-500/20 text-emerald-400"><Trophy className="w-6 h-6" /></div>
            <div>
              <p className="text-xs text-white/40 uppercase tracking-wider">Completed</p>
              <p className="text-2xl font-bold">{completedCount}<span className="text-sm text-white/50">/{goals.length}</span></p>
            </div>
          </div>
        </div>
      )}

      {/* Goals Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(3)].map((_, i) => <SkeletonCard key={i} lines={5} />)}
        </div>
      ) : goals.length === 0 ? (
        <div className="glass-card">
          <EmptyState
            icon={<Target className="w-8 h-8" />}
            title="No savings goals yet"
            description="Create your first goal — a vacation fund, emergency savings, or a new gadget."
            actionLabel="Create Goal"
            onAction={() => setShowModal(true)}
          />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {goals.map(goal => (
            <div key={goal.id} className={`glass-card p-6 relative group overflow-hidden ${goal.is_completed ? 'border-emerald-500/30' : ''}`}>
              {goal.is_completed && (
                <div className="absolute top-3 right-3 badge badge-success text-[10px]">
                  <Trophy className="w-3 h-3 mr-1" /> Completed!
                </div>
              )}

              <div className="flex items-center gap-4 mb-5">
                <CircularProgress progress={goal.progress} color={goal.color} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xl">{goal.emoji}</span>
                    <h3 className="font-semibold truncate">{goal.name}</h3>
                  </div>
                  {goal.deadline && (
                    <div className="flex items-center gap-1 text-xs text-white/40">
                      <Calendar className="w-3 h-3" />
                      <span>Due {goal.deadline}</span>
                    </div>
                  )}
                </div>
              </div>

              <div className="flex justify-between items-end mb-4">
                <div>
                  <p className="text-xl font-bold">${parseFloat(goal.current_amount).toFixed(2)}</p>
                  <p className="text-xs text-white/40">saved</p>
                </div>
                <div className="text-right">
                  <p className="text-sm font-medium text-white/70">/ ${parseFloat(goal.target_amount).toFixed(2)}</p>
                  <p className={`text-xs font-medium ${goal.remaining <= 0 ? 'text-emerald-400' : 'text-white/50'}`}>
                    ${goal.remaining.toFixed(2)} to go
                  </p>
                </div>
              </div>

              {/* Progress bar */}
              <div className="h-2 w-full bg-white/5 rounded-full overflow-hidden mb-4">
                <div
                  className="h-full rounded-full transition-all duration-1000 ease-out"
                  style={{ width: `${Math.min(100, goal.progress)}%`, backgroundColor: goal.color }}
                />
              </div>

              <div className="flex gap-2">
                {!goal.is_completed && (
                  <button
                    onClick={() => { setShowContributeModal(goal); setContributeAmount(''); }}
                    className="btn-primary flex-1 py-2 text-sm flex items-center justify-center gap-1"
                  >
                    <Plus className="w-3.5 h-3.5" /> Add Funds
                  </button>
                )}
                <button
                  onClick={() => handleDelete(goal.id)}
                  className="p-2 rounded-xl bg-red-500/10 hover:bg-red-500/20 text-red-400 opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create Goal Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="glass-card w-full max-w-md p-6 relative animate-scale-in">
            <button onClick={() => setShowModal(false)} className="absolute top-4 right-4 text-white/50 hover:text-white"><X className="w-5 h-5" /></button>
            <h2 className="text-xl font-bold mb-6">New Savings Goal</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="text-xs font-medium text-white/50 mb-1 block">Goal Name</label>
                <input type="text" required className="input-field" placeholder="Vacation to Japan"
                  value={formData.name} onChange={e => setFormData({...formData, name: e.target.value})} />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-medium text-white/50 mb-1 block">Target Amount ($)</label>
                  <input type="number" required min="1" step="0.01" className="input-field" placeholder="5000"
                    value={formData.target_amount} onChange={e => setFormData({...formData, target_amount: e.target.value})} />
                </div>
                <div>
                  <label className="text-xs font-medium text-white/50 mb-1 block">Deadline (Optional)</label>
                  <input type="date" className="input-field"
                    value={formData.deadline} onChange={e => setFormData({...formData, deadline: e.target.value})} />
                </div>
              </div>
              <div>
                <label className="text-xs font-medium text-white/50 mb-2 block">Pick an Emoji</label>
                <div className="flex flex-wrap gap-2">
                  {EMOJI_OPTIONS.map(em => (
                    <button key={em} type="button"
                      onClick={() => setFormData({...formData, emoji: em})}
                      className={`w-10 h-10 rounded-lg text-lg flex items-center justify-center transition-all ${formData.emoji === em ? 'bg-brand-500/30 border-2 border-brand-500 scale-110' : 'bg-white/5 hover:bg-white/10 border border-transparent'}`}
                    >{em}</button>
                  ))}
                </div>
              </div>
              <div>
                <label className="text-xs font-medium text-white/50 mb-1 block">Color</label>
                <div className="flex gap-2">
                  {['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#f97316'].map(c => (
                    <button key={c} type="button"
                      onClick={() => setFormData({...formData, color: c})}
                      className={`w-8 h-8 rounded-full transition-all ${formData.color === c ? 'ring-2 ring-white ring-offset-2 ring-offset-surface-900 scale-110' : 'hover:scale-110'}`}
                      style={{ backgroundColor: c }}
                    />
                  ))}
                </div>
              </div>
              <button type="submit" disabled={submitting} className="btn-primary w-full mt-4 flex items-center justify-center">
                {submitting ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Create Goal'}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Contribute Modal */}
      {showContributeModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="glass-card w-full max-w-sm p-6 relative animate-scale-in">
            <button onClick={() => setShowContributeModal(null)} className="absolute top-4 right-4 text-white/50 hover:text-white"><X className="w-5 h-5" /></button>
            <h2 className="text-xl font-bold mb-2">Add to {showContributeModal.emoji} {showContributeModal.name}</h2>
            <p className="text-sm text-white/50 mb-6">${showContributeModal.remaining.toFixed(2)} remaining to reach your goal</p>
            <div className="space-y-4">
              <input type="number" min="0.01" step="0.01" className="input-field text-center text-2xl font-bold" placeholder="100.00"
                value={contributeAmount} onChange={e => setContributeAmount(e.target.value)} autoFocus />
              <button onClick={() => handleContribute(showContributeModal.id)} disabled={submitting}
                className="btn-primary w-full flex items-center justify-center">
                {submitting ? <Loader2 className="w-5 h-5 animate-spin" /> : `Save $${contributeAmount || '0'}`}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
