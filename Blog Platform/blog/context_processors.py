"""
Context processors to make data available in all templates
"""
from .models import Notification, Follow

def notifications_processor(request):
    """Add notification counts to all templates"""
    if request.user.is_authenticated:
        unread_notifications = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        
        pending_follow_requests = Follow.objects.filter(
            following=request.user,
            status='pending'
        ).count()
        
        return {
            'unread_notifications_count': unread_notifications,
            'pending_follow_requests_count': pending_follow_requests,
        }
    return {
        'unread_notifications_count': 0,
        'pending_follow_requests_count': 0,
    }
