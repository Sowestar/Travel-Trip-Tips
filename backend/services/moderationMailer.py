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
        """Send moderation email to admin with mobile-safe layout."""
        try:
            article_id = submission.get('id')
            title = submission.get('title', 'Sans titre')
            language = submission.get('language', 'fr')
            destination = submission.get('destination', 'Non spécifié')
            category = submission.get('category', 'Non spécifié')
            content = submission.get('content', '')
            author = submission.get('author', 'Anonyme')
            confidence = submission.get('confidence', 0)
            
            token = self.moderation_token if self.moderation_token else "NO_TOKEN"
            approve_url = f"{self.base_url}/api/blog/moderation/approve?id={article_id}&token={token}"
            reject_url = f"{self.base_url}/api/blog/moderation/reject?id={article_id}&token={token}"
            dashboard_url = f"{self.base_url}/api/blog/moderation?token={token}"
            
            images = submission.get('images', [])
            images_html = ""
            if images:
                # Simple table grid to avoid overlay issues on iOS Mail
                items = []
                for idx, img_url in enumerate(images, 1):
                    items.append(f"""
                    <td align='center' valign='top' style='padding:6px;'>
                      <a href='{img_url}' target='_blank' style='text-decoration:none;'>
                        <img src='{img_url}' alt='Image {idx} - Article TTT' width='220' height='220' style='display:block;width:100%;max-width:220px;height:220px;object-fit:cover;border:0;' />
                      </a>
                      <div style='font-size:11px;color:#666;margin-top:6px;'>Photo {idx}</div>
                    </td>
                    """)
                row = "".join(items)
                images_html = f"""
                <table role='presentation' width='100%' cellpadding='0' cellspacing='0' style='margin:0 0 20px 0;'>
                  <tr>
                    {row}
                  </tr>
                </table>
                """
            
            word_count = len(content.split())
            conf_color = "#28a745" if confidence >= 80 else ("#ffc107" if confidence >= 60 else "#dc3545")
            conf_emoji = "🟢" if confidence >= 80 else ("🟡" if confidence >= 60 else "🔴")
            
            # Entire email in table-based layout (more reliable for mobile clients)
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
              <meta charset='UTF-8'>
              <meta name='viewport' content='width=device-width, initial-scale=1.0'/>
              <title>Modération TTT - {title}</title>
            </head>
            <body style='margin:0;padding:0;background:#f5f7fa;'>
              <center style='width:100%;background:#f5f7fa;'>
                <table role='presentation' cellpadding='0' cellspacing='0' width='100%'>
                  <tr>
                    <td align='center' style='padding:20px;'>
                      <table role='presentation' cellpadding='0' cellspacing='0' width='750' style='max-width:750px;background:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,0.12);'>
                        <!-- Header -->
                        <tr>
                          <td align='center' style='padding:30px;background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);'>
                            <h1 style='margin:0;color:#fff;font-size:28px;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'>🧠 Nouvelle Publication à Modérer</h1>
                            <div style='color:rgba(255,255,255,0.9);margin-top:8px;'>TTT Community Blog</div>
                          </td>
                        </tr>

                        <!-- Quick Stats -->
                        <tr>
                          <td style='padding:20px;'>
                            <table role='presentation' width='100%' cellpadding='0' cellspacing='0'>
                              <tr>
                                <td align='center' style='background:#e3f2fd;padding:12px;border-radius:10px;border-left:4px solid #2196f3;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'>
                                  <div style='font-size:22px;color:#1976d2;font-weight:700'>{word_count}</div>
                                  <div style='font-size:12px;color:#666'>Mots</div>
                                </td>
                                <td width='10'></td>
                                <td align='center' style='background:#fff3e0;padding:12px;border-radius:10px;border-left:4px solid #ff9800;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'>
                                  <div style='font-size:22px;color:#f57c00;font-weight:700'>{language.upper()}</div>
                                  <div style='font-size:12px;color:#666'>Langue</div>
                                </td>
                                <td width='10'></td>
                                <td align='center' style='background:{('#e8f5e9' if confidence >= 80 else '#fff3e0' if confidence >= 60 else '#ffebee')};padding:12px;border-radius:10px;border-left:4px solid {conf_color};font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'>
                                  <div style='font-size:22px;color:{conf_color};font-weight:700'>{conf_emoji} {confidence}%</div>
                                  <div style='font-size:12px;color:#666'>Confiance IA</div>
                                </td>
                              </tr>
                            </table>
                          </td>
                        </tr>

                        <!-- Details -->
                        <tr>
                          <td style='padding:0 20px 10px 20px;'>
                            <table role='presentation' width='100%' cellpadding='0' cellspacing='0' style='background:#f8f9fa;border:1px solid #e0e0e0;border-radius:12px;'>
                              <tr><td style='padding:12px 16px;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'><strong style='color:#5C3AFF;'>📝 TITRE</strong><div style='margin-top:4px;color:#333;font-size:18px;font-weight:600'>{title}</div></td></tr>
                              <tr><td style='padding:12px 16px;border-top:1px solid #e0e0e0;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'><strong style='color:#5C3AFF;'>👤 AUTEUR</strong><div style='margin-top:4px;color:#333'>{author}</div></td></tr>
                              <tr><td style='padding:12px 16px;border-top:1px solid #e0e0e0;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'><strong style='color:#5C3AFF;'>🌍 DESTINATION</strong><div style='margin-top:4px;color:#333'>{destination}</div></td></tr>
                              <tr><td style='padding:12px 16px;border-top:1px solid #e0e0e0;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'><strong style='color:#5C3AFF;'>🏷️ CATÉGORIE</strong><div style='margin-top:4px;color:#333;text-transform:capitalize'>{category}</div></td></tr>
                            </table>
                          </td>
                        </tr>

                        <!-- Images -->
                        <tr><td style='padding:10px 20px'>{images_html}</td></tr>

                        <!-- Content -->
                        <tr>
                          <td style='padding:0 20px;'>
                            <h3 style="font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;color:#333;font-size:18px;margin:0 0 10px 0;padding-bottom:10px;border-bottom:2px solid #5C3AFF;">📄 Contenu de l'Article</h3>
                            <table role='presentation' width='100%' cellpadding='0' cellspacing='0'>
                              <tr>
                                <td style='background:#fafafa;border:1px solid #e0e0e0;border-radius:10px;padding:16px;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;line-height:1.7;color:#333;font-size:14px;word-break:break-word;overflow-wrap:anywhere;'>
                                  {content.replace(chr(10), '<br><br>')}
                                </td>
                              </tr>
                            </table>
                            <div style='text-align:center;color:#999;font-size:12px;margin:8px 0 16px 0;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'>⬇️ Faites défiler pour lire le contenu, les actions sont en dessous</div>
                          </td>
                        </tr>

                        <!-- Separator -->
                        <tr><td style='height:16px;line-height:16px'>&nbsp;</td></tr>

                        <!-- Moderation Actions -->
                        <tr>
                          <td style='padding:0 20px 30px 20px;'>
                            <table role='presentation' width='100%' cellpadding='0' cellspacing='0' style='background:linear-gradient(135deg,#e8f5e9 0%,#ffebee 50%,#f3e5f5 100%);border:3px solid #5C3AFF;border-radius:16px;'>
                              <tr><td align='center' style='padding:18px 12px;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;font-weight:800;color:#333;font-size:22px;'>🔧 Actions de Modération</td></tr>
                              <tr><td align='center' style='padding:0 0 8px 0;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;color:#666;font-size:14px;'>💡 Cliquez sur un bouton pour prendre une décision</td></tr>
                              <tr><td align='center' style='padding:10px;'>
                                <a href='{approve_url}' style='display:block;background:#28a745;color:#fff !important;text-decoration:none;padding:16px 32px;border-radius:12px;font-weight:800;font-size:17px;box-shadow:0 6px 16px rgba(40,167,69,0.4);border:3px solid #1e7e34;'>✅ APPROUVER ET PUBLIER</a>
                              </td></tr>
                              <tr><td align='center' style='padding:8px;'></td></tr>
                              <tr><td align='center' style='padding:10px;'>
                                <a href='{reject_url}' style="display:block;background:#dc3545;color:#fff !important;text-decoration:none;padding:16px 32px;border-radius:12px;font-weight:800;font-size:17px;box-shadow:0 6px 16px rgba(220,53,69,0.4);border:3px solid #bd2130;">⛔ REJETER L'ARTICLE</a>
                              </td></tr>
                              <tr><td style='height:12px;line-height:12px'>&nbsp;</td></tr>
                              <tr><td align='center' style='padding-bottom:18px;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;'>
                                <a href='{dashboard_url}' style='font-size:13px;color:#5C3AFF;text-decoration:none;'>🔐 Ouvrir le tableau de modération</a>
                              </td></tr>
                            </table>
                          </td>
                        </tr>

                        <!-- Footer -->
                        <tr>
                          <td align='center' style='background:#f8f9fa;padding:16px 20px;border-top:1px solid #e0e0e0;'>
                            <div style='font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif;color:#666;'>
                              <strong>TTT Community Blog</strong> | Travel Trip N Tips
                            </div>
                            <div style='font-family:monospace;color:#999;margin-top:6px;font-size:12px;'>Article ID: <code style='background:#e0e0e0;padding:2px 6px;border-radius:4px;color:#333'>{article_id}</code></div>
                          </td>
                        </tr>

                      </table>
                    </td>
                  </tr>
                </table>
              </center>
            </body>
            </html>
            """

            message = MIMEMultipart('alternative')
            message['Subject'] = f"📝 Nouvelle soumission à modérer - {title}"
            message['From'] = formataddr((self.sender_name, self.sender_email))
            message['To'] = self.moderator_email
            message.attach(MIMEText(html_content, 'html'))

            with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, timeout=10) as server:
              server.login(self.smtp_user, self.smtp_password)
              server.sendmail(self.sender_email, [self.moderator_email], message.as_string())

            print(f"✅ Moderation email sent successfully for article {article_id}")
            return True
        except Exception as e:
            print(f"❌ Error sending moderation email: {str(e)}")
            return False

# Singleton instance
moderation_mailer = ModerationMailer()
