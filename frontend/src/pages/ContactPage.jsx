import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ArrowLeft, MessageCircle, ExternalLink } from 'lucide-react';
import SEOHead from '../components/SEOHead';
import { getBlogUrl } from '../components/BlogRedirect';

/**
 * ContactPage - Lightweight contact page with embedded feedback form
 * noindex, follow - Not an SEO page, just provides access to feedback form
 */
const ContactPage = () => {
  const { t } = useTranslation();
  const [isLoading, setIsLoading] = useState(true);
  const [iframeError, setIframeError] = useState(false);

  // Google Form URL from environment variable
  const FEEDBACK_FORM_URL = process.env.REACT_APP_FEEDBACK_FORM_URL || 'https://forms.gle/3XiaNQ3kGbZHSEJ76';

  useEffect(() => {
    setIsLoading(true);
    setIframeError(false);
  }, []);

  const handleIframeLoad = () => {
    setIsLoading(false);
    setIframeError(false);
  };

  const handleIframeError = () => {
    setIsLoading(false);
    setIframeError(true);
  };

  const openInNewTab = () => {
    window.open(FEEDBACK_FORM_URL, '_blank', 'noopener,noreferrer');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <SEOHead 
        title={t('contact.page_title', 'Contact | Travel Trip N Tips')}
        description={t('contact.meta_description', 'Contact the Travel Trip N Tips team')}
        noindex={true}
      />
      
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-12">
        <div className="max-w-4xl mx-auto px-4">
          <Link to="/" className="inline-flex items-center gap-2 text-blue-100 hover:text-white mb-6 transition-colors">
            <ArrowLeft className="h-4 w-4" />
            {t('contact.back_home', 'Back to home')}
          </Link>
          <h1 className="text-3xl md:text-4xl font-bold mb-3">{t('contact.title', 'Contact us')}</h1>
          <p className="text-lg text-blue-100">
            {t('contact.subtitle', 'A question? A suggestion? We are here to help.')}
          </p>
        </div>
      </header>

      {/* Main Content - Feedback Form Only */}
      <main className="max-w-3xl mx-auto px-4 py-8">
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
          {/* Form Header */}
          <div className="bg-gradient-to-r from-blue-50 to-indigo-50 px-6 py-4 border-b border-gray-100">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                <MessageCircle className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <h2 className="font-semibold text-gray-900">{t('contact.form_title', 'Send us a message')}</h2>
                <p className="text-sm text-gray-600">{t('contact.response_time', 'We typically respond within 24-48h')}</p>
              </div>
            </div>
          </div>

          {/* Embedded Form */}
          <div className="relative" style={{ minHeight: '600px' }}>
            {isLoading && (
              <div className="absolute inset-0 flex items-center justify-center bg-white">
                <div className="text-center">
                  <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600 mx-auto mb-4"></div>
                  <p className="text-gray-600">{t('contact.loading_form', 'Loading form...')}</p>
                </div>
              </div>
            )}

            {!iframeError ? (
              <iframe
                src={FEEDBACK_FORM_URL}
                className="w-full border-0"
                style={{ height: '600px' }}
                onLoad={handleIframeLoad}
                onError={handleIframeError}
                title={t('contact.form_title', 'Contact form')}
                sandbox="allow-scripts allow-forms allow-same-origin"
              />
            ) : (
              <div className="flex items-center justify-center py-16">
                <div className="text-center">
                  <MessageCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {t('contact.form_error_title', 'Unable to load the form')}
                  </h3>
                  <p className="text-gray-600 mb-6">
                    {t('contact.form_error_text', 'Click below to open the form in a new tab')}
                  </p>
                  <button 
                    onClick={openInNewTab}
                    className="inline-flex items-center gap-2 bg-blue-600 text-white px-6 py-3 rounded-lg font-medium hover:bg-blue-700 transition-colors"
                  >
                    <ExternalLink className="h-4 w-4" />
                    {t('contact.open_form', 'Open form')}
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Footer with external link option */}
          <div className="bg-gray-50 px-6 py-4 border-t border-gray-100">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <p className="text-sm text-gray-600">
                {t('contact.feedback_helps', 'Your feedback helps us improve Travel Trip N Tips')}
              </p>
              <button 
                onClick={openInNewTab}
                className="inline-flex items-center gap-1 text-sm text-blue-600 hover:text-blue-700"
              >
                <ExternalLink className="h-3 w-3" />
                {t('contact.open_new_tab', 'Open in new tab')}
              </button>
            </div>
          </div>
        </div>
      </main>

      {/* Footer Links */}
      <footer className="bg-white border-t border-gray-200 py-8 mt-8">
        <div className="max-w-4xl mx-auto px-4 flex flex-wrap justify-center gap-6 text-sm text-gray-600">
          <Link to="/" className="hover:text-blue-600">{t('footer.home', 'Home')}</Link>
          <Link to="/about" className="hover:text-blue-600">{t('footer.about', 'About')}</Link>
          <a href={getBlogUrl()} target="_blank" rel="noopener noreferrer" className="hover:text-blue-600">{t('footer.blog', 'Blog')}</a>
          <Link to="/privacy" className="hover:text-blue-600">{t('footer.privacy', 'Privacy')}</Link>
          <Link to="/terms" className="hover:text-blue-600">{t('footer.terms', 'Terms')}</Link>
        </div>
      </footer>
    </div>
  );
};

export default ContactPage;
