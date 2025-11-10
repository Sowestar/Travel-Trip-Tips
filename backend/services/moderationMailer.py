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
            dashboard_url = f"{self.base_url}/api/blog/moderation?token={token}"
            
            # Get images info and display inline with beautiful layout
            images = submission.get('images', [])
            images_html = ""
            if images:
                images_html = """
                <div style="margin:25px 0;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:20px;border-radius:12px;">
                    <h3 style="color:#fff;margin:0 0 15px 0;font-size:18px;text-shadow:0 2px 4px rgba(0,0,0,0.2);">📷 Images de l'article</h3>
                    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:15px;">
                """
                for idx, img_url in enumerate(images, 1):
                    images_html += f"""
                    <div style="background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 4px 12px rgba(0,0,0,0.15);">
                        <a href="{img_url}" target="_blank" style="display:block;">
                            <img src="{img_url}" alt="Image {idx} - Article TTT" width="220" height="220" style="width:100%;max-width:220px;height:220px;object-fit:cover;display:block;border:0;" loading="eager"/>
                        </a>
                        <div style="padding:10px;text-align:center;background:#f8f9fa;">
                            <strong style="color:#5C3AFF;font-size:14px;">Photo {idx}</strong>
                            <br/>
                            <a href="{img_url}" target="_blank" style="font-size:11px;color:#666;text-decoration:none;">Voir en taille réelle →</a>
                        </div>
                    </div>
                    """
                images_html += "</div></div>"
            
            # Word count
            word_count = len(content.split())
            
            # Confidence color badge
            conf_color = self._get_confidence_color(confidence)
            conf_emoji = "🟢" if confidence >= 80 else "🟡" if confidence >= 60 else "🔴"
            
            # Create modern, professional HTML email
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Modération TTT - {title}</title>
            </head>
            <body style="margin:0;padding:20px;background:#f5f7fa;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
                <div style="max-width:750px;margin:0 auto;background:#fff;border-radius:16px;box-shadow:0 8px 24px rgba(0,0,0,0.12);overflow:hidden;">
                    
                    <!-- Header -->
                    <div style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:30px 25px;text-align:center;">
                        <h1 style="color:#fff;margin:0;font-size:28px;font-weight:700;text-shadow:0 2px 4px rgba(0,0,0,0.2);">
                            🧠 Nouvelle Publication à Modérer
                        </h1>
                        <p style="color:rgba(255,255,255,0.9);margin:10px 0 0 0;font-size:16px;">
                            TTT Community Blog
                        </p>
                    </div>
                    
                    <!-- Content -->
                    <div style="padding:30px 25px;">
                        
                        <!-- Quick Stats Banner -->
                        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-bottom:25px;">
                            <div style="background:#e3f2fd;padding:15px;border-radius:10px;text-align:center;border-left:4px solid #2196f3;">
                                <div style="font-size:24px;font-weight:bold;color:#1976d2;">{word_count}</div>
                                <div style="font-size:12px;color:#666;margin-top:5px;">Mots</div>
                            </div>
                            <div style="background:#fff3e0;padding:15px;border-radius:10px;text-align:center;border-left:4px solid #ff9800;">
                                <div style="font-size:24px;font-weight:bold;color:#f57c00;">{language.upper()}</div>
                                <div style="font-size:12px;color:#666;margin-top:5px;">Langue</div>
                            </div>
                            <div style="background:{('#e8f5e9' if confidence >= 80 else '#fff3e0' if confidence >= 60 else '#ffebee')};padding:15px;border-radius:10px;text-align:center;border-left:4px solid {conf_color};">
                                <div style="font-size:24px;font-weight:bold;color:{conf_color};">{conf_emoji} {confidence}%</div>
                                <div style="font-size:12px;color:#666;margin-top:5px;">Confiance IA</div>
                            </div>
                        </div>
                        
                        <!-- Article Details -->
                        <div style="background:#f8f9fa;padding:20px;border-radius:12px;margin-bottom:25px;border:1px solid #e0e0e0;">
                            <table style="width:100%;border-collapse:collapse;">
                                <tr>
                                    <td style="padding:10px 0;border-bottom:1px solid #e0e0e0;">
                                        <strong style="color:#5C3AFF;font-size:14px;">📝 TITRE</strong>
                                        <div style="color:#333;margin-top:5px;font-size:18px;font-weight:600;">{title}</div>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding:10px 0;border-bottom:1px solid #e0e0e0;">
                                        <strong style="color:#5C3AFF;font-size:14px;">👤 AUTEUR</strong>
                                        <div style="color:#333;margin-top:5px;">{author}</div>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding:10px 0;border-bottom:1px solid #e0e0e0;">
                                        <strong style="color:#5C3AFF;font-size:14px;">🌍 DESTINATION</strong>
                                        <div style="color:#333;margin-top:5px;font-size:16px;">{destination}</div>
                                    </td>
                                </tr>
                                <tr>
                                    <td style="padding:10px 0;">
                                        <strong style="color:#5C3AFF;font-size:14px;">🏷️ CATÉGORIE</strong>
                                        <div style="color:#333;margin-top:5px;text-transform:capitalize;font-size:16px;">{category}</div>
                                    </td>
                                </tr>
                            </table>
                        </div>
                        
                        <!-- Images Section -->
                        {images_html}
                        
                        <!-- Content Section -->
                        <div style="margin:25px 0 50px 0;">
                            <h3 style="color:#333;font-size:18px;margin:0 0 15px 0;padding-bottom:10px;border-bottom:2px solid #5C3AFF;">
                                📄 Contenu de l'Article
                            </h3>
                            <div style="background:#fafafa;padding:20px;border-radius:10px;border:1px solid #e0e0e0;max-height:280px;overflow-y:auto;line-height:1.7;color:#333;font-size:14px;word-break:break-word;overflow-wrap:anywhere;">
                                {content.replace(chr(10), '<br><br>')}
                            </div>
                            <p style="text-align:center;color:#999;font-size:12px;margin-top:8px;">
                                ⬆️ Faire défiler pour lire le contenu complet
                            </p>
                        </div>
                        
                        <!-- Clear separator before buttons -->
                        <table role="presentation" width="100%" style="border-collapse:collapse;margin:0 0 10px 0;"><tr><td style="height:20px"></td></tr></table>

                        <div style="text-align:center;margin-bottom:10px;">
                            <a href="{dashboard_url}" style="font-size:13px;color:#5C3AFF;text-decoration:none;">🔐 Ouvrir le tableau de modération</a>
                        </div>
                        
                        <!-- Action Buttons -->
                        <div style="background:linear-gradient(135deg,#e8f5e9 0%,#ffebee 50%,#f3e5f5 100%);padding:35px 25px;border-radius:16px;margin:20px 0;border:3px solid #5C3AFF;position:relative;z-index:1;">
                            <h3 style="text-align:center;color:#333;margin:0 0 25px 0;font-size:22px;font-weight:800;">
                                🔧 Actions de Modération
                            </h3>
                            <p style="text-align:center;color:#666;font-size:14px;margin:0 0 25px 0;">
                                💡 Cliquez sur un bouton pour prendre une décision instantanée
                            </p>
                            <table width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 auto;max-width:500px;">
                                <tr>
                                    <td align="center" style="padding:10px;">
                                        <a href="{approve_url}" style="display:block;background:#28a745;color:#fff !important;text-decoration:none;padding:20px 50px;border-radius:12px;font-weight:800;font-size:17px;box-shadow:0 6px 16px rgba(40,167,69,0.4);border:3px solid #1e7e34;">
                                            ✅ APPROUVER ET PUBLIER
                                        </a>
                                    </td>
                                </tr>
                                <tr>
                                    <td height="15"></td>
                                </tr>
                                <tr>
                                    <td align="center" style="padding:10px;">
                                        <a href="{reject_url}" style="display:block;background:#dc3545;color:#fff !important;text-decoration:none;padding:20px 50px;border-radius:12px;font-weight:800;font-size:17px;box-shadow:0 6px 16px rgba(220,53,69,0.4);border:3px solid #bd2130;">
                                            ⛔ REJETER L'ARTICLE
                                        </a>
                                    </td>
                                </tr>
                            </table>
                        </div>
                        
                    </div>
                    
                    <!-- Footer -->
                    <div style="background:#f8f9fa;padding:20px 25px;border-top:1px solid #e0e0e0;text-align:center;">
                        <p style="margin:0;color:#666;font-size:13px;">
                            <strong>TTT Community Blog</strong> | Travel Trip N Tips
                        </p>
                        <p style="margin:10px 0 0 0;color:#999;font-size:12px;">
                            Article ID: <code style="background:#e0e0e0;padding:3px 8px;border-radius:4px;font-family:monospace;color:#333;">{article_id}</code>
                        </p>
                    </div>
                    
                </div>
                
                <!-- Mobile Optimization Note -->
                <div style="max-width:750px;margin:15px auto;text-align:center;">
                    <p style="color:#999;font-size:12px;margin:0;">
                        📧 Email de modération automatique - Ne pas répondre
                    </p>
                </div>
            </body>
            </html>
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
