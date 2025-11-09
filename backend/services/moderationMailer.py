import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from typing import Dict
from dotenv import load_dotenv

load_dotenv()

class ModerationMailer:
    """Service for sending moderation emails via Zoho SMTP."""
    
    def __init__(self):
        self.smtp_host = os.getenv('ZOHO_SMTP_HOST', 'smtp.zoho.eu')
        self.smtp_port = int(os.getenv('ZOHO_SMTP_PORT', 465))
        self.smtp_user = os.getenv('ZOHO_SMTP_USER')
        self.smtp_password = os.getenv('ZOHO_SMTP_PASSWORD')
        self.sender_email = os.getenv('ZOHO_SENDER_EMAIL', self.smtp_user)
        self.sender_name = os.getenv('ZOHO_SENDER_NAME', 'TTT Modération')
        self.moderator_email = 'feedback@traveltripntips.com'  # Fixed moderator email
        self.moderation_token = os.getenv('MODERATION_TOKEN')
        self.base_url = os.getenv('DEMO_BACKEND_URL', 'https://demobackend.emergentagent.com')
    
    async def send_moderation_email(self, submission: Dict) -> bool:
        """Send moderation email to admin.
        
        Args:
            submission: Dictionary with article submission data
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            article_id = submission.get('id')
            title = submission.get('title', 'Sans titre')
            language = submission.get('language', 'fr')
            destination = submission.get('destination', 'Non spécifié')
            category = submission.get('category', 'Non spécifié')
            content = submission.get('content', '')
            author = submission.get('author', 'Anonyme')
            confidence = submission.get('confidence', 0)
            
            # Generate action URLs
            token = self.moderation_token if self.moderation_token else "NO_TOKEN"
            approve_url = f"{self.base_url}/api/blog/moderation/approve?id={article_id}&token={token}"
            edit_url = f"{self.base_url}/api/blog/moderation/request-edit?id={article_id}&token={token}"
            reject_url = f"{self.base_url}/api/blog/moderation/reject?id={article_id}&token={token}"
            
            # Create HTML email
            html_content = f"""
            <div style="font-family:sans-serif;padding:20px;max-width:600px;margin:auto;background:#fff;border:1px solid #eee;border-radius:10px;">
                <h2 style="color:#5C3AFF;">🧠 Nouvelle publication à modérer</h2>
                <p><b>Titre :</b> {title}</p>
                <p><b>Auteur :</b> {author}</p>
                <p><b>Langue :</b> {language}</p>
                <p><b>Destination :</b> {destination}</p>
                <p><b>Catégorie :</b> {category}</p>
                <p><b>Score de confiance :</b> <span style="color:{self._get_confidence_color(confidence)}; font-weight:bold;">{confidence}%</span></p>
                <hr/>
                <div style="background:#f5f5f5;padding:15px;border-radius:5px;">
                    <p>{content[:400]}...</p>
                    <p><i>🧾 Texte tronqué, voir le contenu complet sur le panel de modération TTT.</i></p>
                </div>
                <hr/>
                <p>🔧 <b>Actions rapides :</b></p>
                <div style="text-align:center;margin:20px 0;">
                    <a href="{approve_url}" style="display:inline-block;padding:12px 24px;background:#28a745;color:#fff;border-radius:6px;text-decoration:none;margin:5px;">✅ Approuver</a>
                    <a href="{edit_url}" style="display:inline-block;padding:12px 24px;background:#ffc107;color:#222;border-radius:6px;text-decoration:none;margin:5px;">✏️ Demander correction</a>
                    <a href="{reject_url}" style="display:inline-block;padding:12px 24px;background:#dc3545;color:#fff;border-radius:6px;text-decoration:none;margin:5px;">⛔ Rejeter</a>
                </div>
                <hr/>
                <small style="color:#666;">TTT Community Blog | ID: {article_id} | {language.upper()}</small>
            </div>
            """
            
            # Create message
            message = MIMEMultipart('alternative')
            message['Subject'] = f"📝 Nouvelle soumission à modérer - {title}"
            message['From'] = formataddr((self.sender_name, self.sender_email))
            message['To'] = self.moderator_email  # Send to feedback@traveltripntips.com
            
            # Attach HTML
            html_part = MIMEText(html_content, 'html')
            message.attach(html_part)
            
            # Send email via Zoho SMTP
            with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, timeout=10) as server:
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.sender_email, [self.moderator_email], message.as_string())
            
            print(f"✅ Moderation email sent successfully for article {article_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error sending moderation email: {str(e)}")
            return False
    
    def _get_confidence_color(self, confidence: int) -> str:
        """Get color based on confidence score."""
        if confidence >= 80:
            return "#28a745"  # Green
        elif confidence >= 50:
            return "#ffc107"  # Yellow
        else:
            return "#dc3545"  # Red

# Singleton instance
moderation_mailer = ModerationMailer()
