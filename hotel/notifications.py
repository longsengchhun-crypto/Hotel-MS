import logging
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.utils.html import escape


logger = logging.getLogger(__name__)


def send_telegram_alert(message):
    token = settings.TELEGRAM_BOT_TOKEN
    chat_id = settings.TELEGRAM_CHAT_ID
    if not token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode(
        {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": "true",
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=settings.TELEGRAM_TIMEOUT_SECONDS) as response:
            return 200 <= response.status < 300
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        logger.warning("Telegram alert failed: %s", exc)
        return False


def notify_booking_created(booking, dashboard_url=None):
    guest_name = booking.guest.profile.display_name if hasattr(booking.guest, "profile") else booking.guest.get_username()
    lines = [
        "<b>New booking request</b>",
        f"Code: <b>{escape(booking.booking_code)}</b>",
        f"Guest: {escape(guest_name)}",
        f"Room: {escape(booking.room.room_number)} - {escape(booking.room.name)}",
        f"Dates: {booking.check_in:%Y-%m-%d} to {booking.check_out:%Y-%m-%d}",
        f"Guests: {booking.number_of_guests}",
        f"Total: ${booking.total_amount}",
        f"Status: {escape(booking.get_status_display())}",
    ]
    if booking.special_request:
        lines.append(f"Request: {escape(booking.special_request[:350])}")
    if dashboard_url:
        lines.append(f"Dashboard: {escape(dashboard_url)}")
    return send_telegram_alert("\n".join(lines))


def notify_payment_submitted(payment, dashboard_url=None):
    booking = payment.booking
    guest_name = booking.guest.profile.display_name if hasattr(booking.guest, "profile") else booking.guest.get_username()
    lines = [
        "<b>Payment submitted</b>",
        f"Booking: <b>{escape(booking.booking_code)}</b>",
        f"Guest: {escape(guest_name)}",
        f"Amount: ${payment.amount}",
        f"Method: {escape(payment.get_payment_method_display())}",
        f"Reference: {escape(payment.reference_number)}",
        f"Status: {escape(payment.get_payment_status_display())}",
    ]
    if payment.note:
        lines.append(f"Note: {escape(payment.note[:350])}")
    if dashboard_url:
        lines.append(f"Dashboard: {escape(dashboard_url)}")
    return send_telegram_alert("\n".join(lines))
