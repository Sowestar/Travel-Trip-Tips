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
            
            # Get images info and display inline
            images = submission.get('images', [])
            images_html = ""
            if images:
                images_html = "<div style='margin:20px 0;'><h3 style='color:#333;border-bottom:1px solid #ddd;padding-bottom:8px;'>📷 Images de l'article :</h3>"
                images_html += "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:15px;margin-top:15px;'>"
                for idx, img_url in enumerate(images, 1):
                    images_html += f"""
                    <div style='border:2px solid #e0e0e0;border-radius:8px;overflow:hidden;'>
                        <img src='{img_url}' alt='Image {idx}' style='width:100%;height:200px;object-fit:cover;display:block;'/>
                        <div style='padding:8px;background:#f8f9fa;text-align:center;'>
                            <small style='color:#666;'>Image {idx}</small>
                        </div>
                    </div>
                    """
                images_html += "</div></div>"
            
            # Word count
            word_count = len(content.split())
            
            # Create HTML email with FULL content
            html_content = f"""
            <div style="font-family:sans-serif;padding:20px;max-width:700px;margin:auto;background:#fff;border:1px solid #eee;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,0.1);">
                <h2 style="color:#5C3AFF;border-bottom:2px solid #5C3AFF;padding-bottom:10px;">🧠 Nouvelle publication à modérer</h2>
                
                <div style="background:#f8f9fa;padding:15px;border-radius:8px;margin:15px 0;">
                    <table style="width:100%;border-collapse:collapse;">
                        <tr>
                            <td style="padding:8px;font-weight:bold;width:140px;">📝 Titre :</td>
                            <td style="padding:8px;">{title}</td>
                        </tr>
                        <tr>
                            <td style="padding:8px;font-weight:bold;">👤 Auteur :</td>
                            <td style="padding:8px;">{author}</td>
                        </tr>
                        <tr>
                            <td style="padding:8px;font-weight:bold;">🌍 Destination :</td>
                            <td style="padding:8px;">{destination}</td>
                        </tr>
                        <tr>
                            <td style="padding:8px;font-weight:bold;">🏷️ Catégorie :</td>
                            <td style="padding:8px;text-transform:capitalize;">{category}</td>
                        </tr>
                        <tr>
                            <td style="padding:8px;font-weight:bold;">🌐 Langue :</td>
                            <td style="padding:8px;">{language.upper()}</td>
                        </tr>
                        <tr>
                            <td style="padding:8px;font-weight:bold;">📊 Mots :</td>
                            <td style="padding:8px;">{word_count} mots</td>
                        </tr>
                        <tr>
                            <td style="padding:8px;font-weight:bold;">🧠 Confiance IA :</td>
                            <td style="padding:8px;">
                                <span style="color:{self._get_confidence_color(confidence)}; font-weight:bold; font-size:18px;">
                                    {confidence}%
                                </span>
                            </td>
                        </tr>
                    </table>
                </div>
                
                {images_html}
                
                <div style="margin:20px 0;">
                    <h3 style="color:#333;border-bottom:1px solid #ddd;padding-bottom:8px;">📄 Contenu complet de l'article :</h3>
                    <div style="background:#fff;padding:20px;border:1px solid #e0e0e0;border-radius:8px;line-height:1.8;color:#333;max-height:500px;overflow-y:auto;">
                        {content.replace(chr(10), '<br>')}
                    </div>
                </div>
                
                <hr style="border:none;border-top:2px solid #eee;margin:25px 0;"/>
                
                <p style="font-size:16px;font-weight:bold;color:#333;">🔧 Actions de modération :</p>
                <div style="text-align:center;margin:20px 0;">
                    <a href="{approve_url}" style="display:inline-block;padding:14px 28px;background:#28a745;color:#fff;border-radius:8px;text-decoration:none;margin:8px;font-weight:600;box-shadow:0 2px 4px rgba(0,0,0,0.1);">
                        ✅ Approuver et Publier
                    </a>
                    <a href="{reject_url}" style="display:inline-block;padding:14px 28px;background:#dc3545;color:#fff;border-radius:8px;text-decoration:none;margin:8px;font-weight:600;box-shadow:0 2px 4px rgba(0,0,0,0.1);">
                        ⛔ Rejeter l'Article
                    </a>
                </div>
                
                <hr style="border:none;border-top:1px solid #eee;margin:20px 0;"/>
                
                <div style="text-align:center;padding:15px;background:#f8f9fa;border-radius:8px;">
                    <small style="color:#666;font-size:12px;">
                        TTT Community Blog | Article ID: <code style="background:#e9ecef;padding:2px 6px;border-radius:3px;font-family:monospace;">{article_id}</code>
                    </small>
                </div>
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
