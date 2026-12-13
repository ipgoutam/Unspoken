import { useState } from 'react';
import { GameShell } from '../shared/GameShell';
import { Check, Send, SkipForward, ArrowRight } from 'lucide-react';

export function UniversalGameView({ game, players, mode = 'Same Device' }) {
  const [round, setRound] = useState(0);
  const [turnIdx, setTurnIdx] = useState(0);
  const [input, setInput] = useState('');
  const [submissions, setSubmissions] = useState({});
  const [revealed, setRevealed] = useState(false);
  const [scores, setScores] = useState(() => Object.fromEntries(players.map((p) => [p, 0])));

  const totalRounds = 10;
  const finished = round >= totalRounds;
  const activePlayer = players[turnIdx % players.length];

  const handleTurnSubmit = (skipped = false) => {
    if (!skipped && !input.trim()) return;
    setSubmissions((prev) => ({ ...prev, [`r${round}_${activePlayer}`]: skipped ? 'Skipped' : input.trim() }));
    if (!skipped && game.scoring !== 'none') {
      setScores((prev) => ({ ...prev, [activePlayer]: (prev[activePlayer] || 0) + 1 }));
    }
    setInput('');
    if (round + 1 >= totalRounds) {
      setRound(totalRounds);
    } else {
      setRound((r) => r + 1);
      setTurnIdx((i) => (i + 1) % players.length);
    }
  };

  const handleSimultaneousSubmit = (choice) => {
    const next = { ...submissions, [activePlayer]: choice };
    setSubmissions(next);
    setInput('');
    if (turnIdx + 1 >= players.length) {
      setRevealed(true);
    } else {
      setTurnIdx((i) => i + 1);
    }
  };

  const nextRound = () => {
    setRound((r) => r + 1);
    setTurnIdx(0);
    setSubmissions({});
    setRevealed(false);
  };

  const reset = () => {
    setRound(0);
    setTurnIdx(0);
    setInput('');
    setSubmissions({});
    setRevealed(false);
    setScores(Object.fromEntries(players.map((p) => [p, 0])));
  };

  const isSimultaneous = ['would-you-rather', 'what-would-we-do', 'predict-me', 'rock-paper-scissors'].includes(game.id);

  return (
    <GameShell
      title={game.title}
      subtitle={`${mode} · ${game.category} · ${game.minPlayers}–${game.maxPlayers} players`}
      progress={finished ? 'Complete' : `Round ${round + 1} of ${totalRounds}`}
      onReset={reset}
    >
      {finished ? (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>{game.title} Complete</h2>
          {game.scoring !== 'none' && game.scoring !== 'cooperative' && (
            <div style={{ display: 'grid', gap: '8px', marginBottom: '16px' }}>
              {players.map((p) => (
                <div key={p} style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', backgroundColor: 'var(--bg-selected)', borderRadius: 'var(--radius-sm)' }}>
                  <span>{p}</span>
                  <strong>{scores[p]} pts</strong>
                </div>
              ))}
            </div>
          )}
          <button type="button" className="btn btn-primary" onClick={reset}>
            Play Again
          </button>
        </div>
      ) : isSimultaneous ? (
        revealed ? (
          <div className="card">
            <h2 style={{ marginTop: 0 }}>Round {round + 1} Reveal</h2>
            <div style={{ display: 'grid', gap: '8px', marginBottom: '20px' }}>
              {players.map((p) => (
                <div key={p} style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 14px', backgroundColor: 'var(--bg-selected)', borderRadius: 'var(--radius-sm)' }}>
                  <span>{p}</span>
                  <strong>{submissions[p]}</strong>
                </div>
              ))}
            </div>
            <button type="button" className="btn btn-primary" onClick={nextRound}>
              <span>Next Round</span>
              <ArrowRight size={16} />
            </button>
          </div>
        ) : (
          <div className="card">
            <p style={{ margin: '0 0 8px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
              PASS DEVICE TO: <strong>{activePlayer}</strong>
            </p>
            <h2 style={{ margin: '0 0 16px' }}>{game.description}</h2>
            {game.id === 'rock-paper-scissors' ? (
              <div style={{ display: 'flex', gap: '12px' }}>
                {['Rock', 'Paper', 'Scissors'].map((opt) => (
                  <button key={opt} type="button" className="btn" style={{ flex: 1, padding: '18px' }} onClick={() => handleSimultaneousSubmit(opt)}>
                    <Check size={16} />
                    <span>{opt}</span>
                  </button>
                ))}
              </div>
            ) : (
              <div>
                <input
                  className="input"
                  placeholder={`${activePlayer}, enter your private choice...`}
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  style={{ marginBottom: '12px' }}
                />
                <button type="button" className="btn btn-primary" disabled={!input.trim()} onClick={() => handleSimultaneousSubmit(input.trim())}>
                  <Send size={16} />
                  <span>Lock Choice</span>
                </button>
              </div>
            )}
          </div>
        )
      ) : (
        <div className="card">
          <p style={{ margin: '0 0 8px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            ACTIVE PLAYER: <strong>{activePlayer}</strong>
          </p>
          <h2 style={{ margin: '0 0 16px' }}>{game.description}</h2>
          <input
            className="input"
            placeholder={`${activePlayer}, enter your response or move...`}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            style={{ marginBottom: '16px' }}
          />
          <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
            <button type="button" className="btn" onClick={() => handleTurnSubmit(true)}>
              <SkipForward size={16} />
              <span>Skip</span>
            </button>
            <button type="button" className="btn btn-primary" disabled={!input.trim()} onClick={() => handleTurnSubmit(false)}>
              <Send size={16} />
              <span>Submit & Next</span>
            </button>
          </div>
        </div>
      )}
    </GameShell>
  );
}
