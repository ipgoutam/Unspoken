import { Link, useLocation } from 'react-router-dom';
import { Compass, Gamepad2, Home, Moon, Settings, Sun, Users } from 'lucide-react';
import { useTheme } from '../../app/providers/ThemeProvider';

export function Navbar() {
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();

  const navItems = [
    { to: '/', label: 'Home', icon: Home },
    { to: '/library', label: 'Games', icon: Gamepad2 },
    { to: '/lobby', label: 'Online Room', icon: Users },
    { to: '/settings', label: 'Settings', icon: Settings },
  ];

  return (
    <header style={{ borderBottom: '1px solid var(--border-subtle)', backgroundColor: 'var(--bg-surface)' }}>
      <div
        className="container"
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          height: '64px',
          gap: '16px',
        }}
      >
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '10px', fontWeight: 600, fontSize: '1.1rem' }}>
          <Compass size={22} strokeWidth={1.8} />
          <span>Unspoken</span>
        </Link>

        <nav aria-label="Main navigation" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          {navItems.map(({ to, label, icon: Icon }) => {
            const active = location.pathname === to;
            return (
              <Link
                key={to}
                to={to}
                className="btn"
                style={{
                  padding: '8px 12px',
                  borderColor: active ? 'var(--action-primary)' : 'transparent',
                  backgroundColor: active ? 'var(--bg-selected)' : 'transparent',
                }}
              >
                <Icon size={17} strokeWidth={1.8} aria-hidden="true" />
                <span>{label}</span>
              </Link>
            );
          })}

          <button
            type="button"
            className="btn"
            onClick={toggleTheme}
            aria-label={theme === 'light' ? 'Switch to dark theme' : 'Switch to light theme'}
            style={{ padding: '8px 10px' }}
          >
            {theme === 'light' ? <Moon size={18} strokeWidth={1.8} /> : <Sun size={18} strokeWidth={1.8} />}
          </button>
        </nav>
      </div>
    </header>
  );
}
