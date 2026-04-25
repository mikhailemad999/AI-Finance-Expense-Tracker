/**
 * Shimmer skeleton loading component.
 * Usage: <SkeletonCard lines={3} /> or <SkeletonCard type="metric" />
 */
export default function SkeletonCard({ lines = 3, type = 'default', className = '' }) {
  if (type === 'metric') {
    return (
      <div className={`glass-card p-6 animate-pulse ${className}`}>
        <div className="flex justify-between items-start mb-4">
          <div className="w-10 h-10 rounded-lg bg-white/10 skeleton" />
          <div className="w-16 h-5 rounded-full bg-white/10 skeleton" />
        </div>
        <div className="w-24 h-8 rounded bg-white/10 skeleton mb-2" />
        <div className="w-20 h-3 rounded bg-white/5 skeleton" />
      </div>
    );
  }

  if (type === 'chart') {
    return (
      <div className={`glass-card p-6 animate-pulse ${className}`}>
        <div className="w-40 h-5 rounded bg-white/10 skeleton mb-6" />
        <div className="h-[300px] w-full rounded-xl bg-white/5 skeleton" />
      </div>
    );
  }

  if (type === 'table-row') {
    return (
      <tr className="animate-pulse">
        <td className="p-4"><div className="w-20 h-4 rounded bg-white/10 skeleton" /></td>
        <td className="p-4"><div className="w-36 h-4 rounded bg-white/10 skeleton" /></td>
        <td className="p-4"><div className="w-24 h-4 rounded bg-white/10 skeleton" /></td>
        <td className="p-4 text-right"><div className="w-16 h-4 rounded bg-white/10 skeleton ml-auto" /></td>
        <td className="p-4 text-center"><div className="w-6 h-6 rounded-full bg-white/5 skeleton mx-auto" /></td>
      </tr>
    );
  }

  return (
    <div className={`glass-card p-6 animate-pulse space-y-3 ${className}`}>
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className="rounded bg-white/10 skeleton"
          style={{
            height: i === 0 ? '1.25rem' : '0.75rem',
            width: i === 0 ? '60%' : `${Math.random() * 40 + 50}%`,
          }}
        />
      ))}
    </div>
  );
}
