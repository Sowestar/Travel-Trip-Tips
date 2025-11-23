import React, { useState } from 'react';
import { Power } from 'lucide-react';
import haptics from '../utils/haptics';
import './PowerButton.css';

const PowerButton = ({ onClick, children, disabled = false, loading = false }) => {
  const [isPressed, setIsPressed] = useState(false);
  const [isClicked, setIsClicked] = useState(false);

  const handleMouseDown = () => {
    setIsPressed(true);
    // Vibration légère au toucher
    haptics.light();
  };
  
  const handleMouseUp = () => setIsPressed(false);
  const handleMouseLeave = () => setIsPressed(false);

  const handleClick = (e) => {
    setIsClicked(true);
    // Vibration forte pour l'action principale
    haptics.heavy();
    
    if (onClick) {
      onClick(e);
    }
  };

  return (
    <div className="power-button-container">
      <button
        onClick={handleClick}
        disabled={disabled || loading}
        className={`power-button ${isPressed ? 'pressed' : ''} ${loading ? 'loading' : ''} ${isClicked ? 'clicked' : ''}`}
        onMouseDown={handleMouseDown}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseLeave}
      >
        <div className="power-button-inner">
          {/* Glow effect */}
          <div className="power-button-glow"></div>
          
          {/* Icon container */}
          <div className="power-icon-container">
            <Power className="power-icon" strokeWidth={3} />
          </div>
          
          {/* Pulsing ring */}
          <div className="power-pulse-ring"></div>
        </div>
        
        {/* Label text */}
        <div className="power-button-label">
          {children}
        </div>
      </button>
    </div>
  );
};

export default PowerButton;
