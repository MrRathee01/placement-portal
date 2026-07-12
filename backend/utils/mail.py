from flask_mail import Message
from extensions import mail
import logging

logger = logging.getLogger(__name__)

def send_email(subject, recipients, body, html=None, attachments=None):
    """Send an email using Flask-Mail. Works with MailHog in development."""
    try:
        msg = Message(subject=subject, recipients=recipients, body=body, html=html)
        if attachments:
            for filepath, mimetype in attachments:
                with open(filepath, 'rb') as f:
                    import os
                    msg.attach(os.path.basename(filepath), mimetype, f.read())
        mail.send(msg)
        logger.info(f"📧 Email sent to {recipients}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False
