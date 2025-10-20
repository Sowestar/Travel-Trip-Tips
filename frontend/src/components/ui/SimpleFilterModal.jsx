import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { X, Search } from 'lucide-react';

const SimpleFilterModal = ({ isVisible, onClose, interests, onInterestsChange, detailedInterestOptions }) => {
  const { t } = useTranslation();

  if (!isVisible) return null;

  const handleInterestToggle = (interestId) => {
    const newInterests = interests.includes(interestId)
      ? interests.filter(id => id !== interestId)
      : [...interests, interestId];
    onInterestsChange(newInterests);
  };

  const handleSubmit = () => {
    onClose();
  };

  return (
    <div className="premium-advanced-search-overlay" style={{ zIndex: 10000 }}>
      <div 
        className="premium-advanced-search-modal slide-up-fade-in"
        style={{ 
          maxWidth: '900px',
          maxHeight: '85vh',
          overflowY: 'auto'
        }}
      >
        {/* Header */}
        <div className="premium-advanced-search-header">
          <div className="flex items-center gap-3">
            <Search className="h-6 w-6 text-green-500" />
            <h2 className="text-2xl font-bold text-gray-900">
              {t('simple_filter_title')}
            </h2>
            <span className="text-sm bg-green-100 text-green-700 px-3 py-1 rounded-full font-semibold">
              {t('free')}
            </span>
          </div>
          <button 
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        {/* Info Message */}
        <div className="mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm text-gray-700 flex items-center gap-2">
            <span>ℹ️</span>
            <span>{t('simple_mode_message')}</span>
          </p>
        </div>

        {/* Interests Selection */}
        <div className="mb-6">
          <h3 className="text-lg font-semibold mb-4 text-gray-900">
            {t('interests')}
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {detailedInterestOptions.map((interest) => (
              <button
                key={interest.id}
                type="button"
                onClick={() => handleInterestToggle(interest.id)}
                className={`p-4 rounded-xl border-2 transition-all duration-200 flex items-center gap-3 ${
                  interests.includes(interest.id)
                    ? 'border-green-500 bg-green-50'
                    : 'border-gray-200 hover:border-green-300 bg-white'
                }`}
              >
                <div className={`interest-icon ${interest.className} text-white text-2xl`}>
                  {interest.icon}
                </div>
                <span className="font-medium text-left">{interest.label}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-3 pt-4 border-t border-gray-200">
          <button
            onClick={onClose}
            className="flex-1 px-6 py-3 border border-gray-300 rounded-xl font-semibold text-gray-700 hover:bg-gray-50 transition-colors"
          >
            {t('cancel_btn')}
          </button>
          <button
            onClick={handleSubmit}
            className="flex-1 px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-500 text-white rounded-xl font-semibold hover:from-green-600 hover:to-emerald-600 transition-all duration-200 flex items-center justify-center gap-2"
          >
            <Search className="h-5 w-5" />
            {t('discover_activities')}
          </button>
        </div>
      </div>
    </div>
  );
};

export default SimpleFilterModal;
