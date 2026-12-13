import { useState } from 'react';
import { Trophy } from 'lucide-react';
import { GameShell } from '../shared/GameShell';
import { HandoffScreen } from '../shared/HandoffScreen';

const BEATS = { Rock: 'Scissors', Scissors: 'Paper', Paper: 'Rock' };

export function RpsTournamentGame({ players }) {
  const [contenders, setContenders] = useState(players);
  const [nextRound, setNextRound] = useState([]);
  const [matchIdx, setMatchIdx] = useState(0);
  const [choices, setChoices] = useState({});
  const [handoff, setHandoff] = useState(true);
  const [champion, setChampion] = useState(null);
  const [status, setStatus] = useState('');

  const p1 = contenders[matchIdx * 2];
  const p2 = contenders[matchIdx * 2 + 1];
  const activeChooser = !choices[p1] ? p1 : p2;

  const choose = (opt) => {
    const updated = { ...choices, [activeChooser]: opt };
    if (!p2) return;
    if (updated[p1] && updated[p2]) {
      if (updated[p1] === updated[p2]) {
        setStatus(`Tie (${updated[p1]} vs ${updated[p2]})! Replay match.`);
        setChoices({});
        setHandoff(true);
      } else {
        const winner = BEATS[updated[p1]] === updated[p2] ? p1 : p2;
        setStatus(`${winner} wins (${updated[p1]} vs ${updated[p2]})!`);
        const winners = [...nextRound, winner];
        const nextMatch = matchIdx + 1;
        let nextContenders = contenders;
        let finalWinners = winners;

        if (nextMatch * 2 === contenders.length - 1) {
          finalWinners = [...winners, contenders[contenders.length - 1]];
        }
        if (nextMatch * 2 >= contenders.length - 1) {
          if (finalWinners.length === 1) {
            setChampion(finalWinners[0]);
            return;
          }
          setContenders(finalWinners);
          setNextRound([]);
          setMatchIdx(0);
        } else {
          setNextRound(finalWinners);
          setMatchIdx(nextMatch);
        }
        setChoices({});
        setHandoff(true);
      }
    } else {
      setChoices(updated);
      setHandoff(true);
    }
  };

  return (
    <GameShell title="Rock Paper Scissors Tournament" subtitle={champion ? `Champion: ${champion}` : `${p1} vs ${p2 || 'BYE'}`} progress={champion ? 'Complete' : 'Knockout'}>
      {champion ? (
        <div className="card" style={{ textAlign: 'center', padding: '36px' }}>
          <Trophy size={36} style={{ marginBottom: '12px' }} />
          <h2>{champion} is the Tournament Champion!</h2>
        </div>
      ) : handoff ? (
        <div>
          {status && <p style={{ marginBottom: '12px', color: 'var(--text-secondary)' }}>{status}</p>}
          <HandoffScreen playerName={activeChooser} prompt="Select Rock, Paper, or Scissors secretly." onReady={() => setHandoff(false)} />
        </div>
      ) : (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>{activeChooser}, make your choice:</h2>
          <div style={{ display: 'flex', gap: '12px' }}>
            {['Rock', 'Paper', 'Scissors'].map((opt) => (
              <button key={opt} type="button" className="btn" style={{ flex: 1, padding: '20px' }} onClick={() => choose(opt)}>
                {opt}
              </button>
            ))}
          </div>
        </div>
      )}
    </GameShell>
  );
}
