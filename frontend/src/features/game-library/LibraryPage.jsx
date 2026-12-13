import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Play, Users } from 'lucide-react';
import { GAME_CATEGORIES, GAMES_CATALOGUE } from '../../games/registry';

export function LibraryPage() {
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [search, setSearch] = useState('');

  const filtered = GAMES_CATALOGUE.filter((g) => {
    const matchesCat = selectedCategory === 'All' || g.category === selectedCategory;
    const matchesSearch =
      g.title.toLowerCase().includes(search.toLowerCase()) ||
      g.description.toLowerCase().includes(search.toLowerCase());
    return matchesCat && matchesSearch;
  });

  return (
    <div className="container" style={{ padding: '36px 20px' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '16px', marginBottom: '24px' }}>
        <div>
          <h1 style={{ margin: '0 0 6px', fontSize: '1.75rem' }}>Game Library</h1>
          <p style={{ margin: 0, color: 'var(--text-secondary)' }}>
            {GAMES_CATALOGUE.length} games across 5 categories
          </p>
        </div>
        <input
          type="search"
          className="input"
          placeholder="Search games..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ maxWidth: '280px' }}
          aria-label="Search games"
        />
      </div>

      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '24px' }}>
        {GAME_CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            className={`btn ${selectedCategory === cat ? 'btn-primary' : ''}`}
            onClick={() => setSelectedCategory(cat)}
            style={{ padding: '6px 14px', fontSize: '0.88rem' }}
          >
            {cat}
          </button>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(290px, 1fr))', gap: '16px' }}>
        {filtered.map((game) => (
          <article key={game.id} className="card" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '16px' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
                  #{String(game.number).padStart(2, '0')} · {game.category}
                </span>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px', fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                  <Users size={14} />
                  {game.minPlayers}–{game.maxPlayers}
                </span>
              </div>
              <h2 style={{ fontSize: '1.1rem', margin: '0 0 8px' }}>{game.title}</h2>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', margin: 0 }}>
                {game.description}
              </p>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '12px', borderTop: '1px solid var(--border-subtle)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                {game.playableNow ? 'Playable Now' : 'Blueprint Ready'}
              </span>
              {game.playableNow ? (
                <Link to={`/play/${game.id}`} className="btn btn-primary" style={{ padding: '7px 14px', fontSize: '0.88rem' }}>
                  <Play size={15} />
                  <span>Play</span>
                </Link>
              ) : (
                <Link to={`/lobby?game=${game.id}`} className="btn" style={{ padding: '7px 14px', fontSize: '0.88rem' }}>
                  <span>Create Room</span>
                </Link>
              )}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
