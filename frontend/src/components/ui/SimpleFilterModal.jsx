import React from 'react';
import { useTranslation } from 'react-i18next';
import { X, Search } from 'lucide-react';

const SimpleFilterModal = ({ isVisible, onClose, onSubmit, interests, onInterestsChange, detailedInterestOptions }) => {
  const { t } = useTranslation();

  if (!isVisible) return null;

  const handleInterestToggle = (interestId) => {
    const newInterests = interests.includes(interestId)
      ? interests.filter(id => id !== interestId)
      : [...interests, interestId];
    onInterestsChange(newInterests);
  };

  const handleSubmit = () => {
    if (onSubmit) {
      onSubmit();
    }
    onClose();
  };

  return (
    <div 
      style={{ 
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        zIndex: 10000,
        backgroundColor: 'rgba(0, 0, 0, 0.6)',
        backdropFilter: 'blur(4px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px'
      }}
    >
      <div 
        className="slide-up-fade-in"
        style={{ 
          width: '90vw',
          maxWidth: '900px',
          maxHeight: '90vh',
          overflowY: 'auto',
          background: '#F8F9FB',
          borderRadius: '20px',
          boxShadow: '0 25px 50px rgba(0, 0, 0, 0.3)',
          padding: '0',
          position: 'relative'
        }}
      >
        {/* Header */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          padding: '24px 32px',
          borderBottom: '1px solid #E5E7EB',
          background: 'white',
          borderTopLeftRadius: '20px',
          borderTopRightRadius: '20px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
            <Search style={{ width: '24px', height: '24px', color: '#10B981' }} />
            <h2 style={{ 
              fontSize: '20px', 
              fontWeight: '600', 
              color: '#1F2937',
              margin: 0
            }}>
              {t('simple_filter_title')}
            </h2>
            <span style={{
              fontSize: '12px',
              background: '#D7F8D0',
              color: '#157F1F',
              padding: '4px 12px',
              borderRadius: '12px',
              fontWeight: '600'
            }}>
              {t('free').toUpperCase()}
            </span>
          </div>
          <button 
            onClick={onClose}
            style={{
              padding: '8px',
              background: 'transparent',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'background 0.2s'
            }}
            onMouseEnter={(e) => e.currentTarget.style.background = '#F3F4F6'}
            onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}
          >
            <X style={{ width: '24px', height: '24px', color: '#6B7280' }} />
          </button>
        </div>

        {/* Content */}
        <div style={{ padding: '24px 32px' }}>
          {/* Info Message */}
          <div style={{
            marginBottom: '24px',
            padding: '16px',
            background: '#EAF4FF',
            border: '1px solid #BFDBFE',
            borderRadius: '12px',
            display: 'flex',
            alignItems: 'flex-start',
            gap: '12px'
          }}>
            <span style={{ fontSize: '18px', flexShrink: 0 }}>ℹ️</span>
            <p style={{ 
              margin: 0, 
              fontSize: '14px', 
              color: '#1E40AF',
              lineHeight: '1.6'
            }}>
              {t('simple_mode_message')}
            </p>
          </div>

          {/* Interests Selection */}
          <div style={{ marginBottom: '24px' }}>
            <h3 style={{ 
              fontSize: '16px', 
              fontWeight: '600', 
              marginBottom: '16px',
              color: '#374151'
            }}>
              {t('interests')}
            </h3>
            <div style={{ 
              display: 'grid', 
              gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', 
              gap: '12px'
            }}>
              {detailedInterestOptions.map((interest) => (
                <button
                  key={interest.id}
                  type="button"
                  onClick={() => handleInterestToggle(interest.id)}
                  style={{
                    padding: '16px',
                    borderRadius: '12px',
                    border: interests.includes(interest.id) 
                      ? '2px solid #10B981' 
                      : '2px solid #E5E7EB',
                    background: interests.includes(interest.id) 
                      ? '#ECFDF5' 
                      : 'white',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '12px',
                    transition: 'all 0.2s',
                    boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
                  }}
                  onMouseEnter={(e) => {
                    if (!interests.includes(interest.id)) {
                      e.currentTarget.style.borderColor = '#10B981';
                      e.currentTarget.style.transform = 'translateY(-2px)';
                      e.currentTarget.style.boxShadow = '0 4px 8px rgba(0,0,0,0.15)';
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!interests.includes(interest.id)) {
                      e.currentTarget.style.borderColor = '#E5E7EB';
                      e.currentTarget.style.transform = 'translateY(0)';
                      e.currentTarget.style.boxShadow = '0 2px 4px rgba(0,0,0,0.1)';
                    }
                  }}
                >
                  <div className={`interest-icon ${interest.className}`} style={{
                    width: '40px',
                    height: '40px',
                    borderRadius: '10px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '20px',
                    flexShrink: 0
                  }}>
                    {interest.icon}
                  </div>
                  <span style={{ 
                    fontWeight: '500', 
                    fontSize: '14px',
                    color: '#374151',
                    textAlign: 'left',
                    flex: 1
                  }}>
                    {interest.label}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Footer with Action Buttons */}
        <div style={{
          padding: '20px 32px',
          borderTop: '1px solid #E5E7EB',
          background: 'white',
          borderBottomLeftRadius: '20px',
          borderBottomRightRadius: '20px',
          display: 'flex',
          gap: '12px'
        }}>
          <button
            onClick={onClose}
            style={{
              flex: '1',
              padding: '14px 24px',
              border: '2px solid #D1D5DB',
              borderRadius: '12px',
              fontWeight: '600',
              fontSize: '15px',
              color: '#374151',
              background: 'white',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.background = '#F9FAFB';
              e.currentTarget.style.borderColor = '#9CA3AF';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.background = 'white';
              e.currentTarget.style.borderColor = '#D1D5DB';
            }}
          >
            {t('cancel_btn')}
          </button>
          <button
            onClick={handleSubmit}
            style={{
              flex: '2',
              padding: '14px 24px',
              border: 'none',
              borderRadius: '12px',
              fontWeight: '600',
              fontSize: '15px',
              color: 'white',
              background: 'linear-gradient(135deg, #10B981 0%, #059669 100%)',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '8px',
              transition: 'all 0.2s',
              boxShadow: '0 4px 12px rgba(16, 185, 129, 0.3)'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.transform = 'translateY(-2px)';
              e.currentTarget.style.boxShadow = '0 6px 16px rgba(16, 185, 129, 0.4)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(16, 185, 129, 0.3)';
            }}
          >
            <Search style={{ width: '20px', height: '20px' }} />
            {t('discover_activities')}
          </button>
        </div>
      </div>
    </div>
  );
};

export default SimpleFilterModal;
