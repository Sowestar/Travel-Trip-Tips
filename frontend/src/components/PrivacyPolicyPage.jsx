import React from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';

const PrivacyPolicyPage = () => {
  const { t, i18n } = useTranslation();
  const navigate = useNavigate();
  const currentLanguage = i18n.language || 'fr';

  return (
    <div className="min-h-screen bg-gradient-to-br from-turquoise-50 via-white to-purple-50 p-4 md:p-8">
      <div className="max-w-4xl mx-auto bg-white rounded-2xl shadow-xl p-6 md:p-10">
        {/* Back Button */}
        <button
          onClick={() => navigate(-1)}
          className="flex items-center gap-2 text-turquoise-600 hover:text-turquoise-700 mb-6 transition"
        >
          <ArrowLeft size={20} />
          <span>{t('back')}</span>
        </button>

        {/* Header */}
        <h1 className="text-4xl font-bold text-gray-900 mb-2">
          {currentLanguage === 'fr' && 'Politique de Confidentialité'}
          {currentLanguage === 'en' && 'Privacy Policy'}
          {currentLanguage === 'es' && 'Política de Privacidad'}
          {currentLanguage === 'de' && 'Datenschutzrichtlinie'}
        </h1>
        
        <p className="text-sm text-gray-500 mb-8">
          {currentLanguage === 'fr' && 'Dernière mise à jour : 26 janvier 2025'}
          {currentLanguage === 'en' && 'Last updated: January 26, 2025'}
          {currentLanguage === 'es' && 'Última actualización: 26 de enero de 2025'}
          {currentLanguage === 'de' && 'Letzte Aktualisierung: 26. Januar 2025'}
        </p>

        {/* Content */}
        <div className="prose prose-turquoise max-w-none space-y-6 text-gray-700 leading-relaxed">
          
          {/* Section 1 */}
          <section>
            <h2 className="text-2xl font-semibold text-gray-900 mt-8 mb-4">
              {currentLanguage === 'fr' && '1. Données collectées'}
              {currentLanguage === 'en' && '1. Data Collected'}
              {currentLanguage === 'es' && '1. Datos Recopilados'}
              {currentLanguage === 'de' && '1. Gesammelte Daten'}
            </h2>
            <p>
              {currentLanguage === 'fr' && 'Nous collectons les données suivantes pour améliorer votre expérience sur Travel Trip and Tips :'}
              {currentLanguage === 'en' && 'We collect the following data to improve your experience on Travel Trip and Tips:'}
              {currentLanguage === 'es' && 'Recopilamos los siguientes datos para mejorar su experiencia en Travel Trip and Tips:'}
              {currentLanguage === 'de' && 'Wir sammeln die folgenden Daten, um Ihre Erfahrung bei Travel Trip and Tips zu verbessern:'}
            </p>
            <ul className="list-disc pl-6 space-y-2">
              <li>
                {currentLanguage === 'fr' && 'Session ID : Identifiant unique anonyme pour suivre vos préférences'}
                {currentLanguage === 'en' && 'Session ID: Unique anonymous identifier to track your preferences'}
                {currentLanguage === 'es' && 'ID de sesión: Identificador único anónimo para rastrear sus preferencias'}
                {currentLanguage === 'de' && 'Sitzungs-ID: Eindeutige anonyme Kennung zur Verfolgung Ihrer Präferenzen'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Destinations recherchées et centres d\'intérêt'}
                {currentLanguage === 'en' && 'Destinations searched and interests'}
                {currentLanguage === 'es' && 'Destinos buscados e intereses'}
                {currentLanguage === 'de' && 'Gesuchte Ziele und Interessen'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Informations de paiement (traitées par Stripe de manière sécurisée)'}
                {currentLanguage === 'en' && 'Payment information (securely processed by Stripe)'}
                {currentLanguage === 'es' && 'Información de pago (procesada de forma segura por Stripe)'}
                {currentLanguage === 'de' && 'Zahlungsinformationen (sicher verarbeitet von Stripe)'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Données de navigation (cookies, adresse IP)'}
                {currentLanguage === 'en' && 'Browsing data (cookies, IP address)'}
                {currentLanguage === 'es' && 'Datos de navegación (cookies, dirección IP)'}
                {currentLanguage === 'de' && 'Browsing-Daten (Cookies, IP-Adresse)'}
              </li>
            </ul>
          </section>

          {/* Section 2 */}
          <section>
            <h2 className="text-2xl font-semibold text-gray-900 mt-8 mb-4">
              {currentLanguage === 'fr' && '2. Utilisation des données'}
              {currentLanguage === 'en' && '2. Use of Data'}
              {currentLanguage === 'es' && '2. Uso de Datos'}
              {currentLanguage === 'de' && '2. Verwendung von Daten'}
            </h2>
            <p>
              {currentLanguage === 'fr' && 'Vos données sont utilisées pour :'}
              {currentLanguage === 'en' && 'Your data is used to:'}
              {currentLanguage === 'es' && 'Sus datos se utilizan para:'}
              {currentLanguage === 'de' && 'Ihre Daten werden verwendet für:'}
            </p>
            <ul className="list-disc pl-6 space-y-2">
              <li>
                {currentLanguage === 'fr' && 'Générer des recommandations d\'activités personnalisées'}
                {currentLanguage === 'en' && 'Generate personalized activity recommendations'}
                {currentLanguage === 'es' && 'Generar recomendaciones de actividades personalizadas'}
                {currentLanguage === 'de' && 'Personalisierte Aktivitätsempfehlungen generieren'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Gérer vos crédits TTT et votre abonnement Premium'}
                {currentLanguage === 'en' && 'Manage your TTT credits and Premium subscription'}
                {currentLanguage === 'es' && 'Gestionar sus créditos TTT y suscripción Premium'}
                {currentLanguage === 'de' && 'Ihre TTT-Credits und Premium-Abonnement verwalten'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Améliorer nos services et analyser l\'utilisation de l\'application'}
                {currentLanguage === 'en' && 'Improve our services and analyze application usage'}
                {currentLanguage === 'es' && 'Mejorar nuestros servicios y analizar el uso de la aplicación'}
                {currentLanguage === 'de' && 'Unsere Dienste verbessern und die Anwendungsnutzung analysieren'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Afficher des publicités pertinentes (avec votre consentement)'}
                {currentLanguage === 'en' && 'Display relevant advertisements (with your consent)'}
                {currentLanguage === 'es' && 'Mostrar anuncios relevantes (con su consentimiento)'}
                {currentLanguage === 'de' && 'Relevante Werbung anzeigen (mit Ihrer Zustimmung)'}
              </li>
            </ul>
          </section>

          {/* Section 3 - RGPD */}
          <section>
            <h2 className="text-2xl font-semibold text-gray-900 mt-8 mb-4">
              {currentLanguage === 'fr' && '3. Vos droits (RGPD)'}
              {currentLanguage === 'en' && '3. Your Rights (GDPR)'}
              {currentLanguage === 'es' && '3. Sus Derechos (RGPD)'}
              {currentLanguage === 'de' && '3. Ihre Rechte (DSGVO)'}
            </h2>
            <p>
              {currentLanguage === 'fr' && 'Conformément au RGPD, vous disposez des droits suivants :'}
              {currentLanguage === 'en' && 'In accordance with GDPR, you have the following rights:'}
              {currentLanguage === 'es' && 'De acuerdo con el RGPD, usted tiene los siguientes derechos:'}
              {currentLanguage === 'de' && 'Gemäß DSGVO haben Sie folgende Rechte:'}
            </p>
            <ul className="list-disc pl-6 space-y-2">
              <li>
                {currentLanguage === 'fr' && 'Droit d\'accès : Consulter vos données personnelles'}
                {currentLanguage === 'en' && 'Right of access: View your personal data'}
                {currentLanguage === 'es' && 'Derecho de acceso: Consultar sus datos personales'}
                {currentLanguage === 'de' && 'Zugriffsrecht: Einsicht in Ihre persönlichen Daten'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Droit de rectification : Modifier vos données'}
                {currentLanguage === 'en' && 'Right to rectification: Modify your data'}
                {currentLanguage === 'es' && 'Derecho de rectificación: Modificar sus datos'}
                {currentLanguage === 'de' && 'Recht auf Berichtigung: Ihre Daten ändern'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Droit à l\'effacement : Supprimer vos données'}
                {currentLanguage === 'en' && 'Right to erasure: Delete your data'}
                {currentLanguage === 'es' && 'Derecho al olvido: Eliminar sus datos'}
                {currentLanguage === 'de' && 'Recht auf Löschung: Ihre Daten löschen'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Droit de retirer votre consentement pour les publicités'}
                {currentLanguage === 'en' && 'Right to withdraw consent for advertisements'}
                {currentLanguage === 'es' && 'Derecho a retirar el consentimiento para anuncios'}
                {currentLanguage === 'de' && 'Recht zum Widerruf der Zustimmung für Werbung'}
              </li>
            </ul>
            <p className="mt-4">
              {currentLanguage === 'fr' && `Pour exercer vos droits, contactez-nous à : `}
              {currentLanguage === 'en' && `To exercise your rights, contact us at: `}
              {currentLanguage === 'es' && `Para ejercer sus derechos, contáctenos en: `}
              {currentLanguage === 'de' && `Um Ihre Rechte auszuüben, kontaktieren Sie uns unter: `}
              <a href="mailto:support@traveltripntips.com" className="text-turquoise-600 font-semibold hover:underline">
                support@traveltripntips.com
              </a>
            </p>
          </section>

          {/* Section 4 - Cookies */}
          <section>
            <h2 className="text-2xl font-semibold text-gray-900 mt-8 mb-4">
              {currentLanguage === 'fr' && '4. Cookies et publicités'}
              {currentLanguage === 'en' && '4. Cookies and Advertisements'}
              {currentLanguage === 'es' && '4. Cookies y Publicidad'}
              {currentLanguage === 'de' && '4. Cookies und Werbung'}
            </h2>
            <p>
              {currentLanguage === 'fr' && 'Nous utilisons Google AdSense pour afficher des publicités. Vous pouvez choisir :'}
              {currentLanguage === 'en' && 'We use Google AdSense to display advertisements. You can choose:'}
              {currentLanguage === 'es' && 'Utilizamos Google AdSense para mostrar anuncios. Puede elegir:'}
              {currentLanguage === 'de' && 'Wir verwenden Google AdSense zur Anzeige von Werbung. Sie können wählen:'}
            </p>
            <ul className="list-disc pl-6 space-y-2">
              <li>
                {currentLanguage === 'fr' && '✅ Accepter : Publicités personnalisées avec cookies'}
                {currentLanguage === 'en' && '✅ Accept: Personalized ads with cookies'}
                {currentLanguage === 'es' && '✅ Aceptar: Anuncios personalizados con cookies'}
                {currentLanguage === 'de' && '✅ Akzeptieren: Personalisierte Werbung mit Cookies'}
              </li>
              <li>
                {currentLanguage === 'fr' && '❌ Refuser : Publicités non personnalisées sans cookies'}
                {currentLanguage === 'en' && '❌ Refuse: Non-personalized ads without cookies'}
                {currentLanguage === 'es' && '❌ Rechazar: Anuncios no personalizados sin cookies'}
                {currentLanguage === 'de' && '❌ Ablehnen: Nicht personalisierte Werbung ohne Cookies'}
              </li>
            </ul>
            <p className="mt-4 text-sm italic">
              {currentLanguage === 'fr' && 'Les utilisateurs Premium ne voient aucune publicité.'}
              {currentLanguage === 'en' && 'Premium users see no advertisements.'}
              {currentLanguage === 'es' && 'Los usuarios Premium no ven ningún anuncio.'}
              {currentLanguage === 'de' && 'Premium-Nutzer sehen keine Werbung.'}
            </p>
          </section>

          {/* Section 5 - Sécurité */}
          <section>
            <h2 className="text-2xl font-semibold text-gray-900 mt-8 mb-4">
              {currentLanguage === 'fr' && '5. Sécurité des données'}
              {currentLanguage === 'en' && '5. Data Security'}
              {currentLanguage === 'es' && '5. Seguridad de Datos'}
              {currentLanguage === 'de' && '5. Datensicherheit'}
            </h2>
            <p>
              {currentLanguage === 'fr' && 'Nous prenons la sécurité de vos données très au sérieux :'}
              {currentLanguage === 'en' && 'We take the security of your data very seriously:'}
              {currentLanguage === 'es' && 'Nos tomamos muy en serio la seguridad de sus datos:'}
              {currentLanguage === 'de' && 'Wir nehmen die Sicherheit Ihrer Daten sehr ernst:'}
            </p>
            <ul className="list-disc pl-6 space-y-2">
              <li>
                {currentLanguage === 'fr' && 'Toutes les connexions sont sécurisées via HTTPS'}
                {currentLanguage === 'en' && 'All connections are secured via HTTPS'}
                {currentLanguage === 'es' && 'Todas las conexiones están aseguradas mediante HTTPS'}
                {currentLanguage === 'de' && 'Alle Verbindungen sind über HTTPS gesichert'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Les paiements sont traités par Stripe (PCI-DSS compliant)'}
                {currentLanguage === 'en' && 'Payments are processed by Stripe (PCI-DSS compliant)'}
                {currentLanguage === 'es' && 'Los pagos son procesados por Stripe (compatible con PCI-DSS)'}
                {currentLanguage === 'de' && 'Zahlungen werden von Stripe verarbeitet (PCI-DSS konform)'}
              </li>
              <li>
                {currentLanguage === 'fr' && 'Vos données ne sont jamais vendues à des tiers'}
                {currentLanguage === 'en' && 'Your data is never sold to third parties'}
                {currentLanguage === 'es' && 'Sus datos nunca se venden a terceros'}
                {currentLanguage === 'de' && 'Ihre Daten werden niemals an Dritte verkauft'}
              </li>
            </ul>
          </section>

          {/* Contact */}
          <section className="bg-turquoise-50 p-6 rounded-lg mt-8">
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              {currentLanguage === 'fr' && 'Nous contacter'}
              {currentLanguage === 'en' && 'Contact Us'}
              {currentLanguage === 'es' && 'Contáctenos'}
              {currentLanguage === 'de' && 'Kontaktieren Sie uns'}
            </h3>
            <p>
              {currentLanguage === 'fr' && 'Pour toute question concernant cette politique de confidentialité :'}
              {currentLanguage === 'en' && 'For any questions regarding this privacy policy:'}
              {currentLanguage === 'es' && 'Para cualquier pregunta sobre esta política de privacidad:'}
              {currentLanguage === 'de' && 'Bei Fragen zu dieser Datenschutzrichtlinie:'}
            </p>
            <p className="mt-2">
              <strong>Email:</strong>{' '}
              <a href="mailto:support@traveltripntips.com" className="text-turquoise-600 hover:underline">
                support@traveltripntips.com
              </a>
            </p>
          </section>
        </div>
      </div>
    </div>
  );
};

export default PrivacyPolicyPage;
