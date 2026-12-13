import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './app/providers/AuthProvider';
import { ThemeProvider } from './app/providers/ThemeProvider';
import { Navbar } from './components/navigation/Navbar';
import { HomePage } from './features/game-library/HomePage';
import { LibraryPage } from './features/game-library/LibraryPage';
import { RoomLobbyPage } from './features/lobby/RoomLobbyPage';
import { GameplayPage } from './features/gameplay/GameplayPage';
import { SettingsPage } from './features/settings/SettingsPage';

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Navbar />
          <main>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/library" element={<LibraryPage />} />
              <Route path="/lobby" element={<RoomLobbyPage />} />
              <Route path="/play/:gameId" element={<GameplayPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Routes>
          </main>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
