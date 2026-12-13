import { useState } from 'react';
import { LogOut, Moon, Sun, User, Volume2, VolumeX } from 'lucide-react';
import { useTheme } from '../../app/providers/ThemeProvider';
import { useAuth } from '../../app/providers/AuthProvider';

const AVATARS = ['leaf', 'sun', 'moon', 'compass', 'feather', 'anchor'];

export function SettingsPage() {
  const { theme, toggleTheme } = useTheme();
  const { user, login, register, logout, updateProfile } = useAuth();
  const [mode, setMode] = useState('login');
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [soundEnabled, setSoundEnabled] = useState(() => localStorage.getItem('unspoken-sound') !== 'false');
  const [error, setError] = useState('');

  const handleAuth = async (e) => {
    e.preventDefault();
    setError('');
    try {
      if (mode === 'login') {
        await login(username, password);
      } else {
        await register(username, email, password, username);
      }
      setPassword('');
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleSound = () => {
    const next = !soundEnabled;
    setSoundEnabled(next);
    localStorage.setItem('unspoken-sound', String(next));
    if (user) updateProfile({ sound_enabled: next }).catch(() => {});
  };

  return (
    <div className="container" style={{ padding: '36px 20px', maxWidth: '640px', display: 'grid', gap: '20px' }}>
      <div>
        <h1 style={{ margin: '0 0 8px', fontSize: '1.75rem' }}>Profile & Settings</h1>
        <p style={{ margin: 0, color: 'var(--text-secondary)' }}>
          Manage your Unspoken account, avatar, theme, and sound preferences.
        </p>
      </div>

      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ margin: '0 0 4px', fontSize: '1.05rem' }}>Theme</h2>
          <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
            Currently using {theme === 'light' ? 'Light' : 'Dark'} mode
          </p>
        </div>
        <button type="button" className="btn btn-primary" onClick={toggleTheme}>
          {theme === 'light' ? <Moon size={16} /> : <Sun size={16} />}
          <span>Switch to {theme === 'light' ? 'Dark' : 'Light'}</span>
        </button>
      </div>

      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h2 style={{ margin: '0 0 4px', fontSize: '1.05rem' }}>Sound Effects</h2>
          <p style={{ margin: 0, fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
            Audio cues for turns, timers, and reaction challenges
          </p>
        </div>
        <button type="button" className="btn" onClick={toggleSound}>
          {soundEnabled ? <Volume2 size={16} /> : <VolumeX size={16} />}
          <span>{soundEnabled ? 'Enabled' : 'Muted'}</span>
        </button>
      </div>

      {user ? (
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <User size={20} />
              <div>
                <h2 style={{ margin: 0, fontSize: '1.1rem' }}>{user.display_name}</h2>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>@{user.username}</span>
              </div>
            </div>
            <button type="button" className="btn" onClick={logout}>
              <LogOut size={16} />
              <span>Sign Out</span>
            </button>
          </div>

          <p style={{ margin: '0 0 8px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>Select Avatar</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
            {AVATARS.map((av) => (
              <button
                key={av}
                type="button"
                className={`btn ${user.avatar_id === av ? 'btn-primary' : ''}`}
                onClick={() => updateProfile({ avatar_id: av })}
              >
                {av}
              </button>
            ))}
          </div>
        </div>
      ) : (
        <form className="card" onSubmit={handleAuth}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <h2 style={{ margin: 0, fontSize: '1.1rem' }}>{mode === 'login' ? 'Sign In' : 'Create Account'}</h2>
            <button type="button" className="btn" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
              {mode === 'login' ? 'Need an account?' : 'Have an account?'}
            </button>
          </div>
          {error && <p style={{ color: '#b91c1c', fontSize: '0.9rem' }}>{error}</p>}
          <div style={{ display: 'grid', gap: '12px', marginBottom: '16px' }}>
            <input className="input" placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} required />
            {mode === 'register' && (
              <input className="input" type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            )}
            <input className="input" type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </div>
          <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>
            {mode === 'login' ? 'Sign In' : 'Create Account'}
          </button>
        </form>
      )}
    </div>
  );
}
