from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone

LEAVE_TYPES = [('annual', 'Annual leave'), ('sick', 'Sick leave'), ('personal', 'Personal leave')]

class Employee(AbstractUser):
    ROLE_CHOICES = [('employee', 'Employee'), ('manager', 'Manager'), ('hr', 'HR administrator')]
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default='employee')
    department = models.CharField(max_length=80, default='Engineering')
    job_title = models.CharField(max_length=100, default='Software engineer')
    manager = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='reports')

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def initials(self):
        return ''.join(p[0] for p in self.display_name.split()[:2]).upper()

    @property
    def is_hr(self):
        return self.is_superuser or self.role == 'hr'

    @property
    def can_review(self):
        return self.is_hr or self.role == 'manager'

    def clean(self):
        super().clean()
        if self.manager_id == self.pk and self.pk:
            raise ValidationError({'manager': 'An employee cannot report to themselves.'})
        if self.manager_id and not self.manager.can_review:
            raise ValidationError({'manager': 'Choose a manager or HR administrator.'})

    def __str__(self):
        return self.display_name

class Holiday(models.Model):
    name = models.CharField(max_length=100)
    date = models.DateField(unique=True)
    class Meta:
        ordering = ['date']
    def __str__(self):
        return f'{self.date}: {self.name}'

class LeaveAllowance(models.Model):
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='allowances')
    year = models.PositiveSmallIntegerField()
    kind = models.CharField(max_length=12, choices=LEAVE_TYPES)
    days = models.PositiveSmallIntegerField(default=18)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['employee', 'year', 'kind'], name='unique_allowance')]
        ordering = ['year', 'employee', 'kind']
    def __str__(self):
        return f'{self.employee} · {self.year} · {self.get_kind_display()}: {self.days}'

class LeaveRequest(models.Model):
    STATUS = [('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected'), ('cancelled', 'Cancelled')]
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='leave_requests')
    kind = models.CharField(max_length=12, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.PositiveSmallIntegerField()
    reason = models.TextField(max_length=1000)
    status = models.CharField(max_length=12, choices=STATUS, default='pending')
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='reviewed_requests')
    review_note = models.CharField(max_length=500, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at']
        constraints = [models.CheckConstraint(condition=Q(end_date__gte=models.F('start_date')), name='valid_leave_dates')]
    def __str__(self):
        return f'{self.employee} · {self.start_date} · {self.status}'

class Attendance(models.Model):
    employee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendance')
    date = models.DateField()
    check_in = models.DateTimeField()
    check_out = models.DateTimeField(null=True, blank=True)
    work_mode = models.CharField(max_length=10, choices=[('office', 'Office'), ('remote', 'Remote')], default='office')
    class Meta:
        ordering = ['-date', 'employee__first_name']
        constraints = [
            models.UniqueConstraint(fields=['employee', 'date'], name='one_attendance_per_day'),
            models.UniqueConstraint(fields=['employee'], condition=Q(check_out__isnull=True), name='one_open_shift'),
            models.CheckConstraint(condition=Q(check_out__isnull=True) | Q(check_out__gte=models.F('check_in')), name='checkout_after_checkin'),
        ]
    @property
    def duration(self):
        delta = (self.check_out or timezone.now()) - self.check_in
        minutes = max(0, int(delta.total_seconds() // 60))
        return f'{minutes // 60}h {minutes % 60:02d}m'
    def __str__(self):
        return f'{self.employee} · {self.date}'

def business_days(start, end):
    holidays = set(Holiday.objects.filter(date__range=(start, end)).values_list('date', flat=True))
    return sum((start + timedelta(days=i)).weekday() < 5 and (start + timedelta(days=i)) not in holidays
               for i in range((end - start).days + 1))
