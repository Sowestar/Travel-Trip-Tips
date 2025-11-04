import React from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import './LegalPages.css';

const PrivacyPolicyPage = () => {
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
          <h1>Politique de confidentialité</h1>
          
          <article>
            <h2>Collecte des données</h2>
            <p>
              TTT collecte les données suivantes :
            </p>
            <ul>
              <li>Session utilisateur (ID de session anonyme)</li>
              <li>Préférences de voyage et centres d'intérêt</li>
              <li>Historique des recherches</li>
              <li>Données de paiement (gérées via Stripe, non stockées sur nos serveurs)</li>
            </ul>
          </article>

          <article>
            <h2>Utilisation des données</h2>
            <p>
              Les données sont utilisées pour :
            </p>
            <ul>
              <li>Personnaliser les recommandations de voyage</li>
              <li>Améliorer nos services</li>
              <li>Gérer les abonnements et crédits TTT</li>
              <li>Respecter nos obligations légales</li>
            </ul>
          </article>

          <article>
            <h2>Cookies et publicité</h2>
            <p>
              TTT utilise :
            </p>
            <ul>
              <li>Cookies essentiels pour le fonctionnement du site</li>
              <li>Google AdSense pour afficher des publicités personnalisées (avec consentement)</li>
              <li>Cookies d'analyse pour améliorer l'expérience utilisateur</li>
            </ul>
            <p>
              Vous pouvez gérer vos préférences de cookies dans les paramètres de l'application.
            </p>
          </article>

          <article>
            <h2>Vos droits (RGPD)</h2>
            <p>
              Conformément au Règlement Général sur la Protection des Données (RGPD), vous disposez des droits suivants :
            </p>
            <ul>
              <li><strong>Droit d'accès :</strong> consulter vos données personnelles</li>
              <li><strong>Droit de rectification :</strong> corriger vos données</li>
              <li><strong>Droit à l'effacement :</strong> supprimer vos données</li>
              <li><strong>Droit à la portabilité :</strong> récupérer vos données</li>
              <li><strong>Droit d'opposition :</strong> refuser le traitement de vos données</li>
            </ul>
            <p>
              Pour exercer ces droits, contactez-nous à : 
              <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>

          <article>
            <h2>Partage des données</h2>
            <p>
              TTT ne vend pas vos données personnelles. Nous partageons uniquement les données nécessaires avec :
            </p>
            <ul>
              <li>Stripe (traitement des paiements)</li>
              <li>Google AdSense (publicités personnalisées avec consentement)</li>
              <li>Nos partenaires affiliés (GetYourGuide, Viator, Klook) uniquement si vous cliquez sur leurs liens</li>
            </ul>
          </article>

          <article>
            <h2>Sécurité</h2>
            <p>
              TTT met en œuvre des mesures de sécurité techniques et organisationnelles pour protéger vos 
              données contre tout accès non autorisé, modification, divulgation ou destruction.
            </p>
          </article>
        </section>

        {/* English Section */}
        <section id="en" lang="en" className="legal-section">
          <h1>Privacy Policy</h1>
          
          <article>
            <h2>Data Collection</h2>
            <p>
              TTT collects the following data:
            </p>
            <ul>
              <li>User session (anonymous session ID)</li>
              <li>Travel preferences and interests</li>
              <li>Search history</li>
              <li>Payment data (processed via Stripe, not stored on our servers)</li>
            </ul>
          </article>

          <article>
            <h2>Data Usage</h2>
            <p>
              Data is used to:
            </p>
            <ul>
              <li>Personalize travel recommendations</li>
              <li>Improve our services</li>
              <li>Manage subscriptions and TTT credits</li>
              <li>Comply with legal obligations</li>
            </ul>
          </article>

          <article>
            <h2>Cookies & Advertising</h2>
            <p>
              TTT uses:
            </p>
            <ul>
              <li>Essential cookies for site functionality</li>
              <li>Google AdSense for personalized ads (with consent)</li>
              <li>Analytics cookies to improve user experience</li>
            </ul>
            <p>
              You can manage your cookie preferences in the app settings.
            </p>
          </article>

          <article>
            <h2>Your Rights (GDPR)</h2>
            <p>
              Under the General Data Protection Regulation (GDPR), you have the following rights:
            </p>
            <ul>
              <li><strong>Right of access:</strong> view your personal data</li>
              <li><strong>Right to rectification:</strong> correct your data</li>
              <li><strong>Right to erasure:</strong> delete your data</li>
              <li><strong>Right to data portability:</strong> retrieve your data</li>
              <li><strong>Right to object:</strong> refuse data processing</li>
            </ul>
            <p>
              To exercise these rights, contact us at: 
              <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>

          <article>
            <h2>Data Sharing</h2>
            <p>
              TTT does not sell your personal data. We only share necessary data with:
            </p>
            <ul>
              <li>Stripe (payment processing)</li>
              <li>Google AdSense (personalized ads with consent)</li>
              <li>Our affiliate partners (GetYourGuide, Viator, Klook) only if you click their links</li>
            </ul>
          </article>

          <article>
            <h2>Security</h2>
            <p>
              TTT implements technical and organizational security measures to protect your data against 
              unauthorized access, modification, disclosure, or destruction.
            </p>
          </article>
        </section>

        {/* Spanish Section */}
        <section id="es" lang="es" className="legal-section">
          <h1>Política de privacidad</h1>
          
          <article>
            <h2>Recopilación de datos</h2>
            <p>
              TTT recopila los siguientes datos:
            </p>
            <ul>
              <li>Sesión de usuario (ID de sesión anónimo)</li>
              <li>Preferencias de viaje e intereses</li>
              <li>Historial de búsquedas</li>
              <li>Datos de pago (procesados a través de Stripe, no almacenados en nuestros servidores)</li>
            </ul>
          </article>

          <article>
            <h2>Uso de los datos</h2>
            <p>
              Los datos se utilizan para:
            </p>
            <ul>
              <li>Personalizar las recomendaciones de viaje</li>
              <li>Mejorar nuestros servicios</li>
              <li>Gestionar suscripciones y créditos TTT</li>
              <li>Cumplir con obligaciones legales</li>
            </ul>
          </article>

          <article>
            <h2>Cookies y publicidad</h2>
            <p>
              TTT utiliza:
            </p>
            <ul>
              <li>Cookies esenciales para el funcionamiento del sitio</li>
              <li>Google AdSense para anuncios personalizados (con consentimiento)</li>
              <li>Cookies de análisis para mejorar la experiencia del usuario</li>
            </ul>
            <p>
              Puede gestionar sus preferencias de cookies en la configuración de la aplicación.
            </p>
          </article>

          <article>
            <h2>Sus derechos (RGPD)</h2>
            <p>
              Según el Reglamento General de Protección de Datos (RGPD), tiene los siguientes derechos:
            </p>
            <ul>
              <li><strong>Derecho de acceso:</strong> consultar sus datos personales</li>
              <li><strong>Derecho de rectificación:</strong> corregir sus datos</li>
              <li><strong>Derecho al olvido:</strong> eliminar sus datos</li>
              <li><strong>Derecho a la portabilidad:</strong> recuperar sus datos</li>
              <li><strong>Derecho de oposición:</strong> rechazar el tratamiento de sus datos</li>
            </ul>
            <p>
              Para ejercer estos derechos, contáctenos en: 
              <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>

          <article>
            <h2>Compartir datos</h2>
            <p>
              TTT no vende sus datos personales. Solo compartimos los datos necesarios con:
            </p>
            <ul>
              <li>Stripe (procesamiento de pagos)</li>
              <li>Google AdSense (anuncios personalizados con consentimiento)</li>
              <li>Nuestros socios afiliados (GetYourGuide, Viator, Klook) solo si hace clic en sus enlaces</li>
            </ul>
          </article>

          <article>
            <h2>Seguridad</h2>
            <p>
              TTT implementa medidas de seguridad técnicas y organizativas para proteger sus datos contra 
              acceso no autorizado, modificación, divulgación o destrucción.
            </p>
          </article>
        </section>

        {/* German Section */}
        <section id="de" lang="de" className="legal-section">
          <h1>Datenschutzerklärung</h1>
          
          <article>
            <h2>Datenerhebung</h2>
            <p>
              TTT sammelt folgende Daten:
            </p>
            <ul>
              <li>Benutzersitzung (anonyme Sitzungs-ID)</li>
              <li>Reisepräferenzen und Interessen</li>
              <li>Suchverlauf</li>
              <li>Zahlungsdaten (über Stripe verarbeitet, nicht auf unseren Servern gespeichert)</li>
            </ul>
          </article>

          <article>
            <h2>Datennutzung</h2>
            <p>
              Die Daten werden verwendet, um:
            </p>
            <ul>
              <li>Reiseempfehlungen zu personalisieren</li>
              <li>Unsere Dienste zu verbessern</li>
              <li>Abonnements und TTT-Credits zu verwalten</li>
              <li>Gesetzliche Verpflichtungen zu erfüllen</li>
            </ul>
          </article>

          <article>
            <h2>Cookies & Werbung</h2>
            <p>
              TTT verwendet:
            </p>
            <ul>
              <li>Essentielle Cookies für die Funktionalität der Website</li>
              <li>Google AdSense für personalisierte Werbung (mit Zustimmung)</li>
              <li>Analyse-Cookies zur Verbesserung der Benutzererfahrung</li>
            </ul>
            <p>
              Sie können Ihre Cookie-Einstellungen in den App-Einstellungen verwalten.
            </p>
          </article>

          <article>
            <h2>Ihre Rechte (DSGVO)</h2>
            <p>
              Gemäß der Datenschutz-Grundverordnung (DSGVO) haben Sie folgende Rechte:
            </p>
            <ul>
              <li><strong>Auskunftsrecht:</strong> Ihre personenbezogenen Daten einsehen</li>
              <li><strong>Recht auf Berichtigung:</strong> Ihre Daten korrigieren</li>
              <li><strong>Recht auf Löschung:</strong> Ihre Daten löschen</li>
              <li><strong>Recht auf Datenübertragbarkeit:</strong> Ihre Daten abrufen</li>
              <li><strong>Widerspruchsrecht:</strong> Datenverarbeitung ablehnen</li>
            </ul>
            <p>
              Um diese Rechte auszuüben, kontaktieren Sie uns unter: 
              <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>

          <article>
            <h2>Datenweitergabe</h2>
            <p>
              TTT verkauft Ihre persönlichen Daten nicht. Wir teilen nur notwendige Daten mit:
            </p>
            <ul>
              <li>Stripe (Zahlungsabwicklung)</li>
              <li>Google AdSense (personalisierte Werbung mit Zustimmung)</li>
              <li>Unseren Affiliate-Partnern (GetYourGuide, Viator, Klook) nur, wenn Sie auf deren Links klicken</li>
            </ul>
          </article>

          <article>
            <h2>Sicherheit</h2>
            <p>
              TTT setzt technische und organisatorische Sicherheitsmaßnahmen um, um Ihre Daten vor unbefugtem 
              Zugriff, Änderung, Offenlegung oder Zerstörung zu schützen.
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

export default PrivacyPolicyPage;
