import calendar
import csv
from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import LeaveForm
from .models import Attendance, Holiday, LeaveRequest
from .services import balances, cancel_leave, clock, request_leave, review_leave, team_for

def flash_error(request, error):
    messages.error(request, ' '.join(error.messages))

def month_value(request):
    try:
        month = date.fromisoformat(request.GET.get('month', timezone.localdate().strftime('%Y-%m')) + '-01')
        if not 2000 <= month.year <= 2100:
            raise ValueError
        return month
    except ValueError:
        return timezone.localdate().replace(day=1)

def month_context(request):
    first = month_value(request)
    last = first.replace(day=calendar.monthrange(first.year, first.month)[1])
    return {'month': first, 'month_end': last, 'previous_month': (first-timedelta(days=1)).strftime('%Y-%m'),
            'next_month': (last+timedelta(days=1)).strftime('%Y-%m')}

def workweek(user):
    today = timezone.localdate()
    start = today - timedelta(days=today.weekday())
    team = team_for(user)
    approved = list(LeaveRequest.objects.filter(employee__in=team, status='approved', start_date__lte=start+timedelta(days=4), end_date__gte=start).select_related('employee'))
    holidays = {h.date: h.name for h in Holiday.objects.filter(date__range=(start,start+timedelta(days=4)))}
    return [{'date': day, 'today': day == today, 'people': [r.employee for r in approved if r.start_date <= day <= r.end_date], 'holiday': holidays.get(day)}
            for day in [start+timedelta(days=i) for i in range(5)]]

@login_required
def dashboard(request):
    today = timezone.localdate()
    team = team_for(request.user)
    return render(request, 'dashboard.html', {
        'page': 'dashboard', 'balances': balances(request.user, today.year),
        'workday': Attendance.objects.filter(employee=request.user, date=today).first(),
        'open_shift': Attendance.objects.filter(employee=request.user, check_out__isnull=True).first(),
        'recent_leave': request.user.leave_requests.all()[:4], 'week': workweek(request.user),
        'next_holidays': Holiday.objects.filter(date__gte=today)[:3],
        'team_count': team.count(), 'present_count': Attendance.objects.filter(employee__in=team,date=today).count(),
    })

