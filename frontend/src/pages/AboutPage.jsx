import React from 'react';
import { Link } from 'react-router-dom';
import { Users, Globe, Heart, MapPin, Mail, ArrowLeft } from 'lucide-react';
import SEOHead from '../components/SEOHead';
import { useFeedback } from '../contexts/FeedbackContext';

/**
 * AboutPage - Company and editorial mission page
 * Required for AdSense compliance - INDEXABLE
 */
const AboutPage = () => {
  const { openFeedbackModal } = useFeedback();

  return (
    <div className="min-h-screen bg-gray-50">
      <SEOHead 
        title="À propos de Travel Trip N Tips | Notre Mission"
        description="Découvrez l'équipe derrière Travel Trip N Tips, notre mission éditoriale et notre engagement pour vous offrir les meilleurs conseils de voyage personnalisés."
        noIndex={false}
      />
      
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-16">
        <div className="max-w-4xl mx-auto px-4">
          <Link to="/" className="inline-flex items-center gap-2 text-blue-100 hover:text-white mb-6 transition-colors">
            <ArrowLeft className="h-4 w-4" />
            Retour à l'accueil
          </Link>
          <h1 className="text-4xl md:text-5xl font-bold mb-4">À propos de Travel Trip N Tips</h1>
          <p className="text-xl text-blue-100">
            Votre partenaire de voyage intelligent et personnalisé
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-12">
        
        {/* Mission Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Globe className="h-8 w-8 text-blue-600" />
            <h2 className="text-2xl font-bold text-gray-900">Notre Mission</h2>
          </div>
          <div className="prose prose-lg max-w-none text-gray-700">
            <p>
              Travel Trip N Tips (TTT) est né d'une passion commune pour le voyage et d'une frustration 
              partagée : celle de passer des heures à chercher des informations sur les destinations, 
              souvent pour tomber sur les mêmes recommandations génériques que tout le monde.
            </p>
            <p>
              Notre mission est simple : <strong>rendre la planification de voyage plus personnelle, 
              plus authentique et plus efficace</strong>. Nous croyons que chaque voyageur est unique, 
              et que ses expériences de voyage devraient l'être aussi.
            </p>
            <p>
              Lancé en 2024, TTT combine technologie intelligente et expertise humaine pour créer 
              des recommandations de voyage qui correspondent vraiment à vos envies, votre budget 
              et votre style de voyage.
            </p>
          </div>
        </section>

        {/* What We Offer Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <MapPin className="h-8 w-8 text-green-600" />
            <h2 className="text-2xl font-bold text-gray-900">Ce que nous offrons</h2>
          </div>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">🎯 Planification Personnalisée</h3>
              <p className="text-gray-600">
                Notre outil analyse vos préférences pour générer des itinéraires sur mesure. 
                Culture, gastronomie, nature, shopping, vie nocturne — nous adaptons nos suggestions 
                à ce qui vous passionne vraiment.
              </p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">📝 Contenu Éditorial de Qualité</h3>
              <p className="text-gray-600">
                Notre blog voyage propose des articles approfondis, des guides de destinations 
                détaillés et des conseils pratiques rédigés par des passionnés de voyage.
              </p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">🌍 Couverture Mondiale</h3>
              <p className="text-gray-600">
                De Paris à Tokyo, de New York à Bali, nous couvrons des milliers de destinations 
                à travers le monde pour vous aider à explorer chaque recoin de la planète.
              </p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
              <h3 className="font-semibold text-lg mb-3 text-gray-900">💡 Conseils d'Initiés</h3>
              <p className="text-gray-600">
                Découvrez des adresses secrètes, des bons plans locaux et des astuces que 
                vous ne trouverez pas dans les guides traditionnels.
              </p>
            </div>
          </div>
        </section>

        {/* Team Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Users className="h-8 w-8 text-purple-600" />
            <h2 className="text-2xl font-bold text-gray-900">Notre Équipe</h2>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
            <p className="text-gray-700 mb-4">
              Travel Trip N Tips est porté par une équipe passionnée de voyageurs, développeurs 
              et rédacteurs basés en France. Nous avons collectivement visité plus de 50 pays 
              et nous mettons cette expérience au service de nos utilisateurs.
            </p>
            <p className="text-gray-700 mb-4">
              Notre équipe éditoriale est composée de journalistes voyage, de blogueurs expérimentés 
              et de locals qui partagent leur connaissance intime de leurs régions.
            </p>
            <p className="text-gray-700">
              Chaque article publié sur notre blog est vérifié pour son exactitude et son utilité, 
              car nous savons qu'une information fiable peut faire toute la différence dans 
              la réussite d'un voyage.
            </p>
          </div>
        </section>

        {/* Values Section */}
        <section className="mb-12">
          <div className="flex items-center gap-3 mb-6">
            <Heart className="h-8 w-8 text-red-500" />
            <h2 className="text-2xl font-bold text-gray-900">Nos Valeurs</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="text-center p-6 bg-blue-50 rounded-xl">
              <div className="text-3xl mb-3">🎯</div>
              <h3 className="font-semibold mb-2">Authenticité</h3>
              <p className="text-sm text-gray-600">
                Nous privilégions les expériences locales et authentiques aux attractions touristiques standardisées.
              </p>
            </div>
            <div className="text-center p-6 bg-green-50 rounded-xl">
              <div className="text-3xl mb-3">🌱</div>
              <h3 className="font-semibold mb-2">Responsabilité</h3>
              <p className="text-sm text-gray-600">
                Nous encourageons un tourisme respectueux des cultures locales et de l'environnement.
              </p>
            </div>
            <div className="text-center p-6 bg-purple-50 rounded-xl">
              <div className="text-3xl mb-3">💡</div>
              <h3 className="font-semibold mb-2">Innovation</h3>
              <p className="text-sm text-gray-600">
                Nous utilisons la technologie pour simplifier et enrichir l'expérience de planification.
              </p>
            </div>
          </div>
        </section>

        {/* Contact CTA - Opens Feedback Modal */}
        <section className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white p-8 rounded-2xl text-center">
          <h2 className="text-2xl font-bold mb-4">Une question ? Un partenariat ?</h2>
          <p className="mb-6 text-blue-100">
            Nous serions ravis d'échanger avec vous. N'hésitez pas à nous contacter.
          </p>
          <button 
            onClick={openFeedbackModal}
            className="inline-flex items-center gap-2 bg-white text-blue-600 px-6 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-colors"
            data-testid="about-contact-btn"
          >
            <Mail className="h-5 w-5" />
            Nous contacter
          </button>
        </section>

      </main>

      {/* Footer Links */}
      <footer className="bg-white border-t border-gray-200 py-8">
        <div className="max-w-4xl mx-auto px-4 flex flex-wrap justify-center gap-6 text-sm text-gray-600">
          <Link to="/" className="hover:text-blue-600">Accueil</Link>
          <Link to="/blog" className="hover:text-blue-600">Blog</Link>
          <button onClick={openFeedbackModal} className="hover:text-blue-600">Contact</button>
          <Link to="/privacy" className="hover:text-blue-600">Confidentialité</Link>
          <Link to="/terms" className="hover:text-blue-600">CGU</Link>
        </div>
      </footer>
    </div>
  );
};

export default AboutPage;
