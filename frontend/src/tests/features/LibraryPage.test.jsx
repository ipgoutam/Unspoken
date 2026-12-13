import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { LibraryPage } from '../../features/game-library/LibraryPage';

describe('LibraryPage', () => {
  it('renders all 30 games and filters by search', () => {
    render(
      <MemoryRouter>
        <LibraryPage />
      </MemoryRouter>
    );
    expect(screen.getByText('30 games across 5 categories')).toBeInTheDocument();
    expect(screen.getByText('UNO')).toBeInTheDocument();
    expect(screen.getByText('Ludo')).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText('Search games'), { target: { value: 'Memory' } });
    expect(screen.getByText('Memory Match')).toBeInTheDocument();
    expect(screen.queryByText('UNO')).not.toBeInTheDocument();
  });
});
