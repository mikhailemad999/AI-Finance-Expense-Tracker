import { useState, useEffect } from 'react';
import { DollarSign, TrendingUp, TrendingDown, AlertTriangle, Wallet, Activity, ShieldCheck, Flame, Lightbulb, Store } from 'lucide-react';
import axiosClient from '../api/axiosClient';
import SkeletonCard from '../components/SkeletonCard';
import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, LineChart, Line, XAxis, YAxis, CartesianGrid } from 'recharts';

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [summaryRes, insightsRes] = await Promise.all([
        axiosClient.get('/analytics/summary/'),
        axiosClient.get('/analytics/insights/'),
      ]);
      setSummary(summaryRes.data.data);
      setInsights(insightsRes.data.data || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
        <div className="h-8 w-48 rounded bg-white/10 skeleton mb-2" />
        <div className="h-4 w-72 rounded bg-white/5 skeleton" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-6">
          {[...Array(4)].map((_, i) => <SkeletonCard key={i} type="metric" />)}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <SkeletonCard type="chart" className="col-span-1 lg:col-span-2" />
          <SkeletonCard type="chart" />
        </div>
      </div>
    );
  }

  if (!summary) return <div className="p-8 text-center text-red-400">Failed to load dashboard</div>;

  const { total_spent, total_income, savings_rate, anomaly_count, category_breakdown, daily_spending,
          mom_change_pct, burn_rate, daily_average, budget_health, top_merchants } = summary;

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="glass-card p-3 text-sm">
          <p className="font-semibold">{payload[0].name || payload[0].payload.day}</p>
          <p className="text-brand-400">${payload[0].value.toFixed(2)}</p>
        </div>
      );
    }
    return null;
  };

  const insightClass = (type) => ({
    success: 'insight-success',
    warning: 'insight-warning',
    danger: 'insight-danger',
    info: 'insight-info',
  }[type] || 'insight-info');

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Financial Overview</h1>
          <p className="text-white/50 text-sm">Welcome back. Here's your summary for this month.</p>
        </div>
      </div>

      {anomaly_count > 0 && (
        <div className="bg-red-500/20 border border-red-500/30 rounded-2xl p-4 flex items-center gap-4 animate-fade-in">
          <div className="p-2 bg-red-500/20 rounded-full text-red-400">
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-red-400 font-semibold text-sm">Anomalies Detected</h3>
            <p className="text-red-300/70 text-xs">AI flagged {anomaly_count} unusual transaction(s) this month. Please review them.</p>
          </div>
        </div>
      )}

      {/* ── Primary Metrics Row ─────────────────────────────────────────── */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="metric-card">
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-brand-500/20 rounded-lg text-brand-400">
              <DollarSign className="w-5 h-5" />
            </div>
            <span className="badge badge-info">Spent</span>
          </div>
          <h3 className="text-3xl font-bold animate-count-up">${total_spent.toFixed(2)}</h3>
          <div className="flex items-center gap-2 mt-1">
            <p className="text-sm text-white/50">Total expenses</p>
            {mom_change_pct !== 0 && (
              <span className={`flex items-center gap-0.5 text-xs font-medium ${mom_change_pct > 0 ? 'text-red-400' : 'text-emerald-400'}`}>
                {mom_change_pct > 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                {Math.abs(mom_change_pct)}%
              </span>
            )}
          </div>
        </div>

        <div className="metric-card" style={{ animationDelay: '0.1s' }}>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-emerald-500/20 rounded-lg text-emerald-400">
              <Wallet className="w-5 h-5" />
            </div>
            <span className="badge badge-success">Income</span>
          </div>
          <h3 className="text-3xl font-bold animate-count-up">${total_income.toFixed(2)}</h3>
          <p className="text-sm text-white/50 mt-1">Monthly budget/income</p>
        </div>

        <div className="metric-card" style={{ animationDelay: '0.2s' }}>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-orange-500/20 rounded-lg text-orange-400">
              <Flame className="w-5 h-5" />
            </div>
            <span className="badge badge-warning">Burn Rate</span>
          </div>
          <h3 className="text-3xl font-bold animate-count-up">${burn_rate.toFixed(0)}</h3>
          <p className="text-sm text-white/50 mt-1">Projected month-end • ${daily_average.toFixed(0)}/day</p>
        </div>

        <div className="metric-card" style={{ animationDelay: '0.3s' }}>
          <div className="flex justify-between items-start mb-4">
            <div className="p-2 bg-blue-500/20 rounded-lg text-blue-400">
              <TrendingUp className="w-5 h-5" />
            </div>
            <span className="badge badge-info">Savings</span>
          </div>
          <h3 className="text-3xl font-bold animate-count-up">{savings_rate}%</h3>
          <p className="text-sm text-white/50 mt-1">Savings rate</p>
        </div>
      </div>

      {/* ── Secondary Metrics Row ──────────────────────────────────────── */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {budget_health !== null && (
          <div className="glass-card p-5 flex items-center gap-4">
            <div className={`p-3 rounded-xl ${budget_health >= 70 ? 'bg-emerald-500/20 text-emerald-400' : budget_health >= 40 ? 'bg-amber-500/20 text-amber-400' : 'bg-red-500/20 text-red-400'}`}>
              <ShieldCheck className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs text-white/40 uppercase tracking-wider">Budget Health</p>
              <p className="text-2xl font-bold">{budget_health}<span className="text-sm text-white/50">/100</span></p>
            </div>
          </div>
        )}

        <div className="glass-card p-5 flex items-center gap-4">
          <div className={`p-3 rounded-xl ${anomaly_count > 0 ? 'bg-red-500/20 text-red-400' : 'bg-gray-500/20 text-gray-400'}`}>
            <AlertTriangle className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-white/40 uppercase tracking-wider">AI Flags</p>
            <p className="text-2xl font-bold">{anomaly_count}</p>
          </div>
        </div>

        <div className="glass-card p-5 flex items-center gap-4">
          <div className="p-3 rounded-xl bg-purple-500/20 text-purple-400">
            <Activity className="w-6 h-6" />
          </div>
          <div>
            <p className="text-xs text-white/40 uppercase tracking-wider">Transactions</p>
            <p className="text-2xl font-bold">{category_breakdown.reduce((s, c) => s + c.count, 0)}</p>
          </div>
        </div>
      </div>

      {/* ── AI Insights Panel ──────────────────────────────────────────── */}
      {insights.length > 0 && (
        <div className="glass-card p-6 animate-fade-in-up">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <Lightbulb className="w-5 h-5 text-amber-400" />
            AI Insights
          </h3>
          <div className="space-y-2">
            {insights.slice(0, 5).map((insight, i) => (
              <div key={i} className={insightClass(insight.type)} style={{ animationDelay: `${i * 0.1}s` }}>
                <span className="text-lg flex-shrink-0 mt-0.5">{insight.icon}</span>
                <p className="text-sm text-white/80 leading-relaxed">{insight.text}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ── Charts + Top Merchants Row ─────────────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="glass-card p-6 col-span-1 lg:col-span-2">
          <h3 className="font-semibold mb-6">Daily Spending (30 Days)</h3>
          <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={daily_spending}>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" vertical={false} />
                <XAxis dataKey="day" stroke="#ffffff50" tick={{fill: '#ffffff50', fontSize: 12}} tickFormatter={(val) => val.substring(5)} />
                <YAxis stroke="#ffffff50" tick={{fill: '#ffffff50', fontSize: 12}} tickFormatter={(val) => `$${val}`} width={60} />
                <Tooltip content={<CustomTooltip />} />
                <Line type="monotone" dataKey="total" stroke="#6366f1" strokeWidth={3} dot={false} activeDot={{r: 6, fill: '#6366f1', stroke: '#fff', strokeWidth: 2}} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card p-6 col-span-1">
          <h3 className="font-semibold mb-6">Spending Breakdown</h3>
          {category_breakdown.length === 0 ? (
             <div className="h-[300px] flex items-center justify-center text-white/40 text-sm">No expenses yet</div>
          ) : (
            <div className="h-[300px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={category_breakdown}
                    innerRadius={70}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="total"
                  >
                    {category_breakdown.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} stroke="rgba(0,0,0,0.2)" />
                    ))}
                  </Pie>
                  <Tooltip content={<CustomTooltip />} />
                </PieChart>
              </ResponsiveContainer>
              <div className="mt-4 space-y-2 max-h-32 overflow-y-auto pr-2">
                {category_breakdown.map((cat, idx) => (
                  <div key={idx} className="flex justify-between text-xs">
                    <div className="flex items-center gap-2">
                      <div className="w-2.5 h-2.5 rounded-full" style={{backgroundColor: cat.color}}></div>
                      <span className="text-white/70 truncate w-24">{cat.name}</span>
                    </div>
                    <span className="font-medium">${cat.total.toFixed(2)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* ── Top Merchants ──────────────────────────────────────────────── */}
      {top_merchants && top_merchants.length > 0 && (
        <div className="glass-card p-6 animate-fade-in-up">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <Store className="w-5 h-5 text-blue-400" />
            Top Merchants This Month
          </h3>
          <div className="space-y-3">
            {top_merchants.map((m, i) => {
              const pct = total_spent > 0 ? (m.total / total_spent * 100) : 0;
              return (
                <div key={i} className="flex items-center gap-4">
                  <span className="text-xs text-white/30 w-4 text-right">#{i + 1}</span>
                  <div className="flex-1">
                    <div className="flex justify-between items-center mb-1">
                      <span className="text-sm font-medium truncate max-w-[200px]">{m.description}</span>
                      <span className="text-sm font-semibold">${m.total.toFixed(2)}</span>
                    </div>
                    <div className="h-1.5 w-full bg-white/5 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-brand-500 to-purple-500 rounded-full transition-all duration-700"
                        style={{ width: `${Math.min(100, pct)}%` }}
                      />
                    </div>
                  </div>
                  <span className="text-xs text-white/40 w-8">{m.count}x</span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
