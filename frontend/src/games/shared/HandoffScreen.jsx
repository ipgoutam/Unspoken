import { Eye } from 'lucide-react';

export function HandoffScreen({ playerName, prompt = 'Pass the device so private information stays hidden.', onReady }) {
  return (
    <div className="card" style={{ textAlign: 'center', padding: '40px 24px' }}>
      <p style={{ margin: '0 0 8px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>PASS DEVICE TO</p>
      <h2 style={{ margin: '0 0 10px', fontSize: '1.6rem' }}>{playerName}</h2>
      <p style={{ margin: '0 0 24px', color: 'var(--text-secondary)', fontSize: '0.95rem' }}>{prompt}</p>
      <button type="button" className="btn btn-primary" onClick={onReady}>
        <Eye size={16} />
        <span>I am {playerName} — Reveal</span>
      </button>
    </div>
  );
}
