import { useState } from 'react';
import { SkipForward, Send } from 'lucide-react';
import { GameShell } from '../shared/GameShell';

const QUESTIONS = [
  { category: 'Memories', text: 'What is a small childhood memory that still makes you smile?' },
  { category: 'Friendship', text: 'What quality do you appreciate most in a close friend?' },
  { category: 'Dreams & Ambitions', text: 'If you could spend a year learning any skill, what would it be?' },
  { category: 'Personality', text: 'Are you more energized by quiet mornings or late-night conversations?' },
  { category: 'Funny Moments', text: 'What is the funniest misunderstanding you have ever been part of?' },
  { category: 'Hypothetical', text: 'If you could teleport anywhere for one hour today, where would you go?' },
  { category: 'Deep', text: 'What is something you used to worry about that no longer bothers you?' },
  { category: 'Random', text: 'What is an everyday object you think is brilliantly designed?' },
  { category: 'Memories', text: 'What song instantly takes you back to a specific time in your life?' },
  { category: 'Friendship', text: 'What is the best piece of advice a friend has ever given you?' },
];

export function TwentyQuestionsGame({ players }) {
  const [index, setIndex] = useState(0);
  const [answer, setAnswer] = useState('');
  const [answers, setAnswers] = useState([]);

  const finished = index >= QUESTIONS.length;
  const activePlayer = players[index % players.length];
  const currentQuestion = QUESTIONS[index];

  const handleSubmit = (skipped = false) => {
    if (!skipped && !answer.trim()) return;
    setAnswers((prev) => [
      ...prev,
      {
        question: currentQuestion.text,
        player: activePlayer,
        answer: skipped ? 'Skipped' : answer.trim(),
      },
    ]);
    setAnswer('');
    setIndex((i) => i + 1);
  };

  const reset = () => {
    setIndex(0);
    setAnswer('');
    setAnswers([]);
  };

  return (
    <GameShell
      title="20 Questions"
      subtitle="Same Device · Rotating turns · No scoring"
      progress={finished ? 'Complete' : `Question ${index + 1} of ${QUESTIONS.length}`}
      onReset={reset}
    >
      {finished ? (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Session Recap</h2>
          <div style={{ display: 'grid', gap: '12px' }}>
            {answers.map((item, i) => (
              <div key={i} style={{ padding: '12px', borderRadius: 'var(--radius-sm)', backgroundColor: 'var(--bg-selected)' }}>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '4px' }}>
                  {item.player} · {item.question}
                </div>
                <div style={{ fontWeight: 500 }}>{item.answer}</div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="card">
          <p style={{ margin: '0 0 8px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            ACTIVE PLAYER: <strong>{activePlayer}</strong> · {currentQuestion.category}
          </p>
          <h2 style={{ margin: '0 0 20px', fontSize: '1.35rem' }}>{currentQuestion.text}</h2>
          <textarea
            className="input"
            rows={3}
            placeholder={`${activePlayer}, type your answer or discuss aloud...`}
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            style={{ marginBottom: '16px', resize: 'vertical' }}
          />
          <div style={{ display: 'flex', gap: '10px', justifyContent: 'flex-end' }}>
            <button type="button" className="btn" onClick={() => handleSubmit(true)}>
              <SkipForward size={16} />
              <span>Skip</span>
            </button>
            <button type="button" className="btn btn-primary" onClick={() => handleSubmit(false)} disabled={!answer.trim()}>
              <Send size={16} />
              <span>Submit & Next</span>
            </button>
          </div>
        </div>
      )}
    </GameShell>
  );
}
