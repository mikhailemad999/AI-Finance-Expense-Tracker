import { useState, useCallback, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { Plus, Upload, UploadCloud, X, Loader2, Sparkles, AlertTriangle, Download, FileText, FileSpreadsheet, ChevronDown, Info } from 'lucide-react';
import toast from 'react-hot-toast';
import axiosClient from '../api/axiosClient';
import TransactionForm from '../components/TransactionForm';
import SkeletonCard from '../components/SkeletonCard';
import EmptyState from '../components/EmptyState';

export default function Transactions() {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [showExportMenu, setShowExportMenu] = useState(false);
  const [importing, setImporting] = useState(false);
  const [selectedTx, setSelectedTx] = useState(null);
  
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);

  const fetchTransactions = async (pageNum = 1) => {
    setLoading(true);
    try {
      const res = await axiosClient.get(`/transactions/?page=${pageNum}`);
      setTransactions(res.data.data.results);
      setTotalPages(Math.ceil(res.data.data.count / 20));
      setPage(pageNum);
    } catch (e) {
      toast.error('Failed to load transactions');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTransactions();
  }, []);

  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setImporting(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axiosClient.post('/transactions/import/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      toast.success(res.data.message);
      setShowImportModal(false);
      fetchTransactions(1);
    } catch (e) {
      toast.error(e.response?.data?.message || 'Import failed');
    } finally {
      setImporting(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    multiple: false
  });

  const handleExport = (format) => {
    const currentDate = new Date();
    const month = currentDate.getMonth() + 1;
    const year = currentDate.getFullYear();
    window.open(
      `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'}/transactions/export/?format=${format}&month=${month}&year=${year}`,
      '_blank'
    );
    setShowExportMenu(false);
  };

  const confidenceBadge = (score) => {
    const pct = Math.round(score * 100);
    if (pct >= 80) return 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30';
    if (pct >= 50) return 'bg-amber-500/20 text-amber-400 border-amber-500/30';
    return 'bg-red-500/20 text-red-400 border-red-500/30';
  };

  return (
    <div className="p-6 md:p-8 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold">Transactions</h1>
          <p className="text-white/50 text-sm">Manage and categorize your spending.</p>
        </div>
        <div className="flex gap-3">
          {/* Export Dropdown */}
          <div className="relative">
            <button
              onClick={() => setShowExportMenu(!showExportMenu)}
              className="btn-secondary flex items-center gap-2"
            >
              <Download className="w-4 h-4" /> Export
              <ChevronDown className="w-3 h-3" />
            </button>
            {showExportMenu && (
              <div className="absolute right-0 mt-2 w-48 glass-card border border-white/10 rounded-xl overflow-hidden z-30 animate-fade-in-up">
                <button onClick={() => handleExport('csv')} className="w-full flex items-center gap-3 px-4 py-3 text-sm hover:bg-white/10 transition-colors text-left">
                  <FileText className="w-4 h-4 text-emerald-400" /> CSV Spreadsheet
                </button>
                <button onClick={() => handleExport('xlsx')} className="w-full flex items-center gap-3 px-4 py-3 text-sm hover:bg-white/10 transition-colors text-left">
                  <FileSpreadsheet className="w-4 h-4 text-blue-400" /> Excel (.xlsx)
                </button>
                <button onClick={() => handleExport('pdf')} className="w-full flex items-center gap-3 px-4 py-3 text-sm hover:bg-white/10 transition-colors text-left">
                  <FileText className="w-4 h-4 text-red-400" /> PDF Report
                </button>
              </div>
            )}
          </div>

          <button onClick={() => setShowImportModal(true)} className="btn-secondary flex items-center gap-2">
            <Upload className="w-4 h-4" /> Import CSV
          </button>
          <button onClick={() => setShowAddModal(true)} className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" /> New Expense
          </button>
        </div>
      </div>

      <div className="glass-card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-white/5 bg-white/5 text-xs uppercase tracking-wider text-white/50">
                <th className="p-4 font-medium">Date</th>
                <th className="p-4 font-medium">Description</th>
                <th className="p-4 font-medium">Category</th>
                <th className="p-4 font-medium text-right">Amount</th>
                <th className="p-4 font-medium text-center">AI</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5 text-sm">
              {loading ? (
                [...Array(5)].map((_, i) => <SkeletonCard key={i} type="table-row" />)
              ) : transactions.length === 0 ? (
                <tr>
                  <td colSpan="5">
                    <EmptyState
                      icon={<FileText className="w-8 h-8" />}
                      title="No transactions yet"
                      description="Add your first expense or import from CSV to get started."
                      actionLabel="Add Expense"
                      onAction={() => setShowAddModal(true)}
                    />
                  </td>
                </tr>
              ) : (
                transactions.map(tx => (
                  <tr
                    key={tx.id}
                    className={`hover:bg-white/[0.02] transition-colors group cursor-pointer ${tx.is_anomaly ? 'border-l-2 border-l-red-500/60' : ''}`}
                    onClick={() => setSelectedTx(selectedTx?.id === tx.id ? null : tx)}
                  >
                    <td className="p-4 whitespace-nowrap text-white/70">{tx.date}</td>
                    <td className="p-4">
                      <p className="font-medium">{tx.description}</p>
                      {tx.notes && <p className="text-xs text-white/40 mt-0.5">{tx.notes}</p>}
                    </td>
                    <td className="p-4">
                      <div className="flex items-center gap-2">
                        <div className="w-2.5 h-2.5 rounded-full flex-shrink-0" style={{backgroundColor: tx.category_color}}></div>
                        <span>{tx.category_name}</span>
                        {!tx.category && tx.ai_category && (
                          <span
                            className={`flex items-center gap-1 text-[10px] px-1.5 py-0.5 rounded border ${confidenceBadge(tx.confidence_score)}`}
                            title={`AI Confidence: ${(tx.confidence_score*100).toFixed(0)}%`}
                          >
                            <Sparkles className="w-3 h-3" />
                            {(tx.confidence_score*100).toFixed(0)}%
                          </span>
                        )}
                      </div>
                    </td>
                    <td className="p-4 text-right font-medium">${parseFloat(tx.amount).toFixed(2)}</td>
                    <td className="p-4 text-center">
                      {tx.is_anomaly && (
                        <div className="flex justify-center" title="Anomalous transaction">
                           <AlertTriangle className="w-4 h-4 text-red-400 animate-pulse" />
                        </div>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* ── Expanded Transaction Detail ─────────────────────────── */}
        {selectedTx && (
          <div className="border-t border-white/10 p-5 bg-white/[0.02] animate-fade-in-up">
            <div className="flex flex-wrap gap-6 text-sm">
              <div>
                <p className="text-xs text-white/40 mb-1">AI Classification</p>
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-brand-400" />
                  <span className="font-medium">{selectedTx.ai_category || 'N/A'}</span>
                  {selectedTx.confidence_score > 0 && (
                    <span className={`text-xs px-2 py-0.5 rounded-full border ${confidenceBadge(selectedTx.confidence_score)}`}>
                      {(selectedTx.confidence_score * 100).toFixed(0)}% confident
                    </span>
                  )}
                </div>
              </div>

              {selectedTx.is_anomaly && (
                <div className="flex-1 min-w-[200px]">
                  <p className="text-xs text-white/40 mb-1">Anomaly Reason</p>
                  <div className="flex items-start gap-2">
                    <Info className="w-4 h-4 text-red-400 mt-0.5 flex-shrink-0" />
                    <p className="text-red-300/80 text-xs leading-relaxed">
                      Amount ${parseFloat(selectedTx.amount).toFixed(2)} flagged with anomaly score {selectedTx.anomaly_score?.toFixed(3) || 'N/A'}. Click to review.
                    </p>
                  </div>
                </div>
              )}

              <div>
                <p className="text-xs text-white/40 mb-1">Source</p>
                <span className="badge badge-info capitalize">{selectedTx.source}</span>
              </div>
            </div>
          </div>
        )}
        
        {/* Pagination */}
        {totalPages > 1 && (
          <div className="p-4 border-t border-white/5 flex items-center justify-between text-sm">
             <button disabled={page === 1} onClick={() => fetchTransactions(page - 1)} className="btn-secondary py-1.5 px-4 text-xs">Previous</button>
             <span className="text-white/50">Page {page} of {totalPages}</span>
             <button disabled={page === totalPages} onClick={() => fetchTransactions(page + 1)} className="btn-secondary py-1.5 px-4 text-xs">Next</button>
          </div>
        )}
      </div>

      {/* Add Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4 min-h-screen pt-[10vh] pb-[10vh] overflow-y-auto">
          <div className="glass-card w-full max-w-lg p-6 relative animate-scale-in my-auto">
            <button onClick={() => setShowAddModal(false)} className="absolute top-4 right-4 text-white/50 hover:text-white">
              <X className="w-5 h-5" />
            </button>
            <h2 className="text-xl font-bold mb-6">New Expense</h2>
            <TransactionForm onSuccess={() => {setShowAddModal(false); fetchTransactions();}} onCancel={() => setShowAddModal(false)} />
          </div>
        </div>
      )}

      {/* Import Modal */}
      {showImportModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="glass-card w-full max-w-md p-6 relative animate-scale-in">
            <button onClick={() => setShowImportModal(false)} className="absolute top-4 right-4 text-white/50 hover:text-white">
              <X className="w-5 h-5" />
            </button>
            <h2 className="text-xl font-bold mb-2">Import CSV</h2>
            <p className="text-white/50 text-sm mb-6">Upload a CSV with columns: amount, description, date</p>
            
            <div {...getRootProps()} className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${isDragActive ? 'border-brand-500 bg-brand-500/10' : 'border-white/20 hover:border-white/40 hover:bg-white/5'}`}>
              <input {...getInputProps()} />
              {importing ? (
                <div className="flex flex-col items-center">
                  <Loader2 className="w-10 h-10 text-brand-400 animate-spin mb-3" />
                  <p className="font-medium">Importing and Running AI...</p>
                </div>
              ) : (
                <div className="flex flex-col items-center text-white/60">
                  <UploadCloud className="w-10 h-10 mb-3 text-white/40" />
                  <p className="font-medium text-white/80">Drag & drop CSV here</p>
                  <p className="text-xs mt-1">or click to browse files</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Mobile FAB */}
      <button
        onClick={() => setShowAddModal(true)}
        className="fab"
        aria-label="Quick add expense"
      >
        <Plus className="w-6 h-6" />
      </button>
    </div>
  );
}
