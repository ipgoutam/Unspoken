import { useEffect, useRef, useState } from 'react';
import { Eraser, Eye, EyeOff, Send } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const WORDS = ['Lighthouse', 'Bicycle', 'Campfire', 'Telescope', 'Waterfall', 'Backpack', 'Guitar', 'Submarine'];

export function DrawAndGuessGame({ players }) {
  const canvasRef = useRef(null);
  const [drawing, setDrawing] = useState(false);
  const [round, setRound] = useState(0);
  const [showWord, setShowWord] = useState(false);
  const [guess, setGuess] = useState('');
  const [timeLeft, setTimeLeft] = useState(60);
  const [scores, setScores] = useState(() => Object.fromEntries(players.map((p) => [p, 0])));

  const drawer = players[round % players.length];
  const secretWord = WORDS[round % WORDS.length];

  useEffect(() => {
    if (timeLeft <= 0) return;
    const id = setInterval(() => setTimeLeft((t) => Math.max(0, t - 1)), 1000);
    return () => clearInterval(id);
  }, [timeLeft, round]);

  const startDraw = (e) => {
    const ctx = canvasRef.current?.getContext('2d');
    if (!ctx) return;
    const rect = canvasRef.current.getBoundingClientRect();
    ctx.beginPath();
    ctx.moveTo(e.clientX - rect.left, e.clientY - rect.top);
    setDrawing(true);
  };

  const moveDraw = (e) => {
    if (!drawing) return;
    const ctx = canvasRef.current?.getContext('2d');
    if (!ctx) return;
    const rect = canvasRef.current.getBoundingClientRect();
    ctx.lineWidth = 3;
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#344B3D';
    ctx.lineTo(e.clientX - rect.left, e.clientY - rect.top);
    ctx.stroke();
  };

  const clearCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.getContext('2d').clearRect(0, 0, canvas.width, canvas.height);
  };

  const submitGuess = (e) => {
    e.preventDefault();
    if (guess.trim().toLowerCase() === secretWord.toLowerCase()) {
      setScores((prev) => ({ ...prev, [drawer]: (prev[drawer] || 0) + 1 }));
      setGuess('');
      clearCanvas();
      setShowWord(false);
      setTimeLeft(60);
      setRound((r) => r + 1);
    }
  };

  return (
    <GameShell
      title="Draw & Guess"
      subtitle={`Drawer: ${drawer} · ${timeLeft}s remaining`}
      progress={`Round ${round + 1}`}
    >
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
          <button type="button" className="btn" onClick={() => setShowWord((s) => !s)}>
            {showWord ? <EyeOff size={16} /> : <Eye size={16} />}
            <span>{showWord ? secretWord : 'Peek Secret Word (Drawer Only)'}</span>
          </button>
          <button type="button" className="btn" onClick={clearCanvas}>
            <Eraser size={16} />
            <span>Clear</span>
          </button>
        </div>

        <canvas
          ref={canvasRef}
          width={640}
          height={320}
          onMouseDown={startDraw}
          onMouseMove={moveDraw}
          onMouseUp={() => setDrawing(false)}
          onMouseLeave={() => setDrawing(false)}
          style={{
            width: '100%',
            height: '280px',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: '#FFFFFF',
            cursor: 'crosshair',
            marginBottom: '14px',
          }}
        />

        <form onSubmit={submitGuess} style={{ display: 'flex', gap: '8px' }}>
          <input
            className="input"
            placeholder="Type your guess..."
            value={guess}
            onChange={(e) => setGuess(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">
            <Send size={16} />
            <span>Guess</span>
          </button>
        </form>
      </div>
    </GameShell>
  );
}
