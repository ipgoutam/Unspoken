import { useState } from 'react';
import { Lightbulb } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const DIFFERENCES = [
  { id: 'd1', label: 'Extra Cloud', x: 75, y: 22 },
  { id: 'd2', label: 'Missing Window', x: 40, y: 55 },
  { id: 'd3', label: 'Moved Tree', x: 18, y: 60 },
  { id: 'd4', label: 'Sun Rays', x: 20, y: 20 },
  { id: 'd5', label: 'Door Handle', x: 52, y: 74 },
];

export function SpotDifferenceGame({ players }) {
  const [found, setFound] = useState([]);
  const [turnIdx, setTurnIdx] = useState(0);
  const [scores, setScores] = useState(() => Object.fromEntries(players.map((p) => [p, 0])));
  const [hint, setHint] = useState('');

  const activePlayer = players[turnIdx];
  const allFound = found.length === DIFFERENCES.length;

  const handleTap = (e) => {
    if (allFound) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const xPct = ((e.clientX - rect.left) / rect.width) * 100;
    const yPct = ((e.clientY - rect.top) / rect.height) * 100;

    const hit = DIFFERENCES.find(
      (d) => !found.includes(d.id) && Math.hypot(d.x - xPct, d.y - yPct) <= 12
    );
    if (hit) {
      setFound((f) => [...f, hit.id]);
      setScores((s) => ({ ...s, [activePlayer]: (s[activePlayer] || 0) + 1 }));
      setHint('');
    } else {
      setTurnIdx((i) => (i + 1) % players.length);
    }
  };

  const showHint = () => {
    const next = DIFFERENCES.find((d) => !found.includes(d.id));
    if (next) setHint(`Hint: Look near (${next.x}%, ${next.y}%) — ${next.label}`);
  };

  return (
    <GameShell title="Spot the Difference" subtitle={allFound ? 'All 5 differences found!' : `Tap differences on Image B · Turn: ${activePlayer}`} progress={`${found.length} / 5 found`}>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
          <span>{hint || 'Compare Image A and Image B'}</span>
          <button type="button" className="btn" onClick={showHint} disabled={allFound}>
            <Lightbulb size={16} />
            <span>Hint</span>
          </button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
          <svg viewBox="0 0 100 100" style={{ width: '100%', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-sm)', backgroundColor: '#EEF1EC' }}>
            <circle cx="20" cy="20" r="8" fill="#EAB308" />
            <rect x="35" y="45" width="30" height="35" fill="#777D76" />
            <rect x="48" y="65" width="8" height="15" fill="#344B3D" />
            <circle cx="18" cy="60" r="10" fill="#344B3D" />
          </svg>

          <svg viewBox="0 0 100 100" onClick={handleTap} style={{ width: '100%', border: '1px solid var(--border-subtle)', borderRadius: 'var(--radius-sm)', backgroundColor: '#EEF1EC', cursor: 'pointer' }}>
            <circle cx="20" cy="20" r="10" fill="#EAB308" stroke="#344B3D" strokeDasharray="2 2" />
            <ellipse cx="75" cy="22" rx="10" ry="5" fill="#FFFFFF" />
            <rect x="35" y="45" width="30" height="35" fill="#777D76" />
            <rect x="38" y="52" width="6" height="6" fill="#FFFFFF" />
            <rect x="48" y="65" width="8" height="15" fill="#344B3D" />
            <circle cx="52" cy="74" r="1.5" fill="#FFFFFF" />
            <circle cx="22" cy="60" r="10" fill="#344B3D" />
            {DIFFERENCES.filter((d) => found.includes(d.id)).map((d) => (
              <circle key={d.id} cx={d.x} cy={d.y} r="7" fill="none" stroke="#16A34A" strokeWidth="2" />
            ))}
          </svg>
        </div>
      </div>
    </GameShell>
  );
}
