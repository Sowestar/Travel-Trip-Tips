/**
 * 🧪 SocialFollowLinks Component Tests
 * 
 * Unit tests for the SocialFollowLinks component
 * Verifies correct rendering, URLs, and accessibility
 */

import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '../i18n';
import SocialFollowLinks from './SocialFollowLinks';
import { SOCIAL_LINKS } from '../config/socialLinks';
import { ThemeProvider } from '../contexts/ThemeContext';

// Mock analytics
jest.mock('../utils/analytics', () => ({
  trackSocialFollowClick: jest.fn(),
}));

// Mock useTheme hook
jest.mock('../hooks/useTheme', () => ({
  __esModule: true,
  default: () => ({ theme: 'light' }),
}));

const renderWithProviders = (component) => {
  return render(
    <I18nextProvider i18n={i18n}>
      <ThemeProvider>
        {component}
      </ThemeProvider>
    </I18nextProvider>
  );
};

describe('SocialFollowLinks Component', () => {
  // Test 1: Renders all 5 social links
  test('renders all 5 social media links', () => {
    renderWithProviders(<SocialFollowLinks variant="footer" />);
    
    SOCIAL_LINKS.forEach(link => {
      const linkElement = screen.getByTestId(`social-link-footer-${link.id}`);
      expect(linkElement).toBeInTheDocument();
    });
  });

  // Test 2: All links have correct URLs (EXACT match)
  test('all links have exact correct URLs', () => {
    renderWithProviders(<SocialFollowLinks variant="footer" />);
    
    const expectedUrls = {
      whatsapp: 'https://chat.whatsapp.com/GY69REWdhDJEmIAw3UoXjf?mode=gi_t',
      telegram: 'https://t.me/TravelTripNTips',
      facebook: 'https://www.facebook.com/profile.php?viewas=100000686899395&id=61585107917653',
      instagram: 'https://www.instagram.com/traveltripntips?igsh=MThuN3E0OHgzMHU1bw%3D%3D&utm_source=qr',
      x: 'https://x.com/TravelTrip_Tips'
    };

    Object.entries(expectedUrls).forEach(([platform, expectedUrl]) => {
      const link = screen.getByTestId(`social-link-footer-${platform}`);
      expect(link).toHaveAttribute('href', expectedUrl);
    });
  });

  // Test 3: Links open in new tab with security attributes
  test('links have target="_blank" and rel="noopener noreferrer"', () => {
    renderWithProviders(<SocialFollowLinks variant="footer" />);
    
    SOCIAL_LINKS.forEach(link => {
      const linkElement = screen.getByTestId(`social-link-footer-${link.id}`);
      expect(linkElement).toHaveAttribute('target', '_blank');
      expect(linkElement).toHaveAttribute('rel', 'noopener noreferrer');
    });
  });

  // Test 4: Links have aria-labels for accessibility
  test('links have aria-labels', () => {
    renderWithProviders(<SocialFollowLinks variant="footer" />);
    
    SOCIAL_LINKS.forEach(link => {
      const linkElement = screen.getByTestId(`social-link-footer-${link.id}`);
      expect(linkElement).toHaveAttribute('aria-label');
    });
  });

  // Test 5: Variant "footer" renders correctly
  test('footer variant renders title and compact icons', () => {
    renderWithProviders(<SocialFollowLinks variant="footer" />);
    
    // Should have "Follow TTT" text (or translation)
    expect(screen.getByText(/follow ttt|suivre ttt/i)).toBeInTheDocument();
    
    // All 5 links should be present
    expect(screen.getAllByRole('link')).toHaveLength(5);
  });

  // Test 6: Variant "menu" renders with labels
  test('menu variant renders with labels', () => {
    renderWithProviders(<SocialFollowLinks variant="menu" showLabels={true} />);
    
    // Should show platform names
    SOCIAL_LINKS.forEach(link => {
      expect(screen.getByText(link.name)).toBeInTheDocument();
    });
  });

  // Test 7: Variant "card" renders with description
  test('card variant renders with title and description', () => {
    renderWithProviders(<SocialFollowLinks variant="card" />);
    
    // Should have title
    expect(screen.getByRole('heading', { level: 3 })).toBeInTheDocument();
    
    // Should have 5 buttons/links
    expect(screen.getAllByRole('link')).toHaveLength(5);
  });

  // Test 8: Click triggers analytics tracking
  test('clicking a link calls trackSocialFollowClick', () => {
    const { trackSocialFollowClick } = require('../utils/analytics');
    
    renderWithProviders(<SocialFollowLinks variant="footer" />);
    
    const whatsappLink = screen.getByTestId('social-link-footer-whatsapp');
    fireEvent.click(whatsappLink);
    
    expect(trackSocialFollowClick).toHaveBeenCalledWith(
      'whatsapp',
      'footer',
      expect.any(String) // locale
    );
  });

  // Test 9: showLabels=false hides text labels
  test('showLabels=false hides text labels', () => {
    renderWithProviders(<SocialFollowLinks variant="menu" showLabels={false} />);
    
    // Platform names should not be visible (only icons)
    SOCIAL_LINKS.forEach(link => {
      expect(screen.queryByText(link.name)).not.toBeInTheDocument();
    });
  });
});

// Snapshot tests (optional)
describe('SocialFollowLinks Snapshots', () => {
  test('footer variant snapshot', () => {
    const { container } = renderWithProviders(<SocialFollowLinks variant="footer" />);
    expect(container).toMatchSnapshot();
  });

  test('menu variant snapshot', () => {
    const { container } = renderWithProviders(<SocialFollowLinks variant="menu" />);
    expect(container).toMatchSnapshot();
  });

  test('card variant snapshot', () => {
    const { container } = renderWithProviders(<SocialFollowLinks variant="card" />);
    expect(container).toMatchSnapshot();
  });
});
