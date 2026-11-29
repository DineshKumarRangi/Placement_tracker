from core.services import get_in_app_reminders


def app_context(request):
    """Provide global navigation, reminder count, and role flags to all templates."""
    if not request.user.is_authenticated:
        return {
            'reminders': [],
            'reminder_count': 0,
        }

    if request.user.is_admin_role:
        return {
            'reminders': [],
            'reminder_count': 0,
        }

    reminders = get_in_app_reminders(request.user)
    return {
        'reminders': reminders[:6],
        'reminder_count': len(reminders),
    }
