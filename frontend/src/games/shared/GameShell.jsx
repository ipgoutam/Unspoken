import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, HelpCircle, RotateCcw } from 'lucide-react';

export function GameShell({ title, subtitle, progress, rules, onReset, children }) {
  const navigate = useNavigate();
  const [showRules, setShowRules] = useState(false);
  const [confirmExit, setConfirmExit] = useState(false);

  return (
    <div className="container" style={{ padding: '32px 20px', maxWidth: '760px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px', gap: '12px', flexWrap: 'wrap' }}>
        <button type="button" className="btn" style={{ padding: '7px 12px' }} onClick={() => setConfirmExit(true)}>
          <ArrowLeft size={16} />
          <span>Exit</span>
        </button>

        {progress && (
          <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
            {progress}
          </span>
        )}

        <div style={{ display: 'flex', gap: '8px' }}>
          {rules && (
            <button type="button" className="btn" onClick={() => setShowRules((s) => !s)} style={{ padding: '7px 12px' }}>
              <HelpCircle size={16} />
              <span>Rules</span>
            </button>
          )}
          {onReset && (
            <button type="button" className="btn" onClick={onReset} style={{ padding: '7px 12px' }}>
              <RotateCcw size={16} />
              <span>Restart</span>
            </button>
          )}
        </div>
      </div>

      {confirmExit && (
        <div className="card" style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
          <span>Leave the current game session?</span>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button type="button" className="btn" onClick={() => setConfirmExit(false)}>Stay</button>
            <button type="button" className="btn btn-primary" onClick={() => navigate('/library')}>Leave</button>
          </div>
        </div>
      )}

      {showRules && rules && (
        <div className="card" style={{ marginBottom: '16px', backgroundColor: 'var(--bg-selected)' }}>
          <strong style={{ display: 'block', marginBottom: '6px' }}>How to Play</strong>
          <p style={{ margin: 0, fontSize: '0.92rem', color: 'var(--text-secondary)' }}>{rules}</p>
        </div>
      )}

      <div style={{ marginBottom: '20px' }}>
        <h1 style={{ margin: '0 0 6px', fontSize: '1.75rem' }}>{title}</h1>
        {subtitle && <p style={{ margin: 0, color: 'var(--text-secondary)' }}>{subtitle}</p>}
      </div>

      {children}
    </div>
  );
}
