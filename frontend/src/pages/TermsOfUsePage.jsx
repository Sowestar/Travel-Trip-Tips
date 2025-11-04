import React from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import './LegalPages.css';

const TermsOfUsePage = () => {
  const { i18n } = useTranslation();
  const navigate = useNavigate();
  const { theme } = useTheme();
  const currentLang = i18n.language || 'fr';

  const scrollToSection = (id) => {
    const element = document.getElementById(id);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <div className={`legal-page ${theme}`}>
      <div className="legal-container">
        {/* Back Button */}
        <button className="legal-back-btn" onClick={() => navigate('/')}>
          <ArrowLeft className="h-5 w-5" />
          <span>Retour / Back</span>
        </button>

        {/* Language Navigation */}
        <nav className="legal-lang-nav" aria-label="language-switch">
          <button 
            onClick={() => scrollToSection('fr')} 
            className={currentLang === 'fr' ? 'active' : ''}
          >
            FR
          </button>
          <span>·</span>
          <button 
            onClick={() => scrollToSection('en')}
            className={currentLang === 'en' ? 'active' : ''}
          >
            EN
          </button>
          <span>·</span>
          <button 
            onClick={() => scrollToSection('es')}
            className={currentLang === 'es' ? 'active' : ''}
          >
            ES
          </button>
          <span>·</span>
          <button 
            onClick={() => scrollToSection('de')}
            className={currentLang === 'de' ? 'active' : ''}
          >
            DE
          </button>
        </nav>

        {/* French Section */}
        <section id="fr" lang="fr" className="legal-section">
          <h1>Conditions d'utilisation</h1>
          
          <article>
            <p>
              L'utilisation de l'application TTT implique l'acceptation pleine et entière des présentes 
              conditions d'utilisation.
            </p>
          </article>

          <article>
            <h2>Services proposés</h2>
            <p>
              TTT propose des suggestions d'activités touristiques, des conseils culturels, des informations 
              pratiques et un système de personnalisation basé sur les préférences de l'utilisateur.
            </p>
          </article>

          <article>
            <h2>Comptes et abonnements</h2>
            <p>
              Les utilisateurs gratuits disposent de crédits "TTT" limités, renouvelés chaque mois. Les 
              abonnés Premium bénéficient d'un accès illimité et sans publicité. Les paiements sont gérés 
              via Stripe.
            </p>
          </article>

          <article>
            <h2>Publicité et affiliation</h2>
            <p>
              TTT peut afficher des publicités (Google AdSense) et contenir des liens affiliés (GetYourGuide, 
              Viator, Klook). Ces liens peuvent générer une commission sans coût supplémentaire pour l'utilisateur.
            </p>
          </article>

          <article>
            <h2>Responsabilité</h2>
            <p>
              TTT ne garantit pas la disponibilité ou l'exactitude des activités suggérées. L'utilisateur 
              reste responsable de ses choix et de la vérification des informations auprès des prestataires.
            </p>
          </article>
        </section>

        {/* English Section */}
        <section id="en" lang="en" className="legal-section">
          <h1>Terms of Use</h1>
          
          <article>
            <p>
              Using the TTT application implies full acceptance of these terms.
            </p>
          </article>

          <article>
            <h2>Services provided</h2>
            <p>
              TTT offers travel recommendations, cultural advice, practical tips, and a personalized system 
              based on user preferences.
            </p>
          </article>

          <article>
            <h2>Accounts & subscriptions</h2>
            <p>
              Free users receive a limited number of "TTT credits", renewed monthly. Premium subscribers 
              enjoy unlimited and ad-free access. Payments are processed via Stripe.
            </p>
          </article>

          <article>
            <h2>Advertising & affiliation</h2>
            <p>
              TTT may display ads (Google AdSense) and affiliate links (GetYourGuide, Viator, Klook). Some 
              links may generate commissions at no extra cost to the user.
            </p>
          </article>

          <article>
            <h2>Liability</h2>
            <p>
              TTT does not guarantee the accuracy or availability of suggested activities. Users are 
              responsible for verifying information before booking.
            </p>
          </article>
        </section>

        {/* Spanish Section */}
        <section id="es" lang="es" className="legal-section">
          <h1>Condiciones de uso</h1>
          
          <article>
            <p>
              El uso de la aplicación TTT implica la aceptación total de las presentes condiciones.
            </p>
          </article>

          <article>
            <h2>Servicios ofrecidos</h2>
            <p>
              TTT ofrece recomendaciones turísticas, consejos culturales y un sistema personalizado según 
              las preferencias del usuario.
            </p>
          </article>

          <article>
            <h2>Cuentas y suscripciones</h2>
            <p>
              Los usuarios gratuitos tienen créditos "TTT" limitados, renovados mensualmente. Los usuarios 
              Premium disfrutan de acceso ilimitado y sin anuncios. Los pagos se gestionan a través de Stripe.
            </p>
          </article>

          <article>
            <h2>Publicidad y afiliación</h2>
            <p>
              TTT puede mostrar anuncios (Google AdSense) y enlaces de afiliados (GetYourGuide, Viator, Klook). 
              Algunos enlaces pueden generar comisiones sin coste adicional.
            </p>
          </article>

          <article>
            <h2>Responsabilidad</h2>
            <p>
              TTT no garantiza la disponibilidad o exactitud de las actividades sugeridas.
            </p>
          </article>
        </section>

        {/* German Section */}
        <section id="de" lang="de" className="legal-section">
          <h1>Nutzungsbedingungen</h1>
          
          <article>
            <p>
              Die Nutzung der TTT-App bedeutet die vollständige Zustimmung zu diesen Bedingungen.
            </p>
          </article>

          <article>
            <h2>Angebotene Dienste</h2>
            <p>
              TTT bietet touristische Empfehlungen, kulturelle Ratschläge und ein personalisiertes System 
              auf Grundlage der Benutzerpräferenzen.
            </p>
          </article>

          <article>
            <h2>Konten & Abonnements</h2>
            <p>
              Kostenlose Benutzer haben eine begrenzte Anzahl an "TTT-Credits", die monatlich erneuert werden. 
              Premium-Abonnenten genießen unbegrenzten und werbefreien Zugriff. Zahlungen erfolgen über Stripe.
            </p>
          </article>

          <article>
            <h2>Werbung & Partnerprogramme</h2>
            <p>
              TTT kann Werbung (Google AdSense) anzeigen und Affiliate-Links enthalten (GetYourGuide, Viator, 
              Klook). Diese Links können Provisionen generieren.
            </p>
          </article>

          <article>
            <h2>Haftung</h2>
            <p>
              TTT übernimmt keine Gewähr für die Verfügbarkeit oder Genauigkeit der vorgeschlagenen Aktivitäten.
            </p>
          </article>
        </section>

        {/* Footer */}
        <footer className="legal-footer">
          <p>
            <strong>Contact légal :</strong> <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
          </p>
          <p className="legal-update-date">
            Dernière mise à jour : {new Date().toLocaleDateString('fr-FR', { 
              year: 'numeric', 
              month: 'long', 
              day: 'numeric' 
            })}
          </p>
        </footer>
      </div>
    </div>
  );
};

export default TermsOfUsePage;
