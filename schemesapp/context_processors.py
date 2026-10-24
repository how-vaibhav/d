from .models import Notification, Application

def global_user_context(request):
    """
    Provides global context variables across all templates for authenticated citizens and employees.
    Safely handles requests where AuthenticationMiddleware has not set request.user or in error views.
    """
    user = getattr(request, 'user', None)
    if not user or not getattr(user, 'is_authenticated', False):
        return {
            'notifications': [],
            'unread_notifications_count': 0,
            'user_applications_count': 0,
            'user_is_employee': False,
        }

    try:
        is_emp = getattr(user, 'is_superuser', False) or user.groups.filter(name='Employee').exists()
        notifications = Notification.objects.filter(user=user, is_read=False).order_by('-created_at')[:8]
        unread_count = Notification.objects.filter(user=user, is_read=False).count()
        
        if is_emp:
            apps_count = Application.objects.filter(status='pending').count()
        else:
            apps_count = Application.objects.filter(user=user).count()
    except Exception:
        # Prevent database issues from crashing template rendering across the entire portal
        return {
            'notifications': [],
            'unread_notifications_count': 0,
            'user_applications_count': 0,
            'user_is_employee': False,
        }

    return {
        'notifications': notifications,
        'unread_notifications_count': unread_count,
        'user_applications_count': apps_count,
        'user_is_employee': is_emp,
    }
