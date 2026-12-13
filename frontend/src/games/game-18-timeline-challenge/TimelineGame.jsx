import { useState } from 'react';
import { ArrowDown, ArrowUp, Check } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const TIMELINES = [
  {
    title: 'History of Communication',
    correct: ['Printing Press (1440)', 'Telegraph (1837)', 'Telephone (1876)', 'World Wide Web (1989)', 'First Smartphone (2007)'],
  },
  {
    title: 'Space Milestones',
    correct: ['Sputnik 1 (1957)', 'Apollo 11 (1969)', 'Voyager 1 (1977)', 'Hubble (1990)', 'James Webb (2021)'],
  },
];

export function TimelineGame({ players }) {
  const [round, setRound] = useState(0);
  const [turnIdx, setTurnIdx] = useState(0);
  const [order, setOrder] = useState(() => [...TIMELINES[0].correct].sort(() => Math.random() - 0.5));
  const [scores, setScores] = useState(() => Object.fromEntries(players.map((p) => [p, 0])));
  const [revealed, setRevealed] = useState(false);

  const finished = round >= TIMELINES.length;
  const timeline = TIMELINES[round];
  const activePlayer = players[turnIdx];

  const moveItem = (idx, dir) => {
    const target = idx + dir;
    if (target < 0 || target >= order.length) return;
    const copy = [...order];
    [copy[idx], copy[target]] = [copy[target], copy[idx]];
    setOrder(copy);
  };

  const submitOrder = () => {
    const pts = order.reduce((acc, item, i) => acc + (item === timeline.correct[i] ? 1 : 0), 0);
    setScores((s) => ({ ...s, [activePlayer]: (s[activePlayer] || 0) + pts }));
    if (turnIdx + 1 >= players.length) {
      setRevealed(true);
    } else {
      setTurnIdx((i) => i + 1);
      setOrder([...timeline.correct].sort(() => Math.random() - 0.5));
    }
  };

  const nextRound = () => {
    const next = round + 1;
    setRound(next);
    setTurnIdx(0);
    setRevealed(false);
    if (next < TIMELINES.length) {
      setOrder([...TIMELINES[next].correct].sort(() => Math.random() - 0.5));
    }
  };

  return (
    <GameShell title="Timeline Challenge" subtitle={finished ? 'Complete' : `${timeline.title} · ${activePlayer}`} progress={`Round ${Math.min(round + 1, TIMELINES.length)} of ${TIMELINES.length}`}>
      {finished ? (
        <div className="card">
          <h2>Final Scores</h2>
          {players.map((p) => (
            <div key={p} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0' }}>
              <span>{p}</span>
              <strong>{scores[p]} pts</strong>
            </div>
          ))}
        </div>
      ) : revealed ? (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Correct Order</h2>
          <ol>{timeline.correct.map((e) => <li key={e} style={{ padding: '4px 0' }}>{e}</li>)}</ol>
          <button type="button" className="btn btn-primary" onClick={nextRound}>Next Round</button>
        </div>
      ) : (
        <div className="card">
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>EARLIEST (TOP) TO LATEST (BOTTOM)</p>
          <div style={{ display: 'grid', gap: '8px', marginBottom: '16px' }}>
            {order.map((ev, idx) => (
              <div key={ev} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', backgroundColor: 'var(--bg-selected)', borderRadius: 'var(--radius-sm)' }}>
                <span>{ev}</span>
                <div style={{ display: 'flex', gap: '4px' }}>
                  <button type="button" className="btn" style={{ padding: '4px 8px' }} onClick={() => moveItem(idx, -1)} aria-label="Move up"><ArrowUp size={14} /></button>
                  <button type="button" className="btn" style={{ padding: '4px 8px' }} onClick={() => moveItem(idx, 1)} aria-label="Move down"><ArrowDown size={14} /></button>
                </div>
              </div>
            ))}
          </div>
          <button type="button" className="btn btn-primary" onClick={submitOrder}>
            <Check size={16} />
            <span>Submit Order for {activePlayer}</span>
          </button>
        </div>
      )}
    </GameShell>
  );
}
