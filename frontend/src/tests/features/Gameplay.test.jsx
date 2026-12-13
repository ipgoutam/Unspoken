import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { GameplayPage } from '../../features/gameplay/GameplayPage';

describe('GameplayPage', () => {
  it('allows starting UNO in Same Device mode with pass-device privacy screen', () => {
    render(
      <MemoryRouter initialEntries={['/play/uno']}>
        <Routes>
          <Route path="/play/:gameId" element={<GameplayPage />} />
        </Routes>
      </MemoryRouter>
    );

    expect(screen.getByText('UNO')).toBeInTheDocument();
    fireEvent.click(screen.getByText('Start UNO (Same Device)'));
    expect(screen.getByText('PASS DEVICE TO')).toBeInTheDocument();
    expect(screen.getByText('Reveal My Hand')).toBeInTheDocument();
  });
});
