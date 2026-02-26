export default function MemoryPanel({
  memories,
  onDelete,
  onDeleteAll,
  loading,
}) {
  return (
    <div className="memory-panel">
      <div className="memory-section">
        <div className="memory-header">
          <span>Long-Term Memory (Locker)</span>
          {memories.length > 0 && (
            <button className="btn-danger" onClick={onDeleteAll}>
              Forget All
            </button>
          )}
        </div>
        {loading ? (
          <p className="memory-loading">Loading...</p>
        ) : memories.length === 0 ? (
          <p className="memory-empty">No stored memories yet.</p>
        ) : (
          <ul className="memory-list">
            {memories.map((m) => (
              <li key={m.id} className="memory-item">
                <span className="memory-text">{m.memory}</span>
                <button
                  className="btn-delete"
                  onClick={() => onDelete(m.id)}
                  title="Forget this"
                >
                  &times;
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
