from django.conf import settings
from django.utils import timezone
from .models import LeaveRequest
from .services import team_for

def workspace(request):
    user = request.user
    count = 0
    if user.is_authenticated and user.can_review:
        count = LeaveRequest.objects.filter(employee__in=team_for(user), status='pending').exclude(employee=user).count()
    return {'today': timezone.localdate(), 'pending_approvals': count, 'workspace_timezone': settings.TIME_ZONE, 'show_demo': settings.DEBUG}
