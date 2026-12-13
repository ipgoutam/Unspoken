import { useState } from 'react';
import { ArrowRight, Check } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const PROMPTS = [
  { category: 'Lifestyle', a: 'Early morning', b: 'Late night' },
  { category: 'Travel', a: 'Mountains', b: 'Beach' },
  { category: 'Food', a: 'Sweet breakfast', b: 'Savoury breakfast' },
  { category: 'Entertainment', a: 'Read the book', b: 'Watch the movie' },
  { category: 'Friendship', a: 'Small dinner', b: 'Big party' },
  { category: 'Personality', a: 'Plan every detail', b: 'Go with the flow' },
  { category: 'Food', a: 'Coffee', b: 'Tea' },
  { category: 'Travel', a: 'Window seat', b: 'Aisle seat' },
  { category: 'Lifestyle', a: 'Cook at home', b: 'Order takeout' },
  { category: 'Deep', a: 'Know the future', b: 'Change the past' },
];

export function ThisOrThatGame({ players }) {
  const [round, setRound] = useState(0);
  const [turnIdx, setTurnIdx] = useState(0);
  const [choices, setChoices] = useState({});
  const [revealed, setRevealed] = useState(false);

  const finished = round >= PROMPTS.length;
  const prompt = PROMPTS[round];
  const currentPlayer = players[turnIdx];

  const selectChoice = (opt) => {
    const nextChoices = { ...choices, [currentPlayer]: opt };
    setChoices(nextChoices);
    if (turnIdx + 1 >= players.length) {
      setRevealed(true);
    } else {
      setTurnIdx((i) => i + 1);
    }
  };

  const nextRound = () => {
    setRound((r) => r + 1);
    setTurnIdx(0);
    setChoices({});
    setRevealed(false);
  };

  const reset = () => {
    setRound(0);
    setTurnIdx(0);
    setChoices({});
    setRevealed(false);
  };

  return (
    <GameShell
      title="This or That"
      subtitle="Same Device · Pass-and-play private choices"
      progress={finished ? 'Complete' : `Round ${round + 1} of ${PROMPTS.length}`}
      onReset={reset}
    >
      {finished ? (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>All 10 Rounds Complete</h2>
          <p style={{ color: 'var(--text-secondary)' }}>
            Thanks for playing This or That together.
          </p>
          <button type="button" className="btn btn-primary" onClick={reset}>
            Play Again
          </button>
        </div>
      ) : revealed ? (
        <div className="card">
          <p style={{ margin: '0 0 8px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            REVEAL · {prompt.category}
          </p>
          <h2 style={{ margin: '0 0 16px' }}>
            {prompt.a} vs {prompt.b}
          </h2>
          <div style={{ display: 'grid', gap: '8px', marginBottom: '20px' }}>
            {players.map((p) => (
              <div
                key={p}
                style={{
                  padding: '10px 14px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--bg-selected)',
                  display: 'flex',
                  justifyContent: 'space-between',
                }}
              >
                <span>{p}</span>
                <strong>{choices[p] === 'A' ? prompt.a : prompt.b}</strong>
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
            PASS DEVICE TO: <strong>{currentPlayer}</strong> · {prompt.category}
          </p>
          <h2 style={{ margin: '0 0 20px' }}>Which do you prefer?</h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            <button type="button" className="btn" style={{ padding: '24px 16px', fontSize: '1.05rem' }} onClick={() => selectChoice('A')}>
              <Check size={18} />
              <span>{prompt.a}</span>
            </button>
            <button type="button" className="btn" style={{ padding: '24px 16px', fontSize: '1.05rem' }} onClick={() => selectChoice('B')}>
              <Check size={18} />
              <span>{prompt.b}</span>
            </button>
          </div>
        </div>
      )}
    </GameShell>
  );
}
