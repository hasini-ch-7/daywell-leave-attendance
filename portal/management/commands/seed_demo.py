from datetime import datetime, time, timedelta
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from portal.models import Attendance, Employee, Holiday, LeaveAllowance, LeaveRequest, LEAVE_TYPES, business_days
from portal.services import DEFAULT_DAYS

class Command(BaseCommand):
    help = 'Create fictional demo people and records. Existing data and passwords are preserved.'

    @transaction.atomic
    def handle(self, *args, **options):
        if Employee.objects.exclude(email__endswith='@daywell.demo').exists():
            raise CommandError('Demo seeding is disabled in databases containing non-demo accounts. Use a fresh DAYWELL_DB path.')
        profiles=[
            ('hr','Samir','Mehta','hr','People operations','HR administrator'),
            ('manager','Meera','Shah','manager','Engineering','Engineering manager'),
            ('employee','Ananya','Rao','employee','Engineering','Software engineer'),
            ('rohan','Rohan','Patel','employee','Engineering','Frontend developer'),
            ('isha','Isha','Nair','employee','Engineering','Product designer'),
            ('arjun','Arjun','Das','employee','Engineering','QA engineer'),
            ('tara','Tara','Singh','employee','Engineering','Python developer'),
            ('dev','Dev','Kumar','employee','Engineering','Software intern'),
        ]
        users={}
        for username,first,last,role,department,title in profiles:
            user,created=Employee.objects.get_or_create(username=username,defaults={
                'first_name':first,'last_name':last,'email':username+'@daywell.demo','role':role,
                'department':department,'job_title':title,'is_staff':role=='hr','is_superuser':role=='hr',
            })
            if created:
                user.set_password('DaywellDemo!2026')
                user.save()
            users[username]=user
        for username,user in users.items():
            manager=users['hr'] if username=='manager' else users['manager'] if user.role=='employee' else None
            if manager and not user.manager_id:
                user.manager=manager
                user.save(update_fields=['manager'])
        today=timezone.localdate()
        for year in [today.year,today.year+1]:
            for user in users.values():
                for kind,_ in LEAVE_TYPES:
                    LeaveAllowance.objects.get_or_create(employee=user,year=year,kind=kind,defaults={'days':DEFAULT_DAYS[kind]})
            # Sample company holidays; these are editable examples, not an official regional calendar.
            for month,day,name in [(1,1,'New Year’s Day'),(1,26,'Republic Day'),(8,15,'Independence Day'),(10,2,'Gandhi Jayanti'),(12,25,'Christmas Day')]:
                Holiday.objects.get_or_create(date=today.replace(year=year,month=month,day=day),defaults={'name':name})
        def next_workday(day):
            while day.weekday()>4 or Holiday.objects.filter(date=day).exists():
                day+=timedelta(days=1)
            return day
        sample_requests=[
            ('employee','annual',next_workday(today+timedelta(days=3)),'pending','A short break with family.'),
            ('rohan','annual',next_workday(today+timedelta(days=1)),'approved','Personal commitments.'),
            ('isha','personal',next_workday(today+timedelta(days=2)),'approved','A planned day away.'),
            ('arjun','annual',next_workday(today+timedelta(days=4)),'pending','Family travel.'),
            ('tara','personal',next_workday(today+timedelta(days=6)),'pending','A personal appointment.'),
            ('manager','annual',next_workday(today+timedelta(days=9)),'pending','A planned long weekend.'),
        ]
        previous=next_workday(today-timedelta(days=12))
        sample_requests.append(('employee','personal',previous,'approved','A personal day.'))
        for username,kind,day,status,reason in sample_requests:
            if day.year not in [today.year,today.year+1]:
                continue
            reviewer=users['hr'] if username=='manager' else users['manager']
            LeaveRequest.objects.get_or_create(employee=users[username],start_date=day,end_date=day,kind=kind,
                defaults={'days':business_days(day,day),'reason':reason,'status':status,
                    'reviewed_by':reviewer if status=='approved' else None,
                    'reviewed_at':timezone.now() if status=='approved' else None})
        for offset in range(1,16):
            day=today-timedelta(days=offset)
            if day.weekday()>4 or Holiday.objects.filter(date=day).exists():
                continue
            for index,user in enumerate(users.values()):
                if LeaveRequest.objects.filter(employee=user,status='approved',start_date__lte=day,end_date__gte=day).exists():
                    continue
                entered=timezone.make_aware(datetime.combine(day,time(9,index*4%50)))
                Attendance.objects.get_or_create(employee=user,date=day,defaults={
                    'check_in':entered,'check_out':entered+timedelta(hours=8,minutes=10+index*3),
                    'work_mode':'remote' if index%3==0 else 'office'})
        self.stdout.write(self.style.SUCCESS('Demo ready. Usernames: employee / manager / hr. Password: DaywellDemo!2026'))
