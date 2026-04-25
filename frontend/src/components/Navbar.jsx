import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  Receipt,
  BarChart3,
  Wallet,
  Target,
  Bell,
  LogOut,
  Brain,
  Menu,
  X,
} from 'lucide-react';
import { useState, useEffect } from 'react';
import useAuthStore from '../store/authStore';
import axiosClient from '../api/axiosClient';

const navItems = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/transactions', label: 'Transactions', icon: Receipt },
  { path: '/analytics', label: 'Analytics', icon: BarChart3 },
  { path: '/budget', label: 'Budget', icon: Wallet },
  { path: '/goals', label: 'Goals', icon: Target },
];

export default function Navbar() {
  const [isOpen, setIsOpen] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [showAlerts, setShowAlerts] = useState(false);
  const user = useAuthStore((s) => s.user);
  const logout = useAuthStore((s) => s.logout);
  const navigate = useNavigate();

  useEffect(() => {
    fetchAlerts();
    const interval = setInterval(fetchAlerts, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchAlerts = async () => {
    try {
      const res = await axiosClient.get('/alerts/');
      setAlerts(res.data?.data || []);
    } catch {}
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const markAlertRead = async (id) => {
    try {
      await axiosClient.post(`/alerts/${id}/read/`);
      setAlerts((prev) => prev.filter((a) => a.id !== id));
    } catch {}
  };

  return (
    <>
      {/* Mobile header */}
      <div className="md:hidden fixed top-0 left-0 right-0 z-50 bg-surface-800/90 backdrop-blur-xl border-b border-white/5 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center">
            <Brain className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-lg bg-gradient-to-r from-brand-400 to-purple-400 bg-clip-text text-transparent">
            FinanceAI
          </span>
        </div>
        <button onClick={() => setIsOpen(!isOpen)} className="p-2 rounded-lg hover:bg-white/10 transition-colors">
          {isOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {/* Sidebar */}
      <aside
        className={`fixed top-0 left-0 h-full w-64 bg-surface-800/80 backdrop-blur-xl border-r border-white/5 z-40 transform transition-transform duration-300 ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        } md:translate-x-0`}
      >
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="p-6 border-b border-white/5">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center shadow-glow">
                <Brain className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="font-bold text-lg bg-gradient-to-r from-brand-400 to-purple-400 bg-clip-text text-transparent">
                  FinanceAI
                </h1>
                <p className="text-[10px] text-white/40 uppercase tracking-wider">Smart Tracker</p>
              </div>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 py-6 px-3 space-y-1">
            {navItems.map(({ path, label, icon: Icon }) => (
              <NavLink
                key={path}
                to={path}
                onClick={() => setIsOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group ${
                    isActive
                      ? 'bg-brand-600/20 text-brand-400 border border-brand-500/20 shadow-glow'
                      : 'text-white/50 hover:text-white hover:bg-white/5'
                  }`
                }
              >
                <Icon className="w-5 h-5 group-hover:scale-110 transition-transform" />
                <span className="font-medium text-sm">{label}</span>
              </NavLink>
            ))}
          </nav>

          {/* Alert bell */}
          <div className="px-3 pb-2">
            <button
              onClick={() => setShowAlerts(!showAlerts)}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-white/50 hover:text-white hover:bg-white/5 transition-all relative"
            >
              <Bell className="w-5 h-5" />
              <span className="font-medium text-sm">Alerts</span>
              {alerts.length > 0 && (
                <span className="absolute right-4 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center animate-pulse-soft">
                  {alerts.length}
                </span>
              )}
            </button>

            {showAlerts && alerts.length > 0 && (
              <div className="mt-2 space-y-2 max-h-48 overflow-y-auto px-2">
                {alerts.map((alert) => (
                  <div
                    key={alert.id}
                    className="p-3 rounded-lg bg-white/5 border border-white/10 text-xs"
                  >
                    <div className="flex items-center justify-between mb-1">
                      <span className={`badge ${alert.type === 'anomaly_detected' ? 'badge-danger' : 'badge-warning'}`}>
                        {alert.type === 'anomaly_detected' ? '⚠️ Anomaly' : '💸 Budget'}
                      </span>
                      <button
                        onClick={() => markAlertRead(alert.id)}
                        className="text-white/30 hover:text-white/60 text-[10px]"
                      >
                        Dismiss
                      </button>
                    </div>
                    <p className="text-white/60 leading-relaxed">{alert.message}</p>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* User profile / logout */}
          <div className="p-4 border-t border-white/5">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-sm font-bold">
                {user?.username?.[0]?.toUpperCase() || '?'}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{user?.username || 'User'}</p>
                <p className="text-[10px] text-white/40 truncate">{user?.email || ''}</p>
              </div>
              <button
                onClick={handleLogout}
                className="p-2 rounded-lg hover:bg-red-500/20 text-white/40 hover:text-red-400 transition-all"
                title="Logout"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </aside>

      {/* Mobile overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-30 md:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}
    </>
  );
}
