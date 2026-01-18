import boto3
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class EmailAlert:
    def __init__(self):
        # Skip SES initialization for local testing
        try:
            self.ses_client = boto3.client(
                'ses',
                region_name=settings.aws_region,
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key
            )
        except Exception as e:
            logger.warning(f"SES client initialization skipped (local mode): {str(e)}")
            self.ses_client = None
    
    def send_alert(self, to_email: str, endpoint_name: str, endpoint_url: str, 
                   old_status: str, new_status: str, error_message: str = None):
        
        subject = f"Alert: {endpoint_name} is {new_status.upper()}"
        
        body_text = f"""
Health Status Change Detected

Endpoint: {endpoint_name}
URL: {endpoint_url}
Status Changed: {old_status.upper()} -> {new_status.upper()}
Time: {self._get_current_time()}

{f'Error: {error_message}' if error_message else ''}

This is an automated alert from your API Health Monitoring System.
"""
        
        body_html = f"""
<html>
<head></head>
<body>
  <h2>Health Status Change Detected</h2>
  <p><strong>Endpoint:</strong> {endpoint_name}</p>
  <p><strong>URL:</strong> {endpoint_url}</p>
  <p><strong>Status Changed:</strong> <span style="color: {'red' if new_status == 'down' else 'green'}">{old_status.upper()} → {new_status.upper()}</span></p>
  <p><strong>Time:</strong> {self._get_current_time()}</p>
  {f'<p><strong>Error:</strong> {error_message}</p>' if error_message else ''}
  <hr>
  <p><small>This is an automated alert from your API Health Monitoring System.</small></p>
</body>
</html>
"""
        
        try:
            # For local testing, just log the alert instead of sending email
            if self.ses_client is None:
                logger.info(f"[LOCAL MODE] Alert would be sent to {to_email}")
                logger.info(f"[LOCAL MODE] Subject: {subject}")
                logger.info(f"[LOCAL MODE] Body: {body_text[:200]}...")
                return True
            
            response = self.ses_client.send_email(
                Source=settings.ses_from_email,
                Destination={'ToAddresses': [to_email]},
                Message={
                    'Subject': {'Data': subject},
                    'Body': {
                        'Text': {'Data': body_text},
                        'Html': {'Data': body_html}
                    }
                }
            )
            logger.info(f"Alert sent to {to_email}. MessageId: {response['MessageId']}")
            return True
        except Exception as e:
            logger.error(f"Failed to send alert to {to_email}: {str(e)}")
            return False
    
    def _get_current_time(self):
        from datetime import datetime
        return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

email_alert = EmailAlert()
