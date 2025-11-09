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

  const validateForm = () => {
    const newErrors = {};
    
    // Title validation
    if (!formData.title || formData.title.trim().length < 10) {
      newErrors.title = t('error_title_min_10');
    }
    
    // Destination validation
    if (!formData.destination || formData.destination.trim().length < 2) {
      newErrors.destination = t('error_destination_required');
    }
    
    // Category validation
    if (!formData.category) {
      newErrors.category = t('error_category_required');
    }
    
    // Content validation
    const wordCount = formData.content.split(/\s+/).filter(w => w).length;
    if (wordCount < 100) {
      newErrors.content = t('error_content_min_100_words', { count: wordCount, required: 100 });
    }
    
    // Author name validation
    if (!formData.author_name || formData.author_name.trim().length < 2) {
      newErrors.author_name = t('error_author_name_required');
    }
    
    // Email validation (optional but format check if provided)
    if (formData.author_email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.author_email)) {
      newErrors.author_email = t('error_invalid_email');
    }
    
    setErrors(newErrors);
    
    // Scroll to first error
    if (Object.keys(newErrors).length > 0) {
      const firstErrorField = Object.keys(newErrors)[0];
      const element = document.getElementById(firstErrorField);
      if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'center' });
        element.focus();
      }
    }
    
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate form
    if (!validateForm()) {
      return;
    }
    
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
        setTimeout(() => navigate('/blog'), 3000);
      }
    } catch (error) {
      console.error('Error submitting article:', error);
      const errorMessage = error.response?.data?.message || t('submission_error');
      alert(errorMessage);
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
              className={errors.title ? 'error' : ''}
              value={formData.title}
              onChange={(e) => {
                setFormData({...formData, title: e.target.value});
                if (errors.title) setErrors({...errors, title: null});
              }}
              placeholder={t('title_placeholder')}
            />
            {errors.title && <span className="error-message">❌ {errors.title}</span>}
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
                className={errors.destination ? 'error' : ''}
                value={formData.destination}
                onChange={(e) => {
                  setFormData({...formData, destination: e.target.value});
                  if (errors.destination) setErrors({...errors, destination: null});
                }}
                placeholder={t('destination_placeholder')}
              />
              {errors.destination && <span className="error-message">❌ {errors.destination}</span>}
            </div>
          </div>

          {/* Category */}
          <div className="form-group">
            <label htmlFor="category">{t('category')} *</label>
            <select
              id="category"
              className={errors.category ? 'error' : ''}
              value={formData.category}
              onChange={(e) => {
                setFormData({...formData, category: e.target.value});
                if (errors.category) setErrors({...errors, category: null});
              }}
            >
              <option value="">{t('select_category')}</option>
              {categories.map(cat => (
                <option key={cat.value} value={cat.value}>{cat.label}</option>
              ))}
            </select>
            {errors.category && <span className="error-message">❌ {errors.category}</span>}
          </div>

          {/* Content */}
          <div className="form-group">
            <label htmlFor="content">{t('your_experience')} * ({t('min_100_words')})</label>
            <textarea
              id="content"
              className={errors.content ? 'error' : ''}
              rows={10}
              value={formData.content}
              onChange={(e) => {
                setFormData({...formData, content: e.target.value});
                if (errors.content) setErrors({...errors, content: null});
              }}
              placeholder={t('content_placeholder')}
            />
            <span className="char-count">
              {formData.content.split(/\s+/).filter(w => w).length} {t('words')}
            </span>
            {errors.content && <span className="error-message">❌ {errors.content}</span>}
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
                className={errors.author_name ? 'error' : ''}
                value={formData.author_name}
                onChange={(e) => {
                  setFormData({...formData, author_name: e.target.value});
                  if (errors.author_name) setErrors({...errors, author_name: null});
                }}
                placeholder={t('name_or_pseudo')}
              />
              {errors.author_name && <span className="error-message">❌ {errors.author_name}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="author_email">{t('your_email')} ({t('optional')})</label>
              <input
                type="email"
                id="author_email"
                className={errors.author_email ? 'error' : ''}
                value={formData.author_email}
                onChange={(e) => {
                  setFormData({...formData, author_email: e.target.value});
                  if (errors.author_email) setErrors({...errors, author_email: null});
                }}
                placeholder="email@example.com"
              />
              {errors.author_email && <span className="error-message">❌ {errors.author_email}</span>}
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
