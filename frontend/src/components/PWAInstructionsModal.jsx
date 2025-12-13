import React from 'react';

/**
 * Modal simple d'instructions PWA pour iOS Safari
 * S'affiche directement sans dépendance aux événements PWA
 */
const PWAInstructionsModal = ({ isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div 
      style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 999999,
        padding: '20px'
      }}
      onClick={onClose}
    >
      <div 
        style={{
          background: 'white',
          borderRadius: '16px',
          padding: '24px',
          maxWidth: '400px',
          width: '100%',
          position: 'relative'
        }}
        onClick={(e) => e.stopPropagation()}
      >
        {/* Bouton fermer */}
        <button
          onClick={onClose}
          style={{
            position: 'absolute',
            top: '12px',
            right: '12px',
            background: 'none',
            border: 'none',
            fontSize: '24px',
            cursor: 'pointer',
            padding: '4px 8px',
            color: '#666'
          }}
        >
          ✕
        </button>

        {/* Header */}
        <div style={{ textAlign: 'center', marginBottom: '24px' }}>
          <div style={{ fontSize: '48px', marginBottom: '12px' }}>📱</div>
          <h2 style={{ fontSize: '24px', fontWeight: '600', color: '#2C3E50', margin: '0 0 8px 0' }}>
            Installer TTT
          </h2>
          <p style={{ fontSize: '14px', color: '#666', margin: 0 }}>
            Ajoutez TTT à votre écran d'accueil
          </p>
        </div>

        {/* Safari warning */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: '12px',
          padding: '12px 16px',
          background: 'linear-gradient(135deg, #006EE6 0%, #0055CC 100%)',
          borderRadius: '10px',
          marginBottom: '24px'
        }}>
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="16" cy="16" r="15" fill="#006EE6"/>
            <path d="M16 8L18.5 13L24 13.5L19.5 17.5L21 23L16 20L11 23L12.5 17.5L8 13.5L13.5 13L16 8Z" 
                  fill="white" stroke="white" strokeWidth="1.5" strokeLinejoin="round"/>
          </svg>
          <span style={{ color: 'white', fontSize: '15px', fontWeight: '600' }}>
            ⚠️ Fonctionne uniquement avec Safari
          </span>
        </div>

        {/* Instructions */}
        <div style={{ marginBottom: '24px' }}>
          {/* Étape 1 */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            padding: '16px',
            background: '#f8f9fa',
            borderRadius: '12px',
            marginBottom: '12px'
          }}>
            <div style={{ fontSize: '32px', marginRight: '16px', flexShrink: 0 }}>
              ⬆️
            </div>
            <p style={{ fontSize: '16px', color: '#333', margin: 0, lineHeight: '1.5', fontWeight: '500' }}>
              1. Appuyez sur le bouton <strong>Partager</strong>
            </p>
          </div>

          {/* Divider */}
          <div style={{ textAlign: 'center', fontSize: '24px', color: '#3498db', margin: '8px 0' }}>
            ↓
          </div>

          {/* Étape 2 */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            padding: '16px',
            background: '#f8f9fa',
            borderRadius: '12px'
          }}>
            <div style={{ fontSize: '32px', marginRight: '16px', flexShrink: 0 }}>
              ➕
            </div>
            <p style={{ fontSize: '16px', color: '#333', margin: 0, lineHeight: '1.5', fontWeight: '500' }}>
              2. Choisissez : <strong>Ajouter à l'écran d'accueil</strong>
            </p>
          </div>
        </div>

        {/* Footer button */}
        <div style={{ textAlign: 'center' }}>
          <button
            onClick={onClose}
            style={{
              background: '#2C3E50',
              color: 'white',
              border: 'none',
              padding: '12px 32px',
              borderRadius: '8px',
              fontSize: '16px',
              fontWeight: '600',
              cursor: 'pointer',
              width: '100%'
            }}
          >
            Fermer
          </button>
        </div>
      </div>
    </div>
  );
};

export default PWAInstructionsModal;
