import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import { LandingPage } from '@/landing/pages/LandingPage';

function renderLanding() {
  return render(
    <MemoryRouter>
      <LandingPage />
    </MemoryRouter>,
  );
}

describe('Landing Page Architecture & Interactions', () => {
  it('renders all six editorial sections and navigation destinations', () => {
    renderLanding();

    expect(screen.getByTestId('portal-hero')).toBeInTheDocument();
    expect(screen.getByText(/Every enterprise system has a story/i)).toBeInTheDocument();
    expect(screen.getByText('Built for architectural clarity at scale.')).toBeInTheDocument();
    expect(screen.getByText('Trace every dependency before it breaks.')).toBeInTheDocument();
    expect(screen.getByText('Layered from raw metadata to visual intelligence.')).toBeInTheDocument();
    expect(screen.getByText('Make the invisible connections visible.')).toBeInTheDocument();

    const navbar = screen.getByRole('navigation', { name: 'Primary landing navigation' });
    expect(within(navbar).getByRole('link', { name: 'Platform' })).toHaveAttribute('href', '#platform');
    expect(within(navbar).getByRole('link', { name: 'Capabilities' })).toHaveAttribute('href', '#capabilities');
    expect(within(navbar).getByRole('link', { name: 'Architecture' })).toHaveAttribute('href', '#architecture');
    expect(within(navbar).getByRole('link', { name: 'About' })).toHaveAttribute('href', '#about');
    expect(within(navbar).getByRole('link', { name: 'Get Started' })).toHaveAttribute('href', '/register');

    const heroCopy = screen.getByTestId('portal-hero-copy');
    expect(within(heroCopy).getByRole('link', { name: /Explore Platform/i })).toHaveAttribute(
      'href',
      '/app/explorer',
    );
  });

  it('cycles ThrowableDeck cards with keyboard arrows and indicator controls', () => {
    vi.useFakeTimers();
    renderLanding();

    const deck = screen.getByTestId('throwable-deck');
    expect(screen.getByTestId('deck-counter')).toHaveTextContent('01 / 04');

    act(() => {
      fireEvent.keyDown(deck, { key: 'ArrowRight' });
      vi.advanceTimersByTime(200);
    });
    expect(screen.getByTestId('deck-counter')).toHaveTextContent('02 / 04');

    act(() => {
      fireEvent.keyDown(deck, { key: 'ArrowLeft' });
      vi.advanceTimersByTime(200);
    });
    expect(screen.getByTestId('deck-counter')).toHaveTextContent('01 / 04');

    vi.useRealTimers();
  });

  it('updates KnowledgeGraphPreview inspector and traversal filters', () => {
    renderLanding();

    const inspector = screen.getByTestId('graph-node-inspector');
    expect(inspector).toHaveTextContent('ORDER_SERVICE');

    const paymentNode = screen.getByRole('button', {
      name: 'Inspect PAYMENT_MODULE (Service)',
    });
    fireEvent.click(paymentNode);
    expect(inspector).toHaveTextContent('PAYMENT_MODULE');

    const upstreamBtn = screen.getByRole('button', { name: 'Upstream' });
    fireEvent.click(upstreamBtn);
    expect(upstreamBtn).toHaveAttribute('aria-pressed', 'true');
  });

  it('renders finished hero state when prefers-reduced-motion is enabled', () => {
    const originalMatchMedia = window.matchMedia;
    window.matchMedia = (query: string) => ({
      matches: query.includes('prefers-reduced-motion'),
      media: query,
      onchange: null,
      addListener: () => {},
      removeListener: () => {},
      addEventListener: () => {},
      removeEventListener: () => {},
      dispatchEvent: () => false,
    });

    renderLanding();

    expect(screen.queryByTestId('portal-panels')).not.toBeInTheDocument();
    expect(screen.getByTestId('portal-hero-copy')).toHaveStyle({ opacity: '1' });

    window.matchMedia = originalMatchMedia;
  });
});
