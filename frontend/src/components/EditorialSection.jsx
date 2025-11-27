import React, { useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Clock, Map, Ticket, Crown } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import './EditorialSection.css';

const EditorialSection = () => {
  const { t } = useTranslation();
  const { theme } = useTheme();
  const adInitialized = React.useRef(false);

  // Initialize AdSense after component mount (ONLY ONCE)
  useEffect(() => {
    // Guard: prevent multiple initializations
    if (adInitialized.current) {
      console.log('⚠️ AdSense already initialized in editorial section, skipping');
      return;
    }

    try {
      // Wait for AdSense script to be loaded
      const initAd = () => {
        const adElement = document.querySelector('.editorial-ad-block .adsbygoogle');
        
        if (!adElement) {
          console.log('⚠️ AdSense element not found in editorial section');
          return;
        }

        // Check if element has already been initialized
        if (adElement.getAttribute('data-adsbygoogle-status')) {
          console.log('⚠️ AdSense already initialized on this element');
          return;
        }

        if (window.adsbygoogle) {
          (window.adsbygoogle = window.adsbygoogle || []).push({});
          adInitialized.current = true;
          console.log('✅ AdSense initialized in editorial section');
        }
      };

      // Delay to ensure DOM is ready
      const timer = setTimeout(initAd, 500);
      return () => clearTimeout(timer);
    } catch (e) {
      console.error('AdSense error in editorial section:', e);
    }
  }, []);

  const advantages = [
    {
      icon: Clock,
      text: t('editorial.advantage1'),
      color: '#007AFF' // Bleu
    },
    {
      icon: Map,
      text: t('editorial.advantage2'),
      color: '#34C759' // Vert
    },
    {
      icon: Ticket,
      text: t('editorial.advantage3'),
      color: '#FF9500' // Orange
    },
    {
      icon: Crown,
      text: t('editorial.advantage4'),
      color: '#FFD60A' // Or
    }
  ];

  return (
    <section className={`editorial-section-apple ${theme}`}>
      <div className="editorial-container-apple">
        {/* Title */}
        <h2 className="editorial-title-apple">{t('editorial.title')}</h2>
        
        {/* First Paragraph */}
        <p className="editorial-paragraph-apple">
          {t('editorial.content')}
        </p>

        {/* Travel Collage Image */}
        <div className="editorial-image-wrapper-apple">
          <img 
            src="https://images.pexels.com/photos/5653734/pexels-photo-5653734.jpeg?auto=compress&cs=tinysrgb&w=1200" 
            alt="Travel destinations collage"
            className="editorial-image-apple"
            loading="lazy"
          />
        </div>

        {/* Second Paragraph */}
        <p className="editorial-paragraph-apple">
          {t('editorial.paragraph2')}
        </p>

        {/* AdSense In-Article Block */}
        <div className="editorial-ad-block">
          <ins 
            className="adsbygoogle"
            style={{ display: 'block', textAlign: 'center' }}
            data-ad-layout="in-article"
            data-ad-format="fluid"
            data-ad-client="ca-pub-9482993566608598"
            data-ad-slot="2422105667"
          />
        </div>

        {/* Advantages List - iOS Settings Style */}
        <div className="advantages-section-apple">
          <h3 className="advantages-title-apple">{t('editorial.advantages_title')}</h3>
          <div className="advantages-list-apple">
            {advantages.map((advantage, index) => {
              const IconComponent = advantage.icon;
              return (
                <div key={index} className="advantage-item-apple">
                  <div className="advantage-icon-wrapper" style={{ backgroundColor: advantage.color }}>
                    <IconComponent className="advantage-icon" />
                  </div>
                  <div className="advantage-text">{advantage.text}</div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
};

export default EditorialSection;
