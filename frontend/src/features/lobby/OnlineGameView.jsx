import { useState } from 'react';
import { Dices, Send, SkipForward } from 'lucide-react';
import { ScoreBoard } from '../../games/shared/ScoreBoard';

export function OnlineGameView({ room, gameState, onAction, onLeave, error }) {
  const [input, setInput] = useState('');
  const [wildColor, setWildColor] = useState('Red');
  const myId = room.player_id;
  const gameId = gameState.game_id;
  const isMyTurn = gameState.active_player_id === myId;

  const send = (payload) => {
    onAction(payload);
    setInput('');
  };

  if (gameState.finished) {
    return (
      <div className="card">
        <h2>Game Finished</h2>
        {gameState.scores && <ScoreBoard players={gameState.players || []} scores={gameState.scores} />}
        {gameState.winner && (
          <p style={{ fontWeight: 600 }}>
            Winner: {(gameState.players || []).find((p) => p.id === gameState.winner)?.name || gameState.winner}
          </p>
        )}
        <button type="button" className="btn btn-primary" onClick={onLeave}>
          Return to Lobby
        </button>
      </div>
    );
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
          ONLINE · ROOM {room.code} · {gameId.toUpperCase()}
        </span>
        <button type="button" className="btn" onClick={onLeave}>
          Leave Game
        </button>
      </div>

      {error && <p style={{ color: '#b91c1c', fontSize: '0.9rem' }}>{error}</p>}
      {gameState.scores && <ScoreBoard players={gameState.players || []} scores={gameState.scores} />}

      {gameId === 'uno' ? (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <div>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>TOP CARD ({gameState.active_color})</div>
              <div style={{ fontSize: '1.3rem', fontWeight: 700 }}>
                {gameState.top_card?.color} {gameState.top_card?.value}
              </div>
            </div>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <select className="input" value={wildColor} onChange={(e) => setWildColor(e.target.value)} style={{ width: 'auto' }}>
                {['Red', 'Green', 'Blue', 'Yellow'].map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              {(gameState.my_hand || []).length <= 2 && (
                <button type="button" className="btn btn-primary" onClick={() => send({ type: 'call_uno' })}>
                  Call UNO!
                </button>
              )}
              {gameState.can_challenge_wild4 && (
                <button type="button" className="btn" onClick={() => send({ type: 'challenge_wild4' })}>
                  Challenge Wild +4
                </button>
              )}
              <button type="button" className="btn" disabled={!isMyTurn} onClick={() => send({ type: 'draw_card' })}>
                Draw 1
              </button>
            </div>
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
            {(gameState.my_hand || []).map((c, idx) => (
              <button
                key={idx}
                type="button"
                className="btn btn-primary"
                disabled={!isMyTurn}
                onClick={() => send({ type: 'play_card', card_index: idx, chosen_color: wildColor })}
              >
                {c.color} {c.value}
              </button>
            ))}
          </div>
        </div>
      ) : gameId === 'ludo' ? (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <strong>{isMyTurn ? 'Your turn!' : 'Waiting for active player...'}</strong>
            <button type="button" className="btn btn-primary" disabled={!isMyTurn || gameState.dice_value !== null} onClick={() => send({ type: 'roll_dice' })}>
              <Dices size={16} />
              <span>{gameState.dice_value !== null ? `Rolled ${gameState.dice_value}` : 'Roll Die'}</span>
            </button>
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            {(gameState.tokens?.[myId] || []).map((pos, idx) => (
              <button
                key={idx}
                type="button"
                className="btn"
                disabled={!isMyTurn || !(gameState.legal_tokens || []).includes(idx)}
                onClick={() => send({ type: 'move_token', token_index: idx })}
              >
                Token {idx + 1}: {pos === -1 ? 'Yard' : pos === 57 ? 'Home' : `Sq ${pos}`}
              </button>
            ))}
          </div>
        </div>
      ) : gameId === 'memory-match' ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '10px' }}>
          {(gameState.cards || []).map((c) => (
            <button
              key={c.index}
              type="button"
              className="card"
              disabled={!isMyTurn || c.matched}
              onClick={() => send({ type: 'flip_card', index: c.index })}
              style={{ aspectRatio: '1', textAlign: 'center', opacity: c.matched ? 0.6 : 1 }}
            >
              {c.symbol || '?'}
            </button>
          ))}
        </div>
      ) : gameId === 'rock-paper-scissors' ? (
        <div>
          <p style={{ color: 'var(--text-secondary)' }}>
            Active Match: {(gameState.active_match || []).map((id) => (gameState.players || []).find((p) => p.id === id)?.name || id).join(' vs ')}
          </p>
          <div style={{ display: 'flex', gap: '12px' }}>
            {['rock', 'paper', 'scissors'].map((choice) => (
              <button
                key={choice}
                type="button"
                className="btn"
                style={{ flex: 1, padding: '16px', textTransform: 'capitalize' }}
                disabled={!(gameState.active_match || []).includes(myId)}
                onClick={() => send({ type: 'choose', choice })}
              >
                {choice}
              </button>
            ))}
          </div>
        </div>
      ) : gameState.phase === 'voting' && gameState.anonymous_captions ? (
        <div>
          <h3>Vote for the best caption (cannot vote for your own)</h3>
          <div style={{ display: 'grid', gap: '8px' }}>
            {gameState.anonymous_captions.map((c) => (
              <button key={c.target_id} type="button" className="btn" onClick={() => send({ type: 'submit_vote', target_player_id: c.target_id })}>
                {c.text}
              </button>
            ))}
          </div>
        </div>
      ) : gameState.phase === 'reveal' ? (
        <div>
          <h3>Round Reveal</h3>
          <pre style={{ backgroundColor: 'var(--bg-selected)', padding: '12px', borderRadius: 'var(--radius-sm)' }}>
            {JSON.stringify(gameState.revealed_choices || gameState.predictions || gameState.reactions, null, 2)}
          </pre>
          <button type="button" className="btn btn-primary" onClick={() => send({ type: 'next_round' })}>
            Next Round
          </button>
        </div>
      ) : gameState.current_question?.option_a || gameState.current_prompt?.option_a ? (
        <div style={{ display: 'flex', gap: '12px' }}>
          <button
            type="button"
            className="btn"
            style={{ flex: 1, padding: '18px' }}
            onClick={() => send({ type: gameState.current_question ? 'submit_choice' : 'submit', choice: 'A' })}
          >
            {(gameState.current_question || gameState.current_prompt).option_a}
          </button>
          <button
            type="button"
            className="btn"
            style={{ flex: 1, padding: '18px' }}
            onClick={() => send({ type: gameState.current_question ? 'submit_choice' : 'submit', choice: 'B' })}
          >
            {(gameState.current_question || gameState.current_prompt).option_b}
          </button>
        </div>
      ) : (
        <div>
          <h2 style={{ marginTop: 0 }}>
            {gameState.current_question?.text ||
              gameState.current_prompt?.text ||
              gameState.current_puzzle?.prompt ||
              gameState.secret_word ||
              'Submit your move'}
          </h2>
          <div style={{ display: 'flex', gap: '8px' }}>
            <input
              className="input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your response..."
            />
            {gameId === '20-questions' && (
              <button type="button" className="btn" onClick={() => send({ type: 'skip' })}>
                <SkipForward size={16} />
              </button>
            )}
            <button
              type="button"
              className="btn btn-primary"
              disabled={!input.trim()}
              onClick={() => {
                if (gameState.current_puzzle) send({ type: 'submit_guess', guess: input });
                else if (gameId === '20-questions') send({ type: 'submit_answer', answer: input });
                else send({ type: 'submit', text: input, choice: input, guess: input });
              }}
            >
              <Send size={16} />
              <span>Send</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
