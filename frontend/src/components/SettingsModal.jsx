import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { X, Sun, Moon, Monitor } from 'lucide-react';
import { useTheme } from '../contexts/ThemeContext';
import SocialFollowLinks from './SocialFollowLinks';

const SettingsModal = ({ isOpen, onClose, userSession, isPremium }) => {
  const { t } = useTranslation();
  const [activeTab, setActiveTab] = useState('appearance'); // 'appearance', 'legal', or 'terms'
  const [copyFeedback, setCopyFeedback] = useState(false);
  const { themeMode, setTheme } = useTheme();

  if (!isOpen) return null;

  const handleCopySessionId = () => {
    navigator.clipboard.writeText(userSession);
    setCopyFeedback(true);
    setTimeout(() => setCopyFeedback(false), 2000);
  };

  const legalNoticeUrl = process.env.REACT_APP_LEGAL_DOC_MENTIONS_URL || process.env.REACT_APP_LEGAL_NOTICE_URL || "https://docs.google.com/document/d/1-YLR2G8FQ6pg9XsIXCVJ5OTa16NhVOQmUkQmEQpcymc/preview";
  const termsOfUseUrl = process.env.REACT_APP_LEGAL_DOC_TERMS_URL || process.env.REACT_APP_TERMS_URL || "https://docs.google.com/document/d/1-_7G9qS2mT5sKlobPtbX85rHyU6mWrF5jxLgdL9nLm0/preview";

  const themeOptions = [
    { value: 'light', icon: Sun, label: t('theme.light') },
    { value: 'dark', icon: Moon, label: t('theme.dark') },
    { value: 'auto', icon: Monitor, label: t('theme.auto') }
  ];

  return (
    <div 
      className="fixed inset-0 flex items-center justify-center p-4"
      style={{ 
        backgroundColor: 'rgba(0, 0, 0, 0.5)',
        zIndex: 99999
      }}
      onClick={onClose}
    >
      <div 
        className="bg-white dark:bg-gray-900 rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] flex flex-col"
        onClick={(e) => e.stopPropagation()}
        style={{
          animation: 'slideUp 0.3s ease-out'
        }}
      >
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200 dark:border-gray-700">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            {t('settings_title')}
          </h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-full transition"
          >
            <X size={24} className="text-gray-600 dark:text-gray-400" />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex gap-2 px-6 pt-4">
          <button
            onClick={() => setActiveTab('appearance')}
            className={`flex-1 py-3 px-4 rounded-lg font-semibold transition ${
              activeTab === 'appearance'
                ? 'bg-gradient-to-r from-purple-600 to-turquoise-500 text-white shadow-lg'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
            }`}
          >
            {t('tab_appearance')}
          </button>
          <button
            onClick={() => setActiveTab('legal')}
            className={`flex-1 py-3 px-4 rounded-lg font-semibold transition ${
              activeTab === 'legal'
                ? 'bg-gradient-to-r from-purple-600 to-turquoise-500 text-white shadow-lg'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
            }`}
          >
            {t('tab_legal_notice')}
          </button>
          <button
            onClick={() => setActiveTab('terms')}
            className={`flex-1 py-3 px-4 rounded-lg font-semibold transition ${
              activeTab === 'terms'
                ? 'bg-gradient-to-r from-purple-600 to-turquoise-500 text-white shadow-lg'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
            }`}
          >
            {t('tab_terms')}
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 p-6 overflow-auto">
          {activeTab === 'appearance' && (
            <div className="space-y-6">
              {/* Theme Section */}
              <div>
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                  {t('theme.title')}
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {themeOptions.map((option) => {
                    const Icon = option.icon;
                    const isSelected = themeMode === option.value;
                    
                    return (
                      <button
                        key={option.value}
                        onClick={() => setTheme(option.value)}
                        className={`p-4 rounded-xl border-2 transition-all ${
                          isSelected
                            ? 'border-turquoise-500 bg-turquoise-50 dark:bg-turquoise-900/20'
                            : 'border-gray-200 dark:border-gray-700 hover:border-turquoise-300 dark:hover:border-turquoise-600'
                        }`}
                      >
                        <div className="flex flex-col items-center gap-3">
                          <div className={`p-3 rounded-full ${
                            isSelected
                              ? 'bg-turquoise-500 text-white'
                              : 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400'
                          }`}>
                            <Icon size={24} />
                          </div>
                          <div className="text-center">
                            <p className={`font-semibold ${
                              isSelected
                                ? 'text-turquoise-700 dark:text-turquoise-300'
                                : 'text-gray-700 dark:text-gray-300'
                            }`}>
                              {option.label}
                            </p>
                            {option.value === 'auto' && (
                              <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                                {t('theme.auto_description')}
                              </p>
                            )}
                          </div>
                          {isSelected && (
                            <div className="text-turquoise-500 text-xl">✓</div>
                          )}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Info Box */}
              <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
                <p className="text-sm text-blue-800 dark:text-blue-200">
                  💡 {t('theme.info')}
                </p>
              </div>
            </div>
          )}

          {(activeTab === 'legal' || activeTab === 'terms') && (
            <div className="bg-gray-50 dark:bg-gray-800 rounded-lg h-full overflow-hidden">
              <iframe
                src={activeTab === 'legal' ? legalNoticeUrl : termsOfUseUrl}
                className="w-full h-full border-0 min-h-[500px]"
                title={activeTab === 'legal' ? t('tab_legal_notice') : t('tab_terms')}
                onLoad={() => console.log('Document loaded')}
                onError={() => console.error('Error loading document')}
              />
            </div>
          )}
        </div>

        {/* Footer - Session ID & Account Status */}
        <div className="p-6 border-t border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
          {/* Account Status */}
          <div className="mb-4 text-center">
            <p className={`text-sm font-medium ${
              isPremium 
                ? 'text-purple-600 dark:text-purple-400' 
                : 'text-gray-600 dark:text-gray-400'
            }`}>
              {isPremium ? t('premium_active') : t('standard_user')}
            </p>
          </div>

          {/* Session ID */}
          <div className="bg-white dark:bg-gray-900 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
            <div className="flex items-center justify-between gap-4">
              <div className="flex-1">
                <label className="text-xs font-semibold text-gray-600 dark:text-gray-400 block mb-1">
                  🪪 {t('session_id_label')}
                </label>
                <div className="font-mono text-xs text-gray-800 dark:text-gray-200 break-all">
                  {userSession}
                </div>
              </div>
              <button
                onClick={handleCopySessionId}
                className="flex items-center gap-2 px-4 py-2 bg-turquoise-600 hover:bg-turquoise-700 text-white rounded-lg font-medium transition whitespace-nowrap"
              >
                {copyFeedback ? '✓' : t('copy_button')}
              </button>
            </div>
            {copyFeedback && (
              <p className="text-xs text-green-600 dark:text-green-400 mt-2 text-center">
                {t('copy_success')}
              </p>
            )}
          </div>
          
          {/* Social Follow Links Section */}
          <div className="mt-6 pt-6 border-t border-gray-200 dark:border-gray-700" data-testid="settings-social-section">
            <SocialFollowLinks variant="menu" showLabels={true} />
          </div>
        </div>
      </div>

      <style jsx>{`
        @keyframes slideUp {
          from {
            opacity: 0;
            transform: translateY(20px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>
    </div>
  );
};

export default SettingsModal;
