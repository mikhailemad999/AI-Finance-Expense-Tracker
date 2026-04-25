import { useState, useEffect } from 'react';
import { Loader2, Brain, CheckCircle, XCircle } from 'lucide-react';
import toast from 'react-hot-toast';
import axiosClient from '../api/axiosClient';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, LineChart, Line, Legend } from 'recharts';

export default function Analytics() {
  const [forecasts, setForecasts] = useState([]);
  const [trends, setTrends] = useState(null);
  const [mlStatus, setMlStatus] = useState([]);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [foreRes, trendRes, mlRes] = await Promise.all([
        axiosClient.get('/analytics/forecast/'),
        axiosClient.get('/analytics/trends/'),
        axiosClient.get('/ml/status/')
      ]);
      setForecasts(foreRes.data.data?.forecasts || []);
      setTrends(trendRes.data.data);
      setMlStatus(mlRes.data.data);
    } catch (e) {
      toast.error('Failed to load analytics');
    } finally {
      setLoading(false);
    }
  };

  const handleRetrain = async () => {
    setTraining(true);
    try {
      await axiosClient.post('/ml/train/');
      toast.success('Training started. This will take a moment.');
      setTimeout(fetchData, 5000); // Poll once after 5s
    } catch (e) {
      toast.error(e.response?.data?.message || 'Failed to start training');
    } finally {
      setTraining(false);
    }
  };

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="glass-card p-3 text-sm">
          <p className="font-semibold mb-2 bg-surface-800 px-2 py-1 rounded inline-block">{label}</p>
          {payload.map((p, i) => (
            <p key={i} style={{ color: p.color }} className="font-medium flex justify-between gap-4">
              <span>{p.name}:</span>
              <span>${p.value.toFixed(2)}</span>
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  if (loading) return <div className="p-8 flex justify-center"><Loader2 className="w-8 h-8 animate-spin text-brand-400" /></div>;

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold">Smart Analytics</h1>
          <p className="text-white/50 text-sm">AI-driven insights and forecasting.</p>
        </div>
        <button onClick={handleRetrain} disabled={training} className="btn-secondary flex items-center gap-2 text-brand-400 hover:text-brand-300 border-brand-500/30">
          {training ? <Loader2 className="w-4 h-4 animate-spin" /> : <Brain className="w-4 h-4" />}
          Retrain AI Models
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* ML Status Card */}
        <div className="glass-card p-6 col-span-1 border-brand-500/30 shadow-[0_0_20px_rgba(99,102,241,0.1)]">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <Brain className="w-5 h-5 text-brand-400" /> AI Model Status
          </h3>
          <div className="space-y-4">
            {mlStatus.length === 0 ? (
               <p className="text-sm text-white/50">No models trained yet. Click "Retrain" to start.</p>
            ) : mlStatus.map((m) => (
              <div key={m.model_type} className="bg-white/5 rounded-xl p-3 border border-white/5">
                <div className="flex justify-between items-center mb-1">
                  <span className="text-sm font-medium capitalize">{m.model_type}</span>
                  {m.status === 'completed' && <CheckCircle className="w-4 h-4 text-emerald-400" />}
                  {m.status === 'failed' && <XCircle className="w-4 h-4 text-red-400" />}
                  {(m.status === 'pending' || m.status === 'training') && <Loader2 className="w-4 h-4 text-brand-400 animate-spin" />}
                </div>
                <div className="flex justify-between text-xs text-white/40">
                  <span>Accuracy: {m.accuracy ? `${(m.accuracy * 100).toFixed(1)}%` : 'N/A'}</span>
                  <span>{m.status}</span>
                </div>
                {m.error_message && <p className="text-xs text-red-400 mt-1 truncate" title={m.error_message}>{m.error_message}</p>}
              </div>
            ))}
          </div>
        </div>

        {/* Forecast Card */}
        <div className="glass-card p-6 col-span-1 lg:col-span-2">
          <h3 className="font-semibold mb-1">3-Month Forecast</h3>
          <p className="text-sm text-white/50 mb-6">Predicted future spending based on historical data.</p>
          
          {forecasts.length === 0 ? (
            <div className="h-[200px] flex items-center justify-center text-white/40 text-sm bg-white/5 rounded-xl border border-dashed border-white/20">
              Not enough historical data to generate a forecast. (Need at least 3 months)
            </div>
          ) : (
            <div className="h-[250px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={forecasts}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" vertical={false} />
                  <XAxis dataKey="month" stroke="#ffffff50" tick={{fill: '#ffffff50', fontSize: 12}} tickFormatter={(val, i) => `${val}/${forecasts[i].year}`} />
                  <YAxis stroke="#ffffff50" tick={{fill: '#ffffff50', fontSize: 12}} tickFormatter={(val) => `$${val}`} />
                  <Tooltip cursor={{fill: '#ffffff10'}} content={({active, payload}) => {
                    if (active && payload && payload.length) {
                      return (
                         <div className="glass-card p-2 text-sm text-center">
                           <p className="text-white/50 text-xs mb-1">Predicted</p>
                           <p className="font-bold text-emerald-400">${payload[0].value.toFixed(2)}</p>
                         </div>
                      )
                    }
                    return null;
                  }} />
                  <Bar dataKey="predicted_amount" fill="#10b981" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        {/* Trends Chart */}
        {trends && trends.monthly_totals && trends.monthly_totals.length > 0 && (
          <div className="glass-card p-6 col-span-full">
            <h3 className="font-semibold mb-6">6-Month Spending Trend</h3>
            <div className="h-[300px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends.monthly_totals}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#ffffff10" vertical={false} />
                  <XAxis dataKey="month" stroke="#ffffff50" tick={{fill: '#ffffff50', fontSize: 12}} />
                  <YAxis stroke="#ffffff50" tick={{fill: '#ffffff50', fontSize: 12}} tickFormatter={(val) => `$${val}`} />
                  <Tooltip content={<CustomTooltip />} />
                  <Line type="monotone" dataKey="total" name="Total Spend" stroke="#6366f1" strokeWidth={3} dot={{r: 4, fill: '#1e293b', stroke: '#6366f1', strokeWidth: 2}} activeDot={{r: 6, fill: '#6366f1'}} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
