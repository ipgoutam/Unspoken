export function ScoreBoard({ players, scores }) {
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px', marginBottom: '16px' }}>
      {players.map((p) => {
        const id = typeof p === 'string' ? p : p.id;
        const name = typeof p === 'string' ? p : p.name;
        return (
          <div key={id} className="card" style={{ padding: '8px 14px' }}>
            <span style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{name}: </span>
            <strong>{scores?.[id] ?? 0}</strong>
          </div>
        );
      })}
    </div>
  );
}
