import React from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import useTheme from '../hooks/useTheme';
import './LegalPages.css';

const LegalNoticePage = () => {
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
          <h1>Mentions légales</h1>
          
          <article>
            <h2>Éditeur du site / de l'application</h2>
            <p>TTT – Travel Trip & Tips</p>
          </article>

          <article>
            <h2>Contact</h2>
            <address>
              Email : <a href="mailto:support@traveltripntips.com">support@traveltripntips.com</a>
            </address>
          </article>

          <article>
            <h2>Propriété intellectuelle</h2>
            <p>
              Le contenu de ce site et de l'application (textes, images, logos, graphismes) est protégé 
              par le droit d'auteur. Toute reproduction totale ou partielle est interdite sans autorisation écrite.
            </p>
          </article>

          <article>
            <h2>Responsabilité</h2>
            <p>
              TTT ne peut être tenue responsable des erreurs ou omissions dans les informations affichées, 
              ni de l'utilisation faite des données et services proposés.
            </p>
          </article>

          <article>
            <h2>Données personnelles</h2>
            <p>
              Conformément au RGPD, l'utilisateur dispose d'un droit d'accès, de rectification et de 
              suppression de ses données via l'adresse : 
              <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>
        </section>

        {/* English Section */}
        <section id="en" lang="en" className="legal-section">
          <h1>Legal Notice</h1>
          
          <article>
            <h2>Publisher</h2>
            <p>TTT – Travel Trip & Tips</p>
          </article>

          <article>
            <h2>Contact</h2>
            <address>
              Email: <a href="mailto:support@traveltripntips.com">support@traveltripntips.com</a>
            </address>
          </article>

          <article>
            <h2>Intellectual Property</h2>
            <p>
              All content (text, images, logos, graphics) is protected by copyright. Any reproduction, 
              even partial, without prior authorization is strictly prohibited.
            </p>
          </article>

          <article>
            <h2>Liability</h2>
            <p>
              TTT is not responsible for errors or omissions in the information provided or for any use 
              of the data and services offered.
            </p>
          </article>

          <article>
            <h2>Personal Data</h2>
            <p>
              In compliance with GDPR, users may access, modify, or delete their data by writing to: 
              <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>
        </section>

        {/* Spanish Section */}
        <section id="es" lang="es" className="legal-section">
          <h1>Aviso legal</h1>
          
          <article>
            <h2>Editor</h2>
            <p>TTT – Travel Trip & Tips</p>
          </article>

          <article>
            <h2>Contacto</h2>
            <address>
              Email: <a href="mailto:support@traveltripntips.com">support@traveltripntips.com</a>
            </address>
          </article>

          <article>
            <h2>Propiedad intelectual</h2>
            <p>
              Todo el contenido (textos, imágenes, logotipos, gráficos) está protegido por derechos de 
              autor. Queda prohibida cualquier reproducción total o parcial sin autorización previa.
            </p>
          </article>

          <article>
            <h2>Responsabilidad</h2>
            <p>
              TTT no se hace responsable de los errores u omisiones en la información ni del uso que se 
              haga de los servicios ofrecidos.
            </p>
          </article>

          <article>
            <h2>Datos personales</h2>
            <p>
              De acuerdo con el RGPD, el usuario puede acceder, rectificar o eliminar sus datos enviando 
              un correo a: <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a>
            </p>
          </article>
        </section>

        {/* German Section */}
        <section id="de" lang="de" className="legal-section">
          <h1>Impressum</h1>
          
          <article>
            <h2>Herausgeber</h2>
            <p>TTT – Travel Trip & Tips</p>
          </article>

          <article>
            <h2>Kontakt</h2>
            <address>
              Email: <a href="mailto:support@traveltripntips.com">support@traveltripntips.com</a>
            </address>
          </article>

          <article>
            <h2>Urheberrecht</h2>
            <p>
              Alle Inhalte (Texte, Bilder, Logos, Grafiken) sind urheberrechtlich geschützt. Jede teilweise 
              oder vollständige Vervielfältigung ist ohne vorherige Genehmigung untersagt.
            </p>
          </article>

          <article>
            <h2>Haftungsausschluss</h2>
            <p>
              TTT übernimmt keine Haftung für Fehler oder Auslassungen in den bereitgestellten Informationen 
              oder für die Nutzung der angebotenen Dienste.
            </p>
          </article>

          <article>
            <h2>Datenschutz</h2>
            <p>
              Gemäß DSGVO kann der Nutzer seine Daten einsehen, berichtigen oder löschen lassen, indem er 
              eine E-Mail an <a href="mailto:legal@traveltripntips.com">legal@traveltripntips.com</a> sendet.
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

export default LegalNoticePage;
