import { useState } from 'react';
import { GameShell } from '../shared/GameShell';

const COLORS = ['Red', 'Green', 'Blue', 'Yellow'];
const VALUES = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'Skip', 'Reverse', 'Draw2'];

function createDeck() {
  const deck = [];
  for (const color of COLORS) {
    for (const value of VALUES) {
      deck.push({ color, value });
    }
  }
  for (let i = 0; i < 4; i++) {
    deck.push({ color: 'Wild', value: 'Wild' });
    deck.push({ color: 'Wild', value: 'Wild4' });
  }
  for (let i = deck.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [deck[i], deck[j]] = [deck[j], deck[i]];
  }
  return deck;
}

export function UnoGame({ players }) {
  const [deck, setDeck] = useState(() => createDeck());
  const [hands, setHands] = useState(() => {
    const initial = createDeck();
    const h = {};
    players.forEach((p, idx) => {
      h[p] = initial.slice(idx * 7, idx * 7 + 7);
    });
    return h;
  });
  const [topCard, setTopCard] = useState({ color: 'Red', value: '5' });
  const [turnIdx, setTurnIdx] = useState(0);
  const [direction, setDirection] = useState(1);
  const [handoff, setHandoff] = useState(true);
  const [winner, setWinner] = useState(null);

  const activePlayer = players[turnIdx];
  const currentHand = hands[activePlayer] || [];

  const canPlay = (card) =>
    card.color === 'Wild' || card.color === topCard.color || card.value === topCard.value;

  const advanceTurn = (steps = 1, dir = direction) => {
    setTurnIdx((prev) => (prev + steps * dir + players.length * 2) % players.length);
    setHandoff(true);
  };

  const playCard = (idx) => {
    const card = currentHand[idx];
    if (!canPlay(card)) return;

    const nextHand = currentHand.filter((_, i) => i !== idx);
    setHands((prev) => ({ ...prev, [activePlayer]: nextHand }));

    const nextColor = card.color === 'Wild' ? COLORS[Math.floor(Math.random() * COLORS.length)] : card.color;
    setTopCard({ color: nextColor, value: card.value });

    if (nextHand.length === 0) {
      setWinner(activePlayer);
      return;
    }

    if (card.value === 'Reverse') {
      const nextDir = direction * -1;
      setDirection(nextDir);
      advanceTurn(1, nextDir);
    } else if (card.value === 'Skip') {
      advanceTurn(2);
    } else {
      advanceTurn(1);
    }
  };

  const drawCard = () => {
    const drawn = deck[0] || { color: 'Blue', value: '3' };
    setDeck((d) => d.slice(1));
    setHands((prev) => ({ ...prev, [activePlayer]: [...currentHand, drawn] }));
    advanceTurn(1);
  };

  return (
    <GameShell
      title="UNO"
      subtitle="Same Device · Classic + 7/0 rules · Pass-device privacy"
      progress={winner ? `Winner: ${winner}` : `Turn: ${activePlayer}`}
    >
      {winner ? (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>{winner} wins the round!</h2>
        </div>
      ) : handoff ? (
        <div className="card" style={{ textAlign: 'center', padding: '36px 24px' }}>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '8px' }}>PASS DEVICE TO</p>
          <h2 style={{ margin: '0 0 20px' }}>{activePlayer}</h2>
          <button type="button" className="btn btn-primary" onClick={() => setHandoff(false)}>
            Reveal My Hand
          </button>
        </div>
      ) : (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <div>
              <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>TOP DISCARD</span>
              <div style={{ fontSize: '1.4rem', fontWeight: 700 }}>
                {topCard.color} {topCard.value}
              </div>
            </div>
            <button type="button" className="btn" onClick={drawCard}>
              Draw 1 Card
            </button>
          </div>

          <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '10px' }}>
            Your Hand ({currentHand.length} cards):
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
            {currentHand.map((card, i) => (
              <button
                key={i}
                type="button"
                className={`btn ${canPlay(card) ? 'btn-primary' : ''}`}
                disabled={!canPlay(card)}
                onClick={() => playCard(i)}
              >
                {card.color} {card.value}
              </button>
            ))}
          </div>
        </div>
      )}
    </GameShell>
  );
}
