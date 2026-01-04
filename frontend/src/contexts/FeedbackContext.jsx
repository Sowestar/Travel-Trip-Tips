import React, { createContext, useContext, useState, useCallback } from 'react';
import FeedbackModal from '../components/ui/FeedbackModal';

const FeedbackContext = createContext();

export const useFeedback = () => {
  const context = useContext(FeedbackContext);
  if (!context) {
    throw new Error('useFeedback must be used within a FeedbackProvider');
  }
  return context;
};

export const FeedbackProvider = ({ children }) => {
  const [isOpen, setIsOpen] = useState(false);

  const openFeedbackModal = useCallback(() => {
    setIsOpen(true);
  }, []);

  const closeFeedbackModal = useCallback(() => {
    setIsOpen(false);
  }, []);

  // Expose globally for easy access from anywhere
  React.useEffect(() => {
    window.openFeedbackModal = openFeedbackModal;
    window.closeFeedbackModal = closeFeedbackModal;
    
    return () => {
      delete window.openFeedbackModal;
      delete window.closeFeedbackModal;
    };
  }, [openFeedbackModal, closeFeedbackModal]);

  return (
    <FeedbackContext.Provider value={{ isOpen, openFeedbackModal, closeFeedbackModal }}>
      {children}
      <FeedbackModal isOpen={isOpen} onClose={closeFeedbackModal} />
    </FeedbackContext.Provider>
  );
};

export default FeedbackContext;
