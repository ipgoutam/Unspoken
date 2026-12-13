import { useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Copy, Play, Plus, UserPlus, Users } from 'lucide-react';
import { GAMES_CATALOGUE } from '../../games/registry';
import { apiRequest } from '../../services/api/client';
import { connectRoomSocket } from '../../services/websocket/roomSocket';
import { OnlineGameView } from './OnlineGameView';

export function RoomLobbyPage() {
  const [searchParams] = useSearchParams();
  const [selectedGame, setSelectedGame] = useState(searchParams.get('game') || 'this-or-that');
  const [playerName, setPlayerName] = useState('');
  const [roomCodeInput, setRoomCodeInput] = useState('');
  const [room, setRoom] = useState(null);
  const [gameState, setGameState] = useState(null);
  const [actionInput, setActionInput] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const socketRef = useRef(null);

  useEffect(() => {
    if (!room || !room.player_id) return;
    const ws = connectRoomSocket(room.code, room.player_id, {
      onMessage: (msg) => {
        if (msg.type === 'game.state.updated') {
          setGameState(msg.payload);
        } else if (msg.type === 'player.joined' || msg.type === 'player.left') {
          apiRequest(`/rooms/${room.code}`).then((updated) => {
            setRoom((prev) => (prev ? { ...updated, player_id: prev.player_id } : prev));
          }).catch(() => {});
        } else if (msg.type === 'error') {
          setError(msg.payload?.message || 'Action error');
        }
      },
    });
    socketRef.current = ws;
    return () => ws.close();
  }, [room?.code, room?.player_id]);

  const handleCreateRoom = async (e) => {
    e.preventDefault();
    if (!playerName.trim()) return setError('Please enter your name');
    setError('');
    setLoading(true);
    try {
      const data = await apiRequest('/rooms', {
        method: 'POST',
        body: JSON.stringify({ game_id: selectedGame, host_name: playerName.trim() }),
      });
      setRoom(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleJoinRoom = async (e) => {
    e.preventDefault();
    if (!playerName.trim() || !roomCodeInput.trim()) return setError('Enter your name and room code');
    setError('');
    setLoading(true);
    try {
      const data = await apiRequest(`/rooms/${roomCodeInput.trim().toUpperCase()}/join`, {
        method: 'POST',
        body: JSON.stringify({ player_name: playerName.trim() }),
      });
      setRoom(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const sendGameAction = (payload) => {
    setError('');
    socketRef.current?.send('game.action', payload);
    setActionInput('');
  };

  if (room && gameState) {
    return (
      <div className="container" style={{ padding: '36px 20px', maxWidth: '720px' }}>
        <OnlineGameView
          room={room}
          gameState={gameState}
          onAction={sendGameAction}
          onLeave={() => { setGameState(null); setRoom(null); }}
          error={error}
        />
      </div>
    );
  }

  if (room) {
    const isHost = room.player_id === room.host_player_id;
    return (
      <div className="container" style={{ padding: '36px 20px', maxWidth: '680px' }}>
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <div>
              <p style={{ margin: '0 0 4px', color: 'var(--text-secondary)', fontSize: '0.85rem' }}>ONLINE ROOM LOBBY</p>
              <h1 style={{ margin: 0, fontSize: '1.6rem' }}>Room {room.code}</h1>
            </div>
            <button
              type="button"
              className="btn"
              onClick={() => navigator.clipboard?.writeText(room.code)}
            >
              <Copy size={16} />
              <span>Copy Code</span>
            </button>
          </div>

          {error && (
            <div style={{ marginBottom: '12px', color: '#b91c1c', fontSize: '0.9rem' }}>{error}</div>
          )}

          <h2 style={{ fontSize: '1rem', margin: '0 0 12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Users size={18} />
            <span>Players ({room.players.length})</span>
          </h2>
          <ul style={{ listStyle: 'none', padding: 0, margin: '0 0 24px', display: 'grid', gap: '8px' }}>
            {room.players.map((p) => (
              <li
                key={p.id}
                style={{
                  padding: '10px 14px',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--bg-selected)',
                  display: 'flex',
                  justifyContent: 'space-between',
                }}
              >
                <span>{p.name}</span>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  {p.id === room.host_player_id ? 'Host' : p.is_ready ? 'Ready' : 'Connected'}
                </span>
              </li>
            ))}
          </ul>

          <div style={{ display: 'flex', gap: '12px' }}>
            {isHost && (
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => socketRef.current?.send('game.start')}
              >
                <Play size={16} />
                <span>Start Online Game</span>
              </button>
            )}
            <button type="button" className="btn" onClick={() => setRoom(null)}>
              Leave Room
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container" style={{ padding: '36px 20px', maxWidth: '760px' }}>
      <h1 style={{ margin: '0 0 8px', fontSize: '1.75rem' }}>Online Room</h1>
      <p style={{ margin: '0 0 24px', color: 'var(--text-secondary)' }}>
        Create a private room or join an existing one with a 6-character code.
      </p>

      {error && (
        <div className="card" style={{ marginBottom: '20px', borderColor: '#b91c1c', color: '#b91c1c', padding: '12px 16px' }}>
          {error}
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '20px' }}>
        <form className="card" onSubmit={handleCreateRoom}>
          <h2 style={{ fontSize: '1.15rem', margin: '0 0 16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Plus size={18} />
            <span>Create Room</span>
          </h2>
          <label style={{ display: 'block', marginBottom: '12px' }}>
            <span style={{ display: 'block', fontSize: '0.88rem', marginBottom: '6px' }}>Your Name</span>
            <input className="input" value={playerName} onChange={(e) => setPlayerName(e.target.value)} placeholder="e.g. Alex" />
          </label>
          <label style={{ display: 'block', marginBottom: '16px' }}>
            <span style={{ display: 'block', fontSize: '0.88rem', marginBottom: '6px' }}>Select Game</span>
            <select className="input" value={selectedGame} onChange={(e) => setSelectedGame(e.target.value)}>
              {GAMES_CATALOGUE.map((g) => (
                <option key={g.id} value={g.id}>
                  #{String(g.number).padStart(2, '0')} {g.title}
                </option>
              ))}
            </select>
          </label>
          <button type="submit" className="btn btn-primary" disabled={loading} style={{ width: '100%' }}>
            Create Private Room
          </button>
        </form>

        <form className="card" onSubmit={handleJoinRoom}>
          <h2 style={{ fontSize: '1.15rem', margin: '0 0 16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <UserPlus size={18} />
            <span>Join Room</span>
          </h2>
          <label style={{ display: 'block', marginBottom: '12px' }}>
            <span style={{ display: 'block', fontSize: '0.88rem', marginBottom: '6px' }}>Your Name</span>
            <input className="input" value={playerName} onChange={(e) => setPlayerName(e.target.value)} placeholder="e.g. Sam" />
          </label>
          <label style={{ display: 'block', marginBottom: '16px' }}>
            <span style={{ display: 'block', fontSize: '0.88rem', marginBottom: '6px' }}>Room Code</span>
            <input
              className="input"
              value={roomCodeInput}
              onChange={(e) => setRoomCodeInput(e.target.value.toUpperCase())}
              placeholder="e.g. AB12CD"
              maxLength={6}
            />
          </label>
          <button type="submit" className="btn btn-primary" disabled={loading} style={{ width: '100%' }}>
            Join Room
          </button>
        </form>
      </div>
    </div>
  );
}
