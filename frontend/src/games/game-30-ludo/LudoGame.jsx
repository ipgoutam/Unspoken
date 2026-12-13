import { useEffect, useState } from 'react';
import { Dices, Flag } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const HOME_GOAL = 57;
const SAFE_SQUARES = new Set([0, 8, 13, 21, 26, 34, 39, 47]);

export function LudoGame({ players }) {
  const [tokens, setTokens] = useState(() => Object.fromEntries(players.map((p) => [p, [-1, -1, -1, -1]])));
  const [turnIdx, setTurnIdx] = useState(0);
  const [dice, setDice] = useState(null);
  const [timeLeft, setTimeLeft] = useState(30);
  const [winner, setWinner] = useState(null);
  const [log, setLog] = useState('Roll the die to begin.');

  const activePlayer = players[turnIdx];

  useEffect(() => {
    if (winner) return;
    const id = setInterval(() => {
      setTimeLeft((t) => {
        if (t <= 1) {
          setDice(null);
          setTurnIdx((i) => (i + 1) % players.length);
          setLog(`${activePlayer} timed out — turn passed.`);
          return 30;
        }
        return t - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [turnIdx, winner, activePlayer, players.length]);

  const legalMoves = (roll) => {
    return tokens[activePlayer]
      .map((pos, idx) => ((pos === -1 && roll === 6) || (pos >= 0 && pos + roll <= HOME_GOAL) ? idx : -1))
      .filter((i) => i !== -1);
  };

  const rollDice = () => {
    if (dice !== null || winner) return;
    const roll = Math.floor(Math.random() * 6) + 1;
    const legal = legalMoves(roll);
    if (legal.length === 0) {
      setLog(`${activePlayer} rolled ${roll} — no legal moves.`);
      setTurnIdx((i) => (i + 1) % players.length);
      setTimeLeft(30);
    } else {
      setDice(roll);
      setLog(`${activePlayer} rolled ${roll}. Choose a token to move.`);
    }
  };

  const moveToken = (tIdx) => {
    if (dice === null || winner) return;
    const pos = tokens[activePlayer][tIdx];
    const nextPos = pos === -1 ? 0 : pos + dice;
    const updated = { ...tokens, [activePlayer]: tokens[activePlayer].map((p, i) => (i === tIdx ? nextPos : p)) };

    let captured = false;
    const offset = turnIdx * Math.floor(52 / players.length);
    const absPos = nextPos <= 50 ? (offset + nextPos) % 52 : null;
    if (absPos !== null && !SAFE_SQUARES.has(absPos)) {
      players.forEach((other, oIdx) => {
        if (other === activePlayer) return;
        const oOffset = oIdx * Math.floor(52 / players.length);
        updated[other] = updated[other].map((opos) => {
          if (opos >= 0 && opos <= 50 && (oOffset + opos) % 52 === absPos) {
            captured = true;
            return -1;
          }
          return opos;
        });
      });
    }

    setTokens(updated);
    if (updated[activePlayer].every((p) => p === HOME_GOAL)) {
      setWinner(activePlayer);
      setDice(null);
      return;
    }

    const extraTurn = dice === 6 || captured;
    setLog(captured ? `${activePlayer} captured an opponent! Extra turn.` : extraTurn ? `${activePlayer} rolled 6! Extra turn.` : `Moved token ${tIdx + 1}.`);
    setDice(null);
    setTimeLeft(30);
    if (!extraTurn) {
      setTurnIdx((i) => (i + 1) % players.length);
    }
  };

  return (
    <GameShell
      title="Ludo"
      subtitle={winner ? `${winner} wins!` : `Turn: ${activePlayer} · ${timeLeft}s timer`}
      progress={winner ? 'Finished' : `Active: ${activePlayer}`}
    >
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
          <p style={{ margin: 0, color: 'var(--text-secondary)' }}>{log}</p>
          <button type="button" className="btn btn-primary" disabled={dice !== null || !!winner} onClick={rollDice}>
            <Dices size={18} />
            <span>{dice !== null ? `Rolled ${dice}` : 'Roll Die'}</span>
          </button>
        </div>

        <div style={{ display: 'grid', gap: '12px' }}>
          {players.map((p) => {
            const isActive = p === activePlayer && !winner;
            const legal = isActive && dice !== null ? legalMoves(dice) : [];
            return (
              <div
                key={p}
                style={{
                  padding: '14px',
                  borderRadius: 'var(--radius-sm)',
                  border: `1px solid ${isActive ? 'var(--action-primary)' : 'var(--border-subtle)'}`,
                  backgroundColor: isActive ? 'var(--bg-selected)' : 'var(--bg-page)',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                  <strong>{p}</strong>
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                    Home: {tokens[p].filter((t) => t === HOME_GOAL).length}/4
                  </span>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '8px' }}>
                  {tokens[p].map((pos, tIdx) => {
                    const canMove = legal.includes(tIdx);
                    return (
                      <button
                        key={tIdx}
                        type="button"
                        className={`btn ${canMove ? 'btn-primary' : ''}`}
                        disabled={!canMove}
                        onClick={() => moveToken(tIdx)}
                        style={{ padding: '10px 8px', fontSize: '0.85rem' }}
                      >
                        <Flag size={14} />
                        <span>{pos === -1 ? 'Yard' : pos === HOME_GOAL ? 'Home' : `Sq ${pos}`}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </GameShell>
  );
}
