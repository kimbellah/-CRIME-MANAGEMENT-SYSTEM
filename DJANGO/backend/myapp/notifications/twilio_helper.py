from twilio.rest import Client
from django.conf import settings

def send_sms(to, message):
    """
    Sends an SMS using Twilio API.

    Args:
        to (str): The recipient's phone number.
        message (str): The text message to send.

    Returns:
        str: Message SID if sent successfully.
    """
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        sms = client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to
        )
        return sms.sid  # Return Twilio message SID (useful for tracking)
    except Exception as e:
        return f"Error: {str(e)}"
