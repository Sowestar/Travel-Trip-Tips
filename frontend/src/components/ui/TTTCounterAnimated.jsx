import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';

const TTTCounterAnimated = ({ currentBalance, onBalanceChange }) => {
  const { t } = useTranslation();
  const [displayBalance, setDisplayBalance] = useState(currentBalance);
  const [animatingChange, setAnimatingChange] = useState(false);
  const [changeAmount, setChangeAmount] = useState(0);

  useEffect(() => {
    if (currentBalance !== displayBalance) {
      const difference = currentBalance - displayBalance;
      setChangeAmount(difference);
      setAnimatingChange(true);

      // Animation du compteur en plusieurs étapes pour un effet fluide
      const steps = Math.abs(difference);
      const stepDuration = Math.min(100, 500 / steps); // Max 500ms au total
      
      let step = 0;
      const increment = difference > 0 ? 1 : -1;
      
      const animate = () => {
        if (step < Math.abs(difference)) {
          setDisplayBalance(prev => prev + increment);
          step++;
          setTimeout(animate, stepDuration);
        } else {
          // Animation de rebond finale
          setTimeout(() => {
            setAnimatingChange(false);
            setChangeAmount(0);
            if (onBalanceChange) {
              onBalanceChange(currentBalance);
            }
          }, 200);
        }
      };

      setTimeout(animate, 100);
    }
  }, [currentBalance, displayBalance, onBalanceChange]);

  const getChangeIcon = () => {
    if (changeAmount > 0) return '🎉';
    if (changeAmount < 0) return '💸';
    return '';
  };

  const getChangeColor = () => {
    if (changeAmount > 0) return '#10B981'; // Green
    if (changeAmount < 0) return '#EF4444'; // Red
    return 'var(--text-primary)';
  };

  return (
    <div className="ttt-counter-container">
      <div className={`ttt-counter-display ${animatingChange ? 'bounce-animation' : ''}`}>
        <span className="ttt-balance-number" style={{ 
          color: animatingChange ? getChangeColor() : 'var(--text-primary)',
          fontSize: animatingChange ? '1.2em' : '1em',
          transition: 'all 0.3s ease'
        }}>
          {displayBalance}
        </span>
        <span className="ttt-label"> TTT</span>
        
        {animatingChange && changeAmount !== 0 && (
          <span 
            className="ttt-change-indicator bounce-animation"
            style={{ 
              color: getChangeColor(),
              marginLeft: '8px',
              fontWeight: 'bold'
            }}
          >
            {getChangeIcon()} {changeAmount > 0 ? '+' : ''}{changeAmount}
          </span>
        )}
      </div>
      
      <div className="ttt-counter-description">
        <small style={{ color: 'var(--text-secondary)' }}>
          {displayBalance > 0 ? t('search_costs_one_ttt') : t('no_ttt_available')}
        </small>
      </div>
    </div>
  );
};

export default TTTCounterAnimated;