import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { MonitorSmartphone, Play, Plus, Trash2, Users } from 'lucide-react';
import { GAMES_CATALOGUE } from '../../games/registry';
import { TwentyQuestionsGame } from '../../games/game-01-20-questions/TwentyQuestionsGame';
import { ThisOrThatGame } from '../../games/game-02-this-or-that/ThisOrThatGame';
import { MemoryMatchGame } from '../../games/game-07-memory-match/MemoryMatchGame';
import { SpinWheelGame } from '../../games/game-08-spin-the-wheel/SpinWheelGame';
import { DrawAndGuessGame } from '../../games/game-10-draw-and-guess/DrawAndGuessGame';
import { TimelineGame } from '../../games/game-18-timeline-challenge/TimelineGame';
import { SpotDifferenceGame } from '../../games/game-19-spot-the-difference/SpotDifferenceGame';
import { ReactionRaceGame } from '../../games/game-21-reaction-race/ReactionRaceGame';
import { RpsTournamentGame } from '../../games/game-22-rock-paper-scissors/RpsTournamentGame';
import { UnoGame } from '../../games/game-29-uno/UnoGame';
import { LudoGame } from '../../games/game-30-ludo/LudoGame';
import { UniversalGameView } from '../../games/patterns/UniversalGameView';

export function GameplayPage() {
  const { gameId } = useParams();
  const navigate = useNavigate();
  const game = GAMES_CATALOGUE.find((g) => g.id === gameId);
  const [players, setPlayers] = useState(['Player 1', 'Player 2']);
  const [newName, setNewName] = useState('');
  const [started, setStarted] = useState(false);

  if (!game) {
    return (
      <div className="container" style={{ padding: '48px 20px' }}>
        <h1>Game not found</h1>
      </div>
    );
  }

  if (started) {
    if (gameId === '20-questions') return <TwentyQuestionsGame players={players} />;
    if (gameId === 'this-or-that') return <ThisOrThatGame players={players} />;
    if (gameId === 'memory-match') return <MemoryMatchGame players={players} />;
    if (gameId === 'spin-the-wheel') return <SpinWheelGame players={players} />;
    if (gameId === 'draw-and-guess') return <DrawAndGuessGame players={players} />;
    if (gameId === 'timeline-challenge') return <TimelineGame players={players} />;
    if (gameId === 'spot-the-difference') return <SpotDifferenceGame players={players} />;
    if (gameId === 'reaction-race') return <ReactionRaceGame players={players} />;
    if (gameId === 'rock-paper-scissors') return <RpsTournamentGame players={players} />;
    if (gameId === 'uno') return <UnoGame players={players} />;
    if (gameId === 'ludo') return <LudoGame players={players} />;
    return <UniversalGameView game={game} players={players} mode="Same Device" />;
  }

  const addPlayer = () => {
    if (!newName.trim() || players.length >= game.maxPlayers) return;
    setPlayers((prev) => [...prev, newName.trim()]);
    setNewName('');
  };

  return (
    <div className="container" style={{ padding: '36px 20px', maxWidth: '640px' }}>
      <div className="card">
        <p style={{ margin: '0 0 6px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          {game.category.toUpperCase()} · {game.minPlayers}–{game.maxPlayers} PLAYERS
        </p>
        <h1 style={{ margin: '0 0 8px' }}>{game.title}</h1>
        <p style={{ margin: '0 0 24px', color: 'var(--text-secondary)' }}>{game.description}</p>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '24px' }}>
          <div className="card" style={{ padding: '14px', borderColor: 'var(--action-primary)', backgroundColor: 'var(--bg-selected)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 600, marginBottom: '4px' }}>
              <MonitorSmartphone size={18} />
              <span>Same Device</span>
            </div>
            <p style={{ margin: 0, fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
              Add players below and play together on this screen.
            </p>
          </div>
          <button
            type="button"
            className="card"
            style={{ padding: '14px', textAlign: 'left' }}
            onClick={() => navigate(`/lobby?game=${game.id}`)}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 600, marginBottom: '4px' }}>
              <Users size={18} />
              <span>Online Room</span>
            </div>
            <p style={{ margin: 0, fontSize: '0.82rem', color: 'var(--text-secondary)' }}>
              Create a private room code for multiple devices.
            </p>
          </button>
        </div>

        <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
          <input
            className="input"
            placeholder="Add player name..."
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && addPlayer()}
          />
          <button type="button" className="btn" onClick={addPlayer} disabled={players.length >= game.maxPlayers}>
            <Plus size={16} />
            <span>Add</span>
          </button>
        </div>

        <ul style={{ listStyle: 'none', padding: 0, margin: '0 0 24px', display: 'grid', gap: '8px' }}>
          {players.map((p, idx) => (
            <li
              key={idx}
              style={{
                padding: '10px 14px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--bg-selected)',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <span>{p}</span>
              {players.length > game.minPlayers && (
                <button
                  type="button"
                  className="btn"
                  style={{ padding: '4px 8px' }}
                  onClick={() => setPlayers((prev) => prev.filter((_, i) => i !== idx))}
                  aria-label={`Remove ${p}`}
                >
                  <Trash2 size={14} />
                </button>
              )}
            </li>
          ))}
        </ul>

        <button
          type="button"
          className="btn btn-primary"
          style={{ width: '100%' }}
          disabled={players.length < game.minPlayers}
          onClick={() => setStarted(true)}
        >
          <Play size={16} />
          <span>Start {game.title} (Same Device)</span>
        </button>
      </div>
    </div>
  );
}
