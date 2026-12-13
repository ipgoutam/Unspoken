import { useEffect, useRef, useState } from 'react';
import { Zap } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

export function ReactionRaceGame({ players }) {
  const [round, setRound] = useState(0);
  const [turnIdx, setTurnIdx] = useState(0);
  const [phase, setPhase] = useState('idle');
  const [message, setMessage] = useState('Press Start Round when ready.');
  const [scores, setScores] = useState(() => Object.fromEntries(players.map((p) => [p, 0])));
  const signalTimeRef = useRef(0);
  const timerRef = useRef(null);

  const activePlayer = players[turnIdx];
  const finished = round >= 10;

  useEffect(() => () => clearTimeout(timerRef.current), []);

  const startRound = () => {
    setPhase('waiting');
    setMessage('Wait for the signal... DO NOT tap early!');
    const delay = 1200 + Math.floor(Math.random() * 2500);
    timerRef.current = setTimeout(() => {
      signalTimeRef.current = performance.now();
      setPhase('signal');
      setMessage('NOW! TAP!');
    }, delay);
  };

  const handleTap = () => {
    if (phase === 'waiting') {
      clearTimeout(timerRef.current);
      setScores((s) => ({ ...s, [activePlayer]: (s[activePlayer] || 0) - 1 }));
      setMessage(`${activePlayer} false-started (-1 pt)!`);
      advance();
    } else if (phase === 'signal') {
      const ms = Math.round(performance.now() - signalTimeRef.current);
      const pts = ms < 350 ? 3 : ms < 600 ? 2 : 1;
      setScores((s) => ({ ...s, [activePlayer]: (s[activePlayer] || 0) + pts }));
      setMessage(`${activePlayer} reacted in ${ms}ms (+${pts} pts)!`);
      advance();
    }
  };

  const advance = () => {
    setPhase('idle');
    if (turnIdx + 1 >= players.length) {
      setTurnIdx(0);
      setRound((r) => r + 1);
    } else {
      setTurnIdx((i) => i + 1);
    }
  };

  return (
    <GameShell title="Reaction Race" subtitle={finished ? 'Complete' : `Turn: ${activePlayer}`} progress={`Round ${Math.min(round + 1, 10)} of 10`}>
      {finished ? (
        <div className="card">
          <h2>Final Reaction Scores</h2>
          {players.map((p) => (
            <div key={p} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0' }}>
              <span>{p}</span>
              <strong>{scores[p]} pts</strong>
            </div>
          ))}
        </div>
      ) : (
        <div className="card" style={{ textAlign: 'center', padding: '36px 24px' }}>
          <p style={{ marginBottom: '20px', fontSize: '1.15rem', fontWeight: 500 }}>{message}</p>
          {phase === 'idle' ? (
            <button type="button" className="btn btn-primary" onClick={startRound}>
              Start for {activePlayer}
            </button>
          ) : (
            <button
              type="button"
              className="btn"
              onClick={handleTap}
              style={{
                padding: '32px 48px',
                fontSize: '1.25rem',
                backgroundColor: phase === 'signal' ? 'var(--action-primary)' : 'var(--bg-selected)',
                color: phase === 'signal' ? 'var(--action-primary-text)' : 'var(--text-primary)',
              }}
            >
              <Zap size={22} />
              <span>{phase === 'signal' ? 'TAP NOW!' : 'WAIT...'}</span>
            </button>
          )}
        </div>
      )}
    </GameShell>
  );
}
