import React, { useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import useTheme from '../hooks/useTheme';
import './EditorialSection.css';

const EditorialSection = () => {
  const { t } = useTranslation();
  const { theme } = useTheme();

  // Initialize AdSense after component mount
  useEffect(() => {
    try {
      if (window.adsbygoogle) {
        window.adsbygoogle.push({});
      }
    } catch (e) {
      console.error('AdSense error in editorial section:', e);
    }
  }, []);

  return (
    <section className={`editorial-section ${theme}`}>
      <div className="editorial-container">
        {/* Title */}
        <h2 className="editorial-title">{t('editorial.title')}</h2>
        
        {/* First Paragraph */}
        <p className="editorial-paragraph">
          {t('editorial.content')}
        </p>

        {/* Travel Collage Image */}
        <div className="editorial-image-wrapper">
          <img 
            src="https://images.pexels.com/photos/5653734/pexels-photo-5653734.jpeg?auto=compress&cs=tinysrgb&w=1200" 
            alt="Travel destinations collage"
            className="editorial-image"
            loading="lazy"
          />
        </div>

        {/* Second Paragraph */}
        <p className="editorial-paragraph">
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

        {/* Advantages List */}
        <div className="editorial-advantages">
          <h3 className="editorial-advantages-title">{t('editorial.advantages_title')}</h3>
          <ul className="editorial-advantages-list">
            <li>✅ {t('editorial.advantage1')}</li>
            <li>✅ {t('editorial.advantage2')}</li>
            <li>✅ {t('editorial.advantage3')}</li>
            <li>✅ {t('editorial.advantage4')}</li>
          </ul>
        </div>
      </div>
    </section>
  );
};

export default EditorialSection;
