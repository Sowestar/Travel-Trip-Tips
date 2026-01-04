import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Mail, MapPin, Send, ArrowLeft, CheckCircle } from 'lucide-react';
import axios from 'axios';
import SEOHead from '../components/SEOHead';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Textarea } from '../components/ui/textarea';
import { toast } from 'sonner';

const API = process.env.REACT_APP_BACKEND_URL;

/**
 * ContactPage - Contact form and information
 * Required for AdSense compliance
 */
const ContactPage = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: ''
  });
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.name || !formData.email || !formData.message) {
      toast.error('Veuillez remplir tous les champs obligatoires');
      return;
    }

    setSending(true);
    
    try {
      // Send contact form to backend
      await axios.post(`${API}/api/contact`, formData);
      setSent(true);
      toast.success('Votre message a été envoyé avec succès !');
      setFormData({ name: '', email: '', subject: '', message: '' });
    } catch (error) {
      console.error('Error sending contact form:', error);
      toast.error('Erreur lors de l\'envoi. Veuillez réessayer ou nous contacter par email.');
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <SEOHead 
        title="Contact | Travel Trip N Tips"
        description="Contactez l'équipe Travel Trip N Tips pour toute question, suggestion ou partenariat. Nous sommes à votre écoute."
        noIndex={false}
      />
      
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-16">
        <div className="max-w-4xl mx-auto px-4">
          <Link to="/" className="inline-flex items-center gap-2 text-blue-100 hover:text-white mb-6 transition-colors">
            <ArrowLeft className="h-4 w-4" />
            Retour à l'accueil
          </Link>
          <h1 className="text-4xl md:text-5xl font-bold mb-4">Contactez-nous</h1>
          <p className="text-xl text-blue-100">
            Une question ? Une suggestion ? Nous sommes à votre écoute.
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-12">
        <div className="grid md:grid-cols-2 gap-12">
          
          {/* Contact Information */}
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Informations de contact</h2>
            
            <div className="space-y-6">
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center flex-shrink-0">
                  <Mail className="h-6 w-6 text-blue-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Email</h3>
                  <a 
                    href="mailto:contact@traveltripntips.com" 
                    className="text-blue-600 hover:text-blue-700"
                  >
                    contact@traveltripntips.com
                  </a>
                  <p className="text-sm text-gray-500 mt-1">
                    Nous répondons généralement sous 24-48h
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center flex-shrink-0">
                  <MapPin className="h-6 w-6 text-green-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">Localisation</h3>
                  <p className="text-gray-600">
                    Paris, France
                  </p>
                  <p className="text-sm text-gray-500 mt-1">
                    Équipe 100% française
                  </p>
                </div>
              </div>
            </div>

            {/* FAQ Section */}
            <div className="mt-10">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Questions fréquentes</h3>
              <div className="space-y-4">
                <div className="bg-white p-4 rounded-lg shadow-sm">
                  <h4 className="font-medium text-gray-900 mb-2">Proposez-vous des partenariats ?</h4>
                  <p className="text-sm text-gray-600">
                    Oui, nous sommes ouverts aux collaborations avec les acteurs du tourisme. 
                    Contactez-nous pour discuter de vos projets.
                  </p>
                </div>
                <div className="bg-white p-4 rounded-lg shadow-sm">
                  <h4 className="font-medium text-gray-900 mb-2">Comment soumettre un article invité ?</h4>
                  <p className="text-sm text-gray-600">
                    Envoyez-nous votre proposition par email avec un résumé de l'article 
                    et quelques exemples de vos écrits précédents.
                  </p>
                </div>
                <div className="bg-white p-4 rounded-lg shadow-sm">
                  <h4 className="font-medium text-gray-900 mb-2">Signaler une erreur dans un article ?</h4>
                  <p className="text-sm text-gray-600">
                    Nous prenons la qualité de notre contenu très au sérieux. 
                    Signalez toute erreur via le formulaire ci-contre.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Contact Form */}
          <div>
            <div className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Envoyez-nous un message</h2>
              
              {sent ? (
                <div className="text-center py-8">
                  <CheckCircle className="h-16 w-16 text-green-500 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">Message envoyé !</h3>
                  <p className="text-gray-600 mb-6">
                    Merci de nous avoir contactés. Nous vous répondrons dans les plus brefs délais.
                  </p>
                  <Button onClick={() => setSent(false)} variant="outline">
                    Envoyer un autre message
                  </Button>
                </div>
              ) : (
                <form onSubmit={handleSubmit} className="space-y-5">
                  <div>
                    <label htmlFor="name" className="block text-sm font-medium text-gray-700 mb-1">
                      Nom complet <span className="text-red-500">*</span>
                    </label>
                    <Input
                      id="name"
                      name="name"
                      type="text"
                      value={formData.name}
                      onChange={handleChange}
                      placeholder="Votre nom"
                      required
                      data-testid="contact-name"
                    />
                  </div>

                  <div>
                    <label htmlFor="email" className="block text-sm font-medium text-gray-700 mb-1">
                      Email <span className="text-red-500">*</span>
                    </label>
                    <Input
                      id="email"
                      name="email"
                      type="email"
                      value={formData.email}
                      onChange={handleChange}
                      placeholder="votre@email.com"
                      required
                      data-testid="contact-email"
                    />
                  </div>

                  <div>
                    <label htmlFor="subject" className="block text-sm font-medium text-gray-700 mb-1">
                      Sujet
                    </label>
                    <Input
                      id="subject"
                      name="subject"
                      type="text"
                      value={formData.subject}
                      onChange={handleChange}
                      placeholder="Le sujet de votre message"
                      data-testid="contact-subject"
                    />
                  </div>

                  <div>
                    <label htmlFor="message" className="block text-sm font-medium text-gray-700 mb-1">
                      Message <span className="text-red-500">*</span>
                    </label>
                    <Textarea
                      id="message"
                      name="message"
                      value={formData.message}
                      onChange={handleChange}
                      placeholder="Écrivez votre message ici..."
                      rows={5}
                      required
                      data-testid="contact-message"
                    />
                  </div>

                  <Button 
                    type="submit" 
                    className="w-full" 
                    disabled={sending}
                    data-testid="contact-submit"
                  >
                    {sending ? (
                      <span className="flex items-center gap-2">
                        <span className="animate-spin">⏳</span> Envoi en cours...
                      </span>
                    ) : (
                      <span className="flex items-center gap-2">
                        <Send className="h-4 w-4" /> Envoyer le message
                      </span>
                    )}
                  </Button>
                </form>
              )}
            </div>
          </div>

        </div>
      </main>

      {/* Footer Links */}
      <footer className="bg-white border-t border-gray-200 py-8 mt-12">
        <div className="max-w-4xl mx-auto px-4 flex flex-wrap justify-center gap-6 text-sm text-gray-600">
          <Link to="/" className="hover:text-blue-600">Accueil</Link>
          <Link to="/about" className="hover:text-blue-600">À propos</Link>
          <Link to="/blog" className="hover:text-blue-600">Blog</Link>
          <Link to="/privacy" className="hover:text-blue-600">Confidentialité</Link>
          <Link to="/terms" className="hover:text-blue-600">CGU</Link>
        </div>
      </footer>
    </div>
  );
};

export default ContactPage;
