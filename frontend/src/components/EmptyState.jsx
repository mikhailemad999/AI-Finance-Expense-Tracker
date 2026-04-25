/**
 * Premium empty state component.
 * Usage: <EmptyState icon={<Receipt />} title="No transactions" description="..." action={...} />
 */
export default function EmptyState({ icon, title, description, actionLabel, onAction }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-6 text-center">
      <div className="w-16 h-16 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center text-white/20 mb-5">
        {icon}
      </div>
      <h3 className="text-lg font-semibold text-white/60 mb-2">{title}</h3>
      {description && (
        <p className="text-sm text-white/30 max-w-xs leading-relaxed mb-6">{description}</p>
      )}
      {actionLabel && onAction && (
        <button onClick={onAction} className="btn-primary text-sm px-5 py-2">
          {actionLabel}
        </button>
      )}
    </div>
  );
}
