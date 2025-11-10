import React, { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { ArrowLeft, Upload, Loader, MapPin } from 'lucide-react';
import NavigationBar from '../components/NavigationBar';
import useTheme from '../hooks/useTheme';
import './ShareExperiencePage.css';

const debounce = (func, wait) => {
  let timeout;
  return (...args) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
};

const getUserSession = () => {
  let session = localStorage.getItem('user_session');
  if (!session) {
    session = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('user_session', session);
  }
  return session;
};

const ShareExperiencePage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [images, setImages] = useState([]);
  const [errors, setErrors] = useState({});
  const [destQuery, setDestQuery] = useState('');
  const [destSuggestions, setDestSuggestions] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [userStatus, setUserStatus] = useState({ is_premium: false, ttt_balance: 0 });

  const userSession = getUserSession();
  const API = process.env.REACT_APP_BACKEND_URL;

  useEffect(() => {
    setFormData((prev) => ({ ...prev, language: i18n.language }));
  }, [i18n.language]);

  useEffect(() => {
    // Load minimal status for NavigationBar
    const loadUserStatus = async () => {
      try {
        const res = await axios.get(`${API}/api/credits/balance/${userSession}`);
        setUserStatus({ is_premium: !!res.data.is_premium, ttt_balance: res.data.ttt_balance || 0 });
      } catch (e) {
        setUserStatus({ is_premium: false, ttt_balance: 0 });
      }
    };
    if (userSession) loadUserStatus();
  }, [userSession, API]);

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

  const fetchDestinations = debounce(async (query) => {
    if (!query || query.length < 2) { setDestSuggestions([]); return; }
    setIsSearching(true);
    try {
      const res = await axios.get(`${API}/api/places/autocomplete`, { params: { query, types: 'cities', language: i18n.language } });
      setDestSuggestions(res.data.predictions || []);
    } catch (e) {
      setDestSuggestions([]);
    } finally {
      setIsSearching(false);
    }
  }, 300);

  useEffect(() => {
    setDestQuery(formData.destination);
    fetchDestinations(formData.destination);
  }, [formData.destination]);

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
    if (!formData.title || formData.title.trim().length < 10) newErrors.title = t('error_title_min_10');
    if (!formData.destination || formData.destination.trim().length < 2) newErrors.destination = t('error_destination_required');
    if (!formData.category) newErrors.category = t('error_category_required');
    const wordCount = formData.content.split(/\s+/).filter(w => w).length;
    if (wordCount < 100) newErrors.content = t('error_content_min_100_words', { count: wordCount, required: 100 });
    if (!formData.author_name || formData.author_name.trim().length < 2) newErrors.author_name = t('error_author_name_required');
    if (formData.author_email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.author_email)) newErrors.author_email = t('error_invalid_email');
    setErrors(newErrors);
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
    if (!validateForm()) return;
    setLoading(true);
    try {
      const formDataToSend = new FormData();
      Object.keys(formData).forEach(key => { formDataToSend.append(key, formData[key]); });
      images.forEach((image) => { formDataToSend.append('images', image); });
      const response = await axios.post(`${API}/api/blog/submit`, formDataToSend, { headers: { 'Content-Type': 'multipart/form-data' } });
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

            <div className="form-group" style={{ position: 'relative' }}>
              <label htmlFor="destination">{t('destination')} *</label>
              <div className="relative">
                <input
                  type="text"
                  id="destination"
                  className={errors.destination ? 'error' : ''}
                  value={formData.destination}
                  onChange={(e) => {
                    setFormData({...formData, destination: e.target.value});
                    setShowSuggestions(true);
                    if (errors.destination) setErrors({...errors, destination: null});
                  }}
                  placeholder={t('destination_placeholder')}
                  onFocus={() => setShowSuggestions(true)}
                  onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
                />

                {showSuggestions && (isSearching || destSuggestions.length > 0) && (
                  <div className="absolute z-50 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-60 overflow-y-auto">
                    {isSearching && (
                      <div className="p-3 text-center text-gray-500">{t('search.searching')}</div>
                    )}
                    {destSuggestions.map((s) => (
                      <div key={s.place_id} className="p-3 hover:bg-gray-50 cursor-pointer border-b border-gray-100 last:border-b-0" onClick={() => {
                        const desc = s.description || s.structured_formatting?.main_text;
                        setFormData({ ...formData, destination: desc });
                        setShowSuggestions(false);
                      }}>
                        <div className="flex items-center gap-2">
                          <MapPin className="h-4 w-4 text-gray-400" />
                          <div>
                            <div className="font-medium text-gray-900">{s.structured_formatting?.main_text || s.description}</div>
                            {s.structured_formatting?.secondary_text && (
                              <div className="text-sm text-gray-500">{s.structured_formatting.secondary_text}</div>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                    {!isSearching && destSuggestions.length === 0 && formData.destination && (
                      <div className="p-3 text-center text-gray-500">{t('search.no_results')}</div>
                    )}
                    {destSuggestions.length > 0 && (
                      <div className="p-2 border-t border-gray-100 bg-gray-50 text-center text-xs text-gray-500">{t('world_atlas')}</div>
                    )}
                  </div>
                )}
              </div>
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
                  <input type="file" id="images" accept="image/*" multiple onChange={handleImageChange} style={{display: 'none'}} />
                </label>
              )}
              <div className="image-preview-grid">
                {images.map((image, index) => (
                  <div key={index} className="image-preview">
                    <img src={URL.createObjectURL(image)} alt={`Preview ${index + 1}`} />
                    <button type="button" className="remove-image" onClick={() => removeImage(index)}>×</button>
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
            {loading ? (<><Loader className="h-5 w-5 animate-spin" /><span>{t('submitting')}</span></>) : (<><span>📮 {t('submit_article')}</span></>)}
          </button>

          <p className="disclaimer">{t('moderation_disclaimer')}</p>
        </form>
      </div>

      {/* Bottom Navigation - keep accessible while writing */}
      <NavigationBar userSession={userSession} userStatus={userStatus} />
    </div>
  );
};

export default ShareExperiencePage;