@login_required
def attendance(request):
    ctx = month_context(request)
    rows = Attendance.objects.filter(employee=request.user, date__range=(ctx['month'], ctx['month_end']))
    completed = list(rows.filter(check_out__isnull=False))
    total_minutes = sum(int((r.check_out-r.check_in).total_seconds()//60) for r in completed)
    return render(request, 'attendance.html', dict(ctx, page='attendance', records=Paginator(rows,15).get_page(request.GET.get('page')),
        workday=Attendance.objects.filter(employee=request.user,date=timezone.localdate()).first(),
        open_shift=Attendance.objects.filter(employee=request.user,check_out__isnull=True).first(),
        days_count=rows.count(), total_hours=f'{total_minutes//60}h {total_minutes%60:02d}m'))

@login_required
@require_POST
def clock_action(request):
    try:
        item = clock(request.user, request.POST.get('action'), request.POST.get('work_mode','office'))
        messages.success(request, 'You are checked in. Have a good day.' if not item.check_out else 'You are checked out. Your attendance has been saved.')
    except ValidationError as exc:
        flash_error(request, exc)
    return redirect('attendance' if request.POST.get('return_to') == 'attendance' else 'dashboard')

@login_required
def leave_list(request):
    status = request.GET.get('status','')
    qs = request.user.leave_requests.select_related('reviewed_by')
    if status in dict(LeaveRequest.STATUS):
        qs = qs.filter(status=status)
    else:
        status = ''
    return render(request,'leave.html',{'page':'leave','records':Paginator(qs,12).get_page(request.GET.get('page')),
        'balances':balances(request.user,timezone.localdate().year),'status':status,'statuses':LeaveRequest.STATUS})

@login_required
def leave_new(request):
    form = LeaveForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            request_leave(request.user, **{'kind':form.cleaned_data['kind'],'start':form.cleaned_data['start_date'],
                'end':form.cleaned_data['end_date'],'reason':form.cleaned_data['reason']})
            messages.success(request,'Leave request sent. Your days are reserved while it is reviewed.')
            return redirect('leave')
        except ValidationError as exc:
            form.add_error(None,exc)
    holiday_dates = list(Holiday.objects.values_list('date',flat=True))
    return render(request,'leave_form.html',{'page':'leave','form':form,'balances':balances(request.user,timezone.localdate().year),
        'holiday_dates':[d.isoformat() for d in holiday_dates]})

@login_required
@require_POST
def leave_cancel(request,pk):
    get_object_or_404(LeaveRequest,pk=pk,employee=request.user)
    try:
        cancel_leave(request.user,pk)
        messages.success(request,'Leave cancelled. Reserved days have been returned to your balance.')
    except ValidationError as exc:
        flash_error(request,exc)
    return redirect('leave')

@login_required
def approvals(request):
    if not request.user.can_review:
        raise PermissionDenied
    status = request.GET.get('status','pending')
    if status not in dict(LeaveRequest.STATUS):
        status='pending'
    qs=LeaveRequest.objects.filter(employee__in=team_for(request.user),status=status).exclude(employee=request.user).select_related('employee','reviewed_by')
    return render(request,'approvals.html',{'page':'approvals','records':Paginator(qs,10).get_page(request.GET.get('page')),
        'status':status,'statuses':LeaveRequest.STATUS})

@login_required
@require_POST
def review(request,pk):
    get_object_or_404(LeaveRequest,pk=pk)
    try:
        item=review_leave(request.user,pk,request.POST.get('decision'),request.POST.get('note',''))
        messages.success(request,f'{item.employee.display_name}’s request was {item.status}.')
    except ValidationError as exc:
        flash_error(request,exc)
    return redirect('approvals')

@login_required
def team_calendar(request):
    ctx=month_context(request)
    approved=list(LeaveRequest.objects.filter(employee__in=team_for(request.user),status='approved',
        start_date__lte=ctx['month_end'],end_date__gte=ctx['month']).select_related('employee'))
    holidays={h.date:h.name for h in Holiday.objects.filter(date__range=(ctx['month'],ctx['month_end']))}
    weeks=[]
    for week in calendar.Calendar(firstweekday=0).monthdatescalendar(ctx['month'].year,ctx['month'].month):
        weeks.append([{'date':d,'outside':d.month!=ctx['month'].month,'weekend':d.weekday()>4,'today':d==timezone.localdate(),
            'holiday':holidays.get(d),'leaves':[r for r in approved if r.start_date<=d<=r.end_date] if d.weekday()<5 and d not in holidays else []} for d in week])
    return render(request,'calendar.html',dict(ctx,page='calendar',weeks=weeks,
        holidays=Holiday.objects.filter(date__year=ctx['month'].year),team_count=team_for(request.user).count()))

@login_required
def people(request):
    qs=team_for(request.user).select_related('manager').order_by('first_name','last_name')
    query=request.GET.get('q','').strip()[:100]
    if query:
        from django.db.models import Q
        qs=qs.filter(Q(first_name__icontains=query)|Q(last_name__icontains=query)|Q(department__icontains=query))
    return render(request,'people.html',{'page':'people','people':Paginator(qs,16).get_page(request.GET.get('page')),'query':query})

@login_required
def reports(request):
    if not request.user.can_review:
        raise PermissionDenied
    ctx=month_context(request)
    team=team_for(request.user).order_by('first_name')
    records=list(Attendance.objects.filter(employee__in=team,date__range=(ctx['month'],ctx['month_end'])))
    leave=list(LeaveRequest.objects.filter(employee__in=team,status='approved',start_date__lte=ctx['month_end'],end_date__gte=ctx['month']))
    result=[]
    for person in team:
        person_records=[a for a in records if a.employee_id==person.pk]
        minutes=sum(max(0,int((a.check_out-a.check_in).total_seconds()//60)) for a in person_records if a.check_out)
        from .models import business_days
        days=sum(business_days(max(r.start_date,ctx['month']),min(r.end_date,ctx['month_end'])) for r in leave if r.employee_id==person.pk)
        result.append({'person':person,'days':len(person_records),'hours':f'{minutes//60}h {minutes%60:02d}m',
            'open':sum(a.check_out is None for a in person_records),'leave_days':days})
    if request.GET.get('export')=='csv':
        response=HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition']=f'attachment; filename="daywell-attendance-{ctx["month"]:%Y-%m}.csv"'
        writer=csv.writer(response)
        writer.writerow(['Employee','Department','Month','Days recorded','Completed hours','Open shifts','Approved leave days'])
        def safe(value):
            value=str(value)
            return "'"+value if value.startswith(('=','+','-','@','\t','\r','\n')) else value
        for row in result:
            writer.writerow([safe(row['person'].display_name),safe(row['person'].department),ctx['month'].strftime('%Y-%m'),row['days'],row['hours'],row['open'],row['leave_days']])
        return response
    return render(request,'reports.html',dict(ctx,page='reports',rows=result))
