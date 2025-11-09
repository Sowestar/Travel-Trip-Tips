import React, { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, Upload, Loader } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import './ShareExperiencePage.css';

const ShareExperiencePage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [images, setImages] = useState([]);
  const [errors, setErrors] = useState({});
  
  const [formData, setFormData] = useState({
    title: '',
    language: i18n.language || 'fr',
    destination: '',
    category: '',
    content: '',
    author_name: '',
    author_email: ''
  });

  const categories = [
    { value: 'culture', label: t('culture') },
    { value: 'nature', label: t('nature') },
    { value: 'gastronomy', label: t('gastronomy') },
    { value: 'adventure', label: t('adventure') },
    { value: 'family', label: t('family') },
    { value: 'nightlife', label: t('nightlife') },
    { value: 'shopping', label: t('shopping') },
    { value: 'wellness', label: t('wellness') }
  ];

  const handleImageChange = (e) => {
    const files = Array.from(e.target.files);
    if (files.length + images.length > 3) {
      alert(t('max_3_images'));
      return;
    }
    setImages([...images, ...files]);
  };

  const removeImage = (index) => {
    setImages(images.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const API = process.env.REACT_APP_BACKEND_URL;
      const formDataToSend = new FormData();
      
      // Add text fields
      Object.keys(formData).forEach(key => {
        formDataToSend.append(key, formData[key]);
      });
      
      // Add images
      images.forEach((image) => {
        formDataToSend.append('images', image);
      });

      const response = await axios.post(
        `${API}/api/blog/submit`,
        formDataToSend,
        {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        }
      );

      if (response.data.success) {
        setSubmitted(true);
        setTimeout(() => navigate('/'), 3000);
      }
    } catch (error) {
      console.error('Error submitting article:', error);
      alert(t('submission_error'));
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className={`share-experience-page ${theme}`}>
        <div className="success-message">
          <div className="success-icon">✅</div>
          <h1>{t('thank_you')}</h1>
          <p>{t('article_under_moderation')}</p>
          <p className="redirect-message">{t('redirect_in_3_seconds')}</p>
        </div>
      </div>
    );
  }

  return (
    <div className={`share-experience-page ${theme}`}>
      <div className="container">
        {/* Back Button */}
        <button className="back-btn" onClick={() => navigate('/')}>
          <ArrowLeft className="h-5 w-5" />
          <span>{t('back')}</span>
        </button>

        {/* Header */}
        <div className="page-header">
          <h1>✍️ {t('share_your_experience')}</h1>
          <p>{t('share_experience_desc')}</p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="blog-form">
          {/* Title */}
          <div className="form-group">
            <label htmlFor="title">{t('title')} *</label>
            <input
              type="text"
              id="title"
              required
              minLength={10}
              value={formData.title}
              onChange={(e) => setFormData({...formData, title: e.target.value})}
              placeholder={t('title_placeholder')}
            />
          </div>

          {/* Language & Destination */}
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="language">{t('language')} *</label>
              <select
                id="language"
                required
                value={formData.language}
                onChange={(e) => setFormData({...formData, language: e.target.value})}
              >
                <option value="fr">Français</option>
                <option value="en">English</option>
                <option value="es">Español</option>
                <option value="de">Deutsch</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="destination">{t('destination')} *</label>
              <input
                type="text"
                id="destination"
                required
                value={formData.destination}
                onChange={(e) => setFormData({...formData, destination: e.target.value})}
                placeholder={t('destination_placeholder')}
              />
            </div>
          </div>

          {/* Category */}
          <div className="form-group">
            <label htmlFor="category">{t('category')} *</label>
            <select
              id="category"
              required
              value={formData.category}
              onChange={(e) => setFormData({...formData, category: e.target.value})}
            >
              <option value="">{t('select_category')}</option>
              {categories.map(cat => (
                <option key={cat.value} value={cat.value}>{cat.label}</option>
              ))}
            </select>
          </div>

          {/* Content */}
          <div className="form-group">
            <label htmlFor="content">{t('your_experience')} * ({t('min_250_words')})</label>
            <textarea
              id="content"
              required
              minLength={250}
              rows={10}
              value={formData.content}
              onChange={(e) => setFormData({...formData, content: e.target.value})}
              placeholder={t('content_placeholder')}
            />
            <span className="char-count">
              {formData.content.split(/\s+/).filter(w => w).length} {t('words')}
            </span>
          </div>

          {/* Images */}
          <div className="form-group">
            <label>{t('photos')} ({t('max_3_images')})</label>
            <div className="image-upload-section">
              {images.length < 3 && (
                <label htmlFor="images" className="upload-btn">
                  <Upload className="h-5 w-5" />
                  <span>{t('upload_photo')}</span>
                  <input
                    type="file"
                    id="images"
                    accept="image/*"
                    multiple
                    onChange={handleImageChange}
                    style={{display: 'none'}}
                  />
                </label>
              )}
              
              <div className="image-preview-grid">
                {images.map((image, index) => (
                  <div key={index} className="image-preview">
                    <img src={URL.createObjectURL(image)} alt={`Preview ${index + 1}`} />
                    <button
                      type="button"
                      className="remove-image"
                      onClick={() => removeImage(index)}
                    >
                      ×
                    </button>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Author Info */}
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="author_name">{t('your_name')} *</label>
              <input
                type="text"
                id="author_name"
                required
                value={formData.author_name}
                onChange={(e) => setFormData({...formData, author_name: e.target.value})}
                placeholder={t('name_or_pseudo')}
              />
            </div>

            <div className="form-group">
              <label htmlFor="author_email">{t('your_email')} ({t('optional')})</label>
              <input
                type="email"
                id="author_email"
                value={formData.author_email}
                onChange={(e) => setFormData({...formData, author_email: e.target.value})}
                placeholder="email@example.com"
              />
            </div>
          </div>

          {/* Submit Button */}
          <button type="submit" className="submit-btn" disabled={loading}>
            {loading ? (
              <>
                <Loader className="h-5 w-5 animate-spin" />
                <span>{t('submitting')}</span>
              </>
            ) : (
              <>
                <span>📮 {t('submit_article')}</span>
              </>
            )}
          </button>

          <p className="disclaimer">{t('moderation_disclaimer')}</p>
        </form>
      </div>
    </div>
  );
};

export default ShareExperiencePage;
