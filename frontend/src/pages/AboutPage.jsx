import React, { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Users, Globe, Heart, MapPin, Mail, ArrowLeft } from 'lucide-react';
import SEOHead from '../components/SEOHead';
import { useFeedback } from '../contexts/FeedbackContext';
import { getBlogUrl } from '../components/BlogRedirect';
import SocialFollowLinks from '../components/SocialFollowLinks';

/**
 * AboutPage - Company and editorial mission page
 * Required for AdSense compliance - INDEXABLE
 * Fully multilingual: FR/EN/ES/DE
 * URL-based language: /about, /en/about, /es/about, /de/about
 */
const AboutPage = () => {
  const { t, i18n } = useTranslation();
  const { openFeedbackModal } = useFeedback();
  const location = useLocation();

  // Sync language from URL path (e.g., /en/about, /es/about, /de/about)
  useEffect(() => {
    const SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de'];
    const pathSegments = location.pathname.split('/').filter(Boolean);
    const urlLang = pathSegments[0];
    
    if (SUPPORTED_LANGUAGES.includes(urlLang) && i18n.language !== urlLang) {
      i18n.changeLanguage(urlLang);
    }
  }, [location.pathname, i18n]);

  return (
    <div className="min-h-screen bg-gray-50">
      <SEOHead 
        title={t('about.seo_title', 'About Travel Trip N Tips | Our Mission')}
        description={t('about.seo_description', 'Discover the team behind Travel Trip N Tips, our editorial mission and our commitment to providing the best personalized travel advice.')}
        noindex={false}
      />
      
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-16">
        <div className="max-w-4xl mx-auto px-4">
          <Link to="/" className="inline-flex items-center gap-2 text-blue-100 hover:text-white mb-6 transition-colors">
            <ArrowLeft className="h-4 w-4" />
            {t('about.back_home', 'Back to home')}
          </Link>
          <h1 className="text-4xl md:text-5xl font-bold mb-4">{t('about.title', 'About Travel Trip N Tips')}</h1>
          <p className="text-xl text-blue-100">
            {t('about.subtitle', 'Your intelligent and personalized travel partner')}
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-12">
        
        {/* Mission Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Globe className="h-8 w-8 text-blue-600" />
            <h2 className="text-2xl font-bold text-gray-900">{t('about.mission_title', 'Our Mission')}</h2>
          </div>
          <div className="prose prose-lg max-w-none text-gray-700">
            <p>{t('about.mission_p1', 'Travel Trip N Tips (TTT) was born from a shared passion for travel and a common frustration: spending hours searching for information about destinations, only to find the same generic recommendations as everyone else.')}</p>
            <p>{t('about.mission_p2', 'Our mission is simple: make travel planning more personal, more authentic, and more efficient. We believe that every traveler is unique, and their travel experiences should be too.')}</p>
            <p>{t('about.mission_p3', 'Launched in 2024, TTT combines intelligent technology and human expertise to create travel recommendations that truly match your desires, budget, and travel style.')}</p>
          </div>
        </section>

        {/* What We Offer Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <MapPin className="h-8 w-8 text-green-600" />
            <h2 className="text-2xl font-bold text-gray-900">{t('about.offer_title', 'What We Offer')}</h2>
          </div>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">{t('about.offer_personalized_title', 'Personalized Planning')}</h3>
              <p className="text-gray-600">{t('about.offer_personalized_desc', 'Our tool analyzes your preferences to generate custom itineraries. Culture, gastronomy, nature, shopping, nightlife — we adapt our suggestions to what truly excites you.')}</p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">{t('about.offer_editorial_title', 'Quality Editorial Content')}</h3>
              <p className="text-gray-600">{t('about.offer_editorial_desc', 'Our travel blog offers in-depth articles, detailed destination guides, and practical tips written by travel enthusiasts.')}</p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">{t('about.offer_global_title', 'Global Coverage')}</h3>
              <p className="text-gray-600">{t('about.offer_global_desc', 'From Paris to Tokyo, from New York to Bali, we cover thousands of destinations worldwide to help you explore every corner of the planet.')}</p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">{t('about.offer_insider_title', 'Insider Tips')}</h3>
              <p className="text-gray-600">{t('about.offer_insider_desc', 'Discover secret addresses, local deals, and tips you won\'t find in traditional guides.')}</p>
            </div>
          </div>
        </section>

        {/* Team Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Users className="h-8 w-8 text-purple-600" />
            <h2 className="text-2xl font-bold text-gray-900">{t('about.team_title', 'Our Team')}</h2>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <p className="text-gray-700 mb-4">{t('about.team_p1', 'Travel Trip N Tips is run by a passionate team of travelers, developers, and writers based in France. We have collectively visited over 50 countries and we put this experience at the service of our users.')}</p>
            <p className="text-gray-700 mb-4">{t('about.team_p2', 'Our editorial team is made up of travel journalists, experienced bloggers, and locals who share their intimate knowledge of their regions.')}</p>
            <p className="text-gray-700">{t('about.team_p3', 'Every article published on our blog is verified for accuracy and usefulness, because we know that reliable information can make all the difference in the success of a trip.')}</p>
          </div>
        </section>

        {/* Values Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Heart className="h-8 w-8 text-red-500" />
            <h2 className="text-2xl font-bold text-gray-900">{t('about.values_title', 'Our Values')}</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="text-center p-6 bg-blue-50 rounded-xl">
              <div className="text-3xl mb-3">🎯</div>
              <h3 className="font-semibold mb-2">{t('about.value_authenticity', 'Authenticity')}</h3>
              <p className="text-sm text-gray-600">{t('about.value_authenticity_desc', 'We favor local and authentic experiences over standardized tourist attractions.')}</p>
            </div>
            <div className="text-center p-6 bg-green-50 rounded-xl">
              <div className="text-3xl mb-3">🌱</div>
              <h3 className="font-semibold mb-2">{t('about.value_responsibility', 'Responsibility')}</h3>
              <p className="text-sm text-gray-600">{t('about.value_responsibility_desc', 'We encourage tourism that respects local cultures and the environment.')}</p>
            </div>
            <div className="text-center p-6 bg-purple-50 rounded-xl">
              <div className="text-3xl mb-3">💡</div>
              <h3 className="font-semibold mb-2">{t('about.value_innovation', 'Innovation')}</h3>
              <p className="text-sm text-gray-600">{t('about.value_innovation_desc', 'We use technology to simplify and enrich the planning experience.')}</p>
            </div>
          </div>
        </section>

        {/* Contact CTA - Opens Feedback Modal (NO NAVIGATION) */}
        <section className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white p-8 rounded-2xl text-center mb-12">
          <h2 className="text-2xl font-bold mb-4">{t('about.cta_title', 'Have a question? Partnership inquiry?')}</h2>
          <p className="mb-6 text-blue-100">{t('about.cta_description', 'We would be happy to chat with you. Don\'t hesitate to contact us.')}</p>
          <button 
            onClick={openFeedbackModal}
            className="inline-flex items-center gap-2 bg-white text-blue-600 px-6 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-colors"
            data-testid="about-contact-btn"
          >
            <Mail className="h-5 w-5" />
            {t('about.cta_button', 'Contact us')}
          </button>
        </section>

        {/* Social Follow Links Card */}
        <section className="mb-12" data-testid="about-social-section">
          <SocialFollowLinks variant="card" showLabels={true} />
        </section>

      </main>

      {/* Footer Links */}
      <footer className="bg-white border-t border-gray-200 py-8">
        <div className="max-w-4xl mx-auto px-4 flex flex-wrap justify-center gap-6 text-sm text-gray-600">
          <Link to="/" className="hover:text-blue-600">{t('footer.home', 'Home')}</Link>
          <a href={getBlogUrl()} target="_blank" rel="noopener noreferrer" className="hover:text-blue-600">{t('footer.blog', 'Blog')}</a>
          <button onClick={openFeedbackModal} className="hover:text-blue-600">{t('footer.contact', 'Contact')}</button>
          <Link to="/privacy" className="hover:text-blue-600">{t('footer.privacy', 'Privacy')}</Link>
          <Link to="/terms" className="hover:text-blue-600">{t('footer.terms', 'Terms')}</Link>
        </div>
      </footer>
    </div>
  );
};

export default AboutPage;
