from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from .models import Attendance, Employee, LeaveAllowance, LeaveRequest, LEAVE_TYPES, business_days

DEFAULT_DAYS = {'annual': 18, 'sick': 10, 'personal': 6}

def team_for(user):
    if user.is_hr:
        return Employee.objects.filter(is_active=True)
    if user.role == 'manager':
        return Employee.objects.filter(manager=user, is_active=True)
    if user.manager_id:
        return Employee.objects.filter(is_active=True).filter(manager_id=user.manager_id) | Employee.objects.filter(pk=user.manager_id, is_active=True)
    return Employee.objects.filter(pk=user.pk)

def balances(user, year):
    allowances = dict(LeaveAllowance.objects.filter(employee=user, year=year).values_list('kind', 'days'))
    rows = []
    for kind, label in LEAVE_TYPES:
        qs = LeaveRequest.objects.filter(employee=user, kind=kind, start_date__year=year)
        used = qs.filter(status='approved').aggregate(n=Sum('days'))['n'] or 0
        pending = qs.filter(status='pending').aggregate(n=Sum('days'))['n'] or 0
        total = allowances.get(kind, DEFAULT_DAYS[kind])
        rows.append({'kind': kind, 'label': label, 'total': total, 'used': used, 'pending': pending,
                     'available': total-used-pending, 'percent': min(100, round((used+pending)/max(1,total)*100))})
    return rows

@transaction.atomic
def request_leave(user, kind, start, end, reason):
    Employee.objects.select_for_update().get(pk=user.pk)
    today = timezone.localdate()
    if kind not in DEFAULT_DAYS:
        raise ValidationError('Choose a valid leave type.')
    if start < today:
        raise ValidationError('Leave must start today or later.')
    if end < start:
        raise ValidationError('End date must be on or after the start date.')
    if start.year != end.year:
        raise ValidationError('Submit separate requests for each calendar year.')
    if start.year > today.year + 1:
        raise ValidationError('You can request leave for this year or next year.')
    if not reason.strip() or len(reason) > 1000:
        raise ValidationError('Enter a reason between 1 and 1,000 characters.')
    days = business_days(start, end)
    if days == 0:
        raise ValidationError('The selected dates contain no working days. Weekends and holidays do not use leave.')
    if LeaveRequest.objects.filter(employee=user, status__in=['pending', 'approved'], start_date__lte=end, end_date__gte=start).exists():
        raise ValidationError('These dates overlap an existing pending or approved request.')
    if Attendance.objects.filter(employee=user, date__range=(start, end)).exists():
        raise ValidationError('You have an attendance record within these dates. Choose dates without recorded attendance.')
    available = next(b['available'] for b in balances(user, start.year) if b['kind'] == kind)
    if days > available:
        raise ValidationError(f'Only {available} days are available for this leave type. Pending requests reserve days.')
    return LeaveRequest.objects.create(employee=user, kind=kind, start_date=start, end_date=end, days=days, reason=reason.strip())

@transaction.atomic
def review_leave(reviewer, request_id, decision, note=''):
    item = LeaveRequest.objects.select_for_update().select_related('employee').get(pk=request_id)
    Employee.objects.select_for_update().get(pk=item.employee_id)
    if item.employee_id == reviewer.pk or not reviewer.can_review or not team_for(reviewer).filter(pk=item.employee_id).exists():
        raise PermissionDenied('You cannot review this request.')
    if item.status != 'pending':
        raise ValidationError('This request has already been processed.')
    if decision not in ['approved', 'rejected']:
        raise ValidationError('Choose approve or reject.')
    if len(note) > 500 or (decision == 'rejected' and not note.strip()):
        raise ValidationError('Add a rejection reason, up to 500 characters.')
    if decision == 'approved':
        if item.start_date < timezone.localdate():
            raise ValidationError('This request has started. Reject it and ask for an updated request.')
        if Attendance.objects.filter(employee=item.employee, date__range=(item.start_date, item.end_date)).exists():
            raise ValidationError('Attendance has already been recorded within these dates.')
        balance = next(b for b in balances(item.employee, item.start_date.year) if b['kind'] == item.kind)
        if balance['available'] < 0:
            raise ValidationError('The allowance was reduced below reserved days. Ask HR to adjust the allowance first.')
    item.status, item.review_note, item.reviewed_by, item.reviewed_at = decision, note.strip(), reviewer, timezone.now()
    item.save(update_fields=['status', 'review_note', 'reviewed_by', 'reviewed_at'])
    return item

@transaction.atomic
def cancel_leave(user, request_id):
    Employee.objects.select_for_update().get(pk=user.pk)
    item = LeaveRequest.objects.select_for_update().get(pk=request_id, employee=user)
    if item.status not in ['pending', 'approved'] or item.start_date < timezone.localdate():
        raise ValidationError('Only pending or approved leave that has not started can be cancelled.')
    item.status = 'cancelled'
    item.save(update_fields=['status'])

@transaction.atomic
def clock(user, action, mode='office'):
    Employee.objects.select_for_update().get(pk=user.pk)
    now, today = timezone.now(), timezone.localdate()
    if action == 'in':
        if mode not in ['office', 'remote']:
            raise ValidationError('Choose office or remote.')
        if Attendance.objects.filter(employee=user, check_out__isnull=True).exists():
            raise ValidationError('You already have an open workday. Check out before checking in again.')
        if Attendance.objects.filter(employee=user, date=today).exists():
            raise ValidationError('Attendance has already been recorded today. One workday per day is supported.')
        if LeaveRequest.objects.filter(employee=user, status='approved', start_date__lte=today, end_date__gte=today).exists():
            raise ValidationError('You are on approved leave today. Cancel the leave first if you are working.')
        return Attendance.objects.create(employee=user, date=today, check_in=now, work_mode=mode)
    if action == 'out':
        item = Attendance.objects.filter(employee=user, check_out__isnull=True).first()
        if not item:
            raise ValidationError('Check in before checking out.')
        item.check_out = now
        item.save(update_fields=['check_out'])
        return item
    raise ValidationError('Choose check in or check out.')
