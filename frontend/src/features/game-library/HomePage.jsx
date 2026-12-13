import { Link } from 'react-router-dom';
import { ArrowRight, Gamepad2, MonitorSmartphone, Users } from 'lucide-react';

export function HomePage() {
  return (
    <div className="container" style={{ padding: '48px 20px' }}>
      <section style={{ maxWidth: '680px', marginBottom: '48px' }}>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', fontWeight: 500, marginBottom: '12px' }}>
          FRIENDSHIP-FOCUSED MULTIPLAYER GAMES
        </p>
        <h1 style={{ fontSize: '2.5rem', lineHeight: 1.15, margin: '0 0 16px' }}>
          Two players. Different perspectives. A better understanding of each other.
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '1.05rem', marginBottom: '28px' }}>
          30 social, creative, brain, and cooperative games designed for Same Device play or private Online rooms.
        </p>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
          <Link to="/library" className="btn btn-primary">
            <Gamepad2 size={18} />
            <span>Explore Game Library</span>
            <ArrowRight size={16} />
          </Link>
          <Link to="/lobby" className="btn">
            <Users size={18} />
            <span>Join Online Room</span>
          </Link>
        </div>
      </section>

      <section style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '20px' }}>
        <div className="card">
          <MonitorSmartphone size={22} strokeWidth={1.8} style={{ marginBottom: '12px' }} />
          <h2 style={{ fontSize: '1.1rem', margin: '0 0 8px' }}>Same Device</h2>
          <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '0.95rem' }}>
            Pass-and-play privacy screens and shared-board layouts when you are together in person.
          </p>
        </div>
        <div className="card">
          <Users size={22} strokeWidth={1.8} style={{ marginBottom: '12px' }} />
          <h2 style={{ fontSize: '1.1rem', margin: '0 0 8px' }}>Online Rooms</h2>
          <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '0.95rem' }}>
            Create a private 6-character room code and play across devices with server-authoritative state.
          </p>
        </div>
        <div className="card">
          <Gamepad2 size={22} strokeWidth={1.8} style={{ marginBottom: '12px' }} />
          <h2 style={{ fontSize: '1.1rem', margin: '0 0 8px' }}>30 Curated Games</h2>
          <p style={{ color: 'var(--text-secondary)', margin: 0, fontSize: '0.95rem' }}>
            From reflective questions and predictions to cooperative mysteries, UNO, and Ludo.
          </p>
        </div>
      </section>
    </div>
  );
}
