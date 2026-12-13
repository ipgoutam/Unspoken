import { useState } from 'react';
import { RefreshCw, SkipForward } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const ACTIVITIES = [
  'Do your best impression of another player.',
  'Share a funny childhood memory in 30 seconds.',
  'Give everyone in the group a genuine compliment.',
  'Hum a well-known song until someone guesses it.',
  'Name 3 things you are grateful for today.',
  'Tell a 10-second fictional story starting with "Suddenly..."',
  'Act out your favourite animal without making sounds.',
  'Share a hidden talent or quirky habit.',
];

export function SpinWheelGame({ players }) {
  const [spinCount, setSpinCount] = useState(0);
  const [rotation, setRotation] = useState(0);
  const [selected, setSelected] = useState(null);
  const [history, setHistory] = useState([]);

  const maxSpins = 15;
  const finished = spinCount >= maxSpins;
  const activePlayer = players[spinCount % players.length];

  const spin = () => {
    const idx = Math.floor(Math.random() * ACTIVITIES.length);
    setRotation((r) => r + 720 + idx * 45);
    setSelected(ACTIVITIES[idx]);
  };

  const complete = (skipped = false) => {
    setHistory((h) => [...h, { player: activePlayer, activity: selected, skipped }]);
    setSelected(null);
    setSpinCount((c) => c + 1);
  };

  return (
    <GameShell
      title="Spin the Wheel"
      subtitle={`Active: ${activePlayer} · No scoring`}
      progress={finished ? 'Complete' : `Spin ${spinCount + 1} of ${maxSpins}`}
    >
      {finished ? (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Activity Recap</h2>
          {history.map((item, i) => (
            <div key={i} style={{ padding: '8px 0', borderBottom: '1px solid var(--border-subtle)' }}>
              <strong>{item.player}:</strong> {item.activity} {item.skipped ? '(Skipped)' : ''}
            </div>
          ))}
        </div>
      ) : (
        <div className="card" style={{ textAlign: 'center' }}>
          <div
            style={{
              width: '140px',
              height: '140px',
              margin: '0 auto 20px',
              borderRadius: '50%',
              border: '6px solid var(--action-primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transform: `rotate(${rotation}deg)`,
              transition: 'transform 600ms cubic-bezier(0.22, 1, 0.36, 1)',
            }}
          >
            <RefreshCw size={36} />
          </div>

          {selected ? (
            <div>
              <h2 style={{ marginBottom: '16px' }}>{selected}</h2>
              <div style={{ display: 'flex', justifyContent: 'center', gap: '12px' }}>
                <button type="button" className="btn" onClick={() => complete(true)}>
                  <SkipForward size={16} />
                  <span>Skip</span>
                </button>
                <button type="button" className="btn btn-primary" onClick={() => complete(false)}>
                  Done & Next
                </button>
              </div>
            </div>
          ) : (
            <button type="button" className="btn btn-primary" onClick={spin}>
              Spin for {activePlayer}
            </button>
          )}
        </div>
      )}
    </GameShell>
  );
}
