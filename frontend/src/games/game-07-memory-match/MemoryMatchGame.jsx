import { useState } from 'react';
import { Anchor, Compass, Feather, Flame, Leaf, Moon, Sun, Wind } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const SYMBOLS = [
  { id: 'leaf', Icon: Leaf },
  { id: 'sun', Icon: Sun },
  { id: 'moon', Icon: Moon },
  { id: 'wind', Icon: Wind },
  { id: 'flame', Icon: Flame },
  { id: 'compass', Icon: Compass },
  { id: 'feather', Icon: Feather },
  { id: 'anchor', Icon: Anchor },
];

function createDeck() {
  const cards = [...SYMBOLS, ...SYMBOLS].map((item, idx) => ({
    uid: idx,
    symbolId: item.id,
    Icon: item.Icon,
    matched: false,
  }));
  for (let i = cards.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [cards[i], cards[j]] = [cards[j], cards[i]];
  }
  return cards;
}

export function MemoryMatchGame({ players }) {
  const [cards, setCards] = useState(createDeck);
  const [flipped, setFlipped] = useState([]);
  const [turnIdx, setTurnIdx] = useState(0);
  const [scores, setScores] = useState(() => Object.fromEntries(players.map((p) => [p, 0])));
  const [locked, setLocked] = useState(false);

  const allMatched = cards.every((c) => c.matched);
  const activePlayer = players[turnIdx];

  const handleFlip = (uid) => {
    if (locked || flipped.includes(uid)) return;
    const card = cards.find((c) => c.uid === uid);
    if (!card || card.matched) return;

    const nextFlipped = [...flipped, uid];
    setFlipped(nextFlipped);

    if (nextFlipped.length === 2) {
      const [firstUid, secondUid] = nextFlipped;
      const first = cards.find((c) => c.uid === firstUid);
      const second = cards.find((c) => c.uid === secondUid);

      if (first.symbolId === second.symbolId) {
        setCards((prev) =>
          prev.map((c) => (c.uid === firstUid || c.uid === secondUid ? { ...c, matched: true } : c))
        );
        setScores((prev) => ({ ...prev, [activePlayer]: prev[activePlayer] + 1 }));
        setFlipped([]);
      } else {
        setLocked(true);
        setTimeout(() => {
          setFlipped([]);
          setTurnIdx((i) => (i + 1) % players.length);
          setLocked(false);
        }, 800);
      }
    }
  };

  const reset = () => {
    setCards(createDeck());
    setFlipped([]);
    setTurnIdx(0);
    setScores(Object.fromEntries(players.map((p) => [p, 0])));
    setLocked(false);
  };

  return (
    <GameShell
      title="Memory Match"
      subtitle={allMatched ? 'All pairs collected!' : `Turn: ${activePlayer}`}
      progress={`${cards.filter((c) => c.matched).length / 2} / ${SYMBOLS.length} pairs`}
      onReset={reset}
    >
      <div style={{ display: 'flex', gap: '12px', marginBottom: '16px', flexWrap: 'wrap' }}>
        {players.map((p) => (
          <div
            key={p}
            className="card"
            style={{
              padding: '10px 16px',
              borderColor: p === activePlayer && !allMatched ? 'var(--action-primary)' : 'var(--border-subtle)',
            }}
          >
            <span style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{p}: </span>
            <strong>{scores[p]}</strong>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
        {cards.map((card) => {
          const isRevealed = card.matched || flipped.includes(card.uid);
          const Icon = card.Icon;
          return (
            <button
              key={card.uid}
              type="button"
              className="card"
              onClick={() => handleFlip(card.uid)}
              aria-label={isRevealed ? card.symbolId : 'Hidden card'}
              style={{
                aspectRatio: '1',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: isRevealed ? 'var(--bg-selected)' : 'var(--bg-surface)',
                opacity: card.matched ? 0.65 : 1,
              }}
            >
              {isRevealed ? <Icon size={28} strokeWidth={1.8} /> : <span style={{ color: 'var(--text-secondary)' }}>?</span>}
            </button>
          );
        })}
      </div>
    </GameShell>
  );
}
