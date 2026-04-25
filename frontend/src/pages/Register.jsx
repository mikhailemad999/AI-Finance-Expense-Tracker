import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Brain, Mail, Lock, User, Target, ArrowRight, Loader2 } from 'lucide-react';
import toast from 'react-hot-toast';
import useAuthStore from '../store/authStore';
import axiosClient from '../api/axiosClient';

export default function Register() {
  const [formData, setFormData] = useState({
    email: '',
    username: '',
    password: '',
    password_confirm: '',
    monthly_income: '',
    currency: 'USD'
  });
  const [loading, setLoading] = useState(false);
  const login = useAuthStore((s) => s.login);
  const navigate = useNavigate();

  const [errorDump, setErrorDump] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (formData.password !== formData.password_confirm) {
        return toast.error('Passwords do not match');
    }
    
    setLoading(true);
    setErrorDump(null);
    try {
      const res = await axiosClient.post('/auth/register/', formData);
      login(res.data.data);
      toast.success('Account created successfully');
      navigate('/');
    } catch (err) {
      toast.error(err.response?.data?.message || 'Registration failed');
      setErrorDump(JSON.stringify(err.response?.data || err.message));
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value });

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden bg-surface-900">
      {errorDump && (
        <div style={{ position: 'absolute', top: 0, left: 0, right: 0, background: 'red', color: 'white', padding: '20px', zIndex: 9999, wordBreak: 'break-all' }}>
          ACTUAL ERROR DUMP: {errorDump}
        </div>
      )}
      <div className="absolute top-1/4 right-1/4 w-96 h-96 bg-brand-500/20 rounded-full mix-blend-screen filter blur-[100px] animate-pulse-soft" />
      <div className="absolute bottom-1/4 left-1/4 w-96 h-96 bg-emerald-500/20 rounded-full mix-blend-screen filter blur-[100px] animate-pulse-soft" style={{ animationDelay: '1s' }} />
      
      <div className="glass-card w-full max-w-md p-8 relative z-10 animate-scale-in">
        <div className="flex flex-col items-center mb-8">
          <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-brand-500 to-emerald-600 flex items-center justify-center shadow-glow mb-4">
            <Brain className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold bg-gradient-to-r from-brand-400 to-emerald-400 bg-clip-text text-transparent">
            Join FinanceAI
          </h1>
          <p className="text-white/50 text-sm mt-1">Start tracking expenses intelligently</p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-1">
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <Mail className="w-5 h-5 text-white/30" />
              </div>
              <input
                type="email" name="email" value={formData.email} onChange={handleChange}
                className="input-field pl-11 py-2.5" placeholder="Email Address" required
              />
            </div>
          </div>

          <div className="space-y-1">
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <User className="w-5 h-5 text-white/30" />
              </div>
              <input
                type="text" name="username" value={formData.username} onChange={handleChange}
                className="input-field pl-11 py-2.5" placeholder="Username" required
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <Lock className="w-5 h-5 text-white/30" />
              </div>
              <input
                type="password" name="password" value={formData.password} onChange={handleChange}
                className="input-field pl-11 py-2.5" placeholder="Password" required minLength={8}
              />
            </div>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <Lock className="w-5 h-5 text-white/30" />
              </div>
              <input
                type="password" name="password_confirm" value={formData.password_confirm} onChange={handleChange}
                className="input-field pl-11 py-2.5" placeholder="Confirm" required minLength={8}
              />
            </div>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div className="col-span-2 relative">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <Target className="w-5 h-5 text-white/30" />
              </div>
              <input
                type="number" name="monthly_income" value={formData.monthly_income} onChange={handleChange}
                className="input-field pl-11 py-2.5" placeholder="Monthly Income" required min="0" step="0.01"
              />
            </div>
            <select
              name="currency" value={formData.currency} onChange={handleChange}
              className="input-field py-2.5 bg-surface-800"
            >
              <option value="USD">USD ($)</option>
              <option value="EUR">EUR (€)</option>
              <option value="GBP">GBP (£)</option>
            </select>
          </div>

          <button
            type="submit" disabled={loading}
            className="btn-primary w-full mt-6 py-3 flex items-center justify-center gap-2 group bg-gradient-to-r from-brand-600 to-emerald-500 hover:from-brand-500 hover:to-emerald-400"
          >
            {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : (
              <>Create Account <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" /></>
            )}
          </button>
        </form>

        <p className="text-center text-sm text-white/50 mt-8">
          Already have an account?{' '}
          <Link to="/login" className="text-brand-400 hover:text-brand-300 font-medium transition-colors">
            Sign In
          </Link>
        </p>
      </div>
    </div>
  );
}
