from datetime import timedelta
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Attendance, Employee, Holiday, LeaveAllowance, LeaveRequest, business_days
from .services import balances, cancel_leave, clock, request_leave, review_leave

class WorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hr=Employee.objects.create_user('hr','hr@test.example','A-test-password-2026!',role='hr',first_name='HR')
        cls.manager=Employee.objects.create_user('manager','manager@test.example','A-test-password-2026!',role='manager',first_name='Manager',manager=cls.hr)
        cls.employee=Employee.objects.create_user('employee','employee@test.example','A-test-password-2026!',first_name='Employee',manager=cls.manager)
        cls.other=Employee.objects.create_user('other','other@test.example','A-test-password-2026!',role='manager')
        cls.day=timezone.localdate()+timedelta(days=1)
        while cls.day.weekday()>4:
            cls.day+=timedelta(days=1)

    def request(self,**kwargs):
        data={'user':self.employee,'kind':'annual','start':self.day,'end':self.day,'reason':'A planned break'}
        data.update(kwargs)
        return request_leave(**data)

    def test_weekends_and_holidays_are_excluded(self):
        monday=self.day-timedelta(days=self.day.weekday())
        Holiday.objects.create(name='Sample holiday',date=monday+timedelta(days=2))
        self.assertEqual(business_days(monday,monday+timedelta(days=6)),4)

    def test_pending_reserves_days_and_approval_is_not_double_deducted(self):
        item=self.request()
        row=balances(self.employee,self.day.year)[0]
        self.assertEqual((row['available'],row['pending'],row['used']),(17,1,0))
        review_leave(self.manager,item.pk,'approved')
        row=balances(self.employee,self.day.year)[0]
        self.assertEqual((row['available'],row['pending'],row['used']),(17,0,1))

    def test_overlap_and_insufficient_balance_are_rejected(self):
        self.request()
        with self.assertRaises(ValidationError): self.request(kind='sick')
        LeaveAllowance.objects.create(employee=self.employee,kind='personal',year=self.day.year,days=0)
        with self.assertRaises(ValidationError): self.request(kind='personal',start=self.day+timedelta(days=7),end=self.day+timedelta(days=7))

    def test_rejection_note_required_and_days_returned(self):
        item=self.request()
        with self.assertRaises(ValidationError): review_leave(self.manager,item.pk,'rejected')
        review_leave(self.manager,item.pk,'rejected','Please choose another date.')
        self.assertEqual(balances(self.employee,self.day.year)[0]['available'],18)

    def test_cancellation_returns_approved_days(self):
        item=self.request()
        review_leave(self.manager,item.pk,'approved')
        cancel_leave(self.employee,item.pk)
        self.assertEqual(balances(self.employee,self.day.year)[0]['available'],18)
        with self.assertRaises(ValidationError): cancel_leave(self.employee,item.pk)

    def test_other_manager_and_employee_cannot_review(self):
        item=self.request()
        for reviewer in [self.other,self.employee]:
            with self.assertRaises(PermissionDenied): review_leave(reviewer,item.pk,'approved')
        review_leave(self.hr,item.pk,'approved')

    def test_self_approval_is_blocked_even_for_hr(self):
        item=self.request(user=self.hr)
        with self.assertRaises(PermissionDenied): review_leave(self.hr,item.pk,'approved')

    def test_double_review_and_invalid_decision_are_blocked(self):
        item=self.request()
        with self.assertRaises(ValidationError): review_leave(self.manager,item.pk,'cancelled')
        review_leave(self.manager,item.pk,'approved')
        with self.assertRaises(ValidationError): review_leave(self.manager,item.pk,'approved')

    def test_invalid_dates_are_blocked(self):
        with self.assertRaises(ValidationError): self.request(start=timezone.localdate()-timedelta(days=1))
        with self.assertRaises(ValidationError): self.request(end=self.day-timedelta(days=1))
        with self.assertRaises(ValidationError): self.request(start=self.day.replace(month=12,day=31),end=self.day.replace(year=self.day.year+1,month=1,day=2))
        saturday=self.day+timedelta(days=(5-self.day.weekday())%7)
        with self.assertRaises(ValidationError): self.request(start=saturday,end=saturday)

    def test_checkin_checkout_and_duplicate_protection(self):
        with self.assertRaises(ValidationError): clock(self.employee,'out')
        item=clock(self.employee,'in','remote')
        self.assertEqual(item.work_mode,'remote')
        with self.assertRaises(ValidationError): clock(self.employee,'in')
        result=clock(self.employee,'out')
        self.assertIsNotNone(result.check_out)
        with self.assertRaises(ValidationError): clock(self.employee,'in')

    def test_approved_leave_blocks_attendance_and_recorded_attendance_blocks_leave(self):
        today=timezone.localdate()
        LeaveRequest.objects.create(employee=self.employee,kind='annual',start_date=today,end_date=today,days=1,reason='Test',status='approved')
        with self.assertRaises(ValidationError): clock(self.employee,'in')
        Attendance.objects.create(employee=self.other,date=self.day,check_in=timezone.now())
        with self.assertRaises(ValidationError): self.request(user=self.other)

    def test_database_rejects_checkout_before_checkin(self):
        now=timezone.now()
        with self.assertRaises(IntegrityError),transaction.atomic():
            Attendance.objects.create(employee=self.employee,date=timezone.localdate(),check_in=now,check_out=now-timedelta(hours=1))

    def test_all_pages_render_for_roles(self):
        for user in [self.employee,self.manager,self.hr]:
            self.client.force_login(user)
            for route in ['dashboard','attendance','leave','leave_new','calendar','people','password']:
                with self.subTest(user=user.username,route=route):
                    self.assertEqual(self.client.get(reverse(route)).status_code,200)
            for route in ['approvals','reports']:
                self.assertEqual(self.client.get(reverse(route)).status_code,200 if user.can_review else 403)

    def test_authentication_and_csrf_are_required(self):
        self.assertRedirects(self.client.get('/attendance/'),'/login/?next=/attendance/')
        csrf_client=Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.employee)
        self.assertEqual(csrf_client.post('/attendance/clock/',{'action':'in'}).status_code,403)
        self.client.force_login(self.employee)
        self.assertEqual(self.client.get('/attendance/clock/').status_code,405)

    def test_employee_cannot_cancel_someone_elses_leave(self):
        item=self.request()
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(reverse('leave_cancel',args=[item.pk])).status_code,404)

    def test_full_request_approval_and_cancellation_through_views(self):
        self.client.force_login(self.employee)
        response=self.client.post('/leave/new/',{'kind':'annual','start_date':str(self.day),'end_date':str(self.day),'reason':'Family trip'})
        self.assertRedirects(response,'/leave/')
        item=LeaveRequest.objects.get(employee=self.employee)
        self.client.force_login(self.manager)
        self.assertContains(self.client.get('/approvals/'),'Family trip')
        self.client.post(reverse('review',args=[item.pk]),{'decision':'approved','note':'Enjoy your break'})
        item.refresh_from_db()
        self.assertEqual(item.status,'approved')
        self.client.force_login(self.employee)
        self.assertContains(self.client.get('/leave/'),'Enjoy your break')
        self.client.post(reverse('leave_cancel',args=[item.pk]))
        item.refresh_from_db()
        self.assertEqual(item.status,'cancelled')

    def test_reports_scope_csv_formula_safety_and_month_parsing(self):
        self.employee.first_name='=SUM(1)'
        self.employee.save()
        self.client.force_login(self.manager)
        response=self.client.get('/reports/?export=csv')
        content=response.content.decode()
        self.assertIn("'=SUM(1)",content)
        self.assertNotIn('other@test.example',content)
        self.assertEqual(self.client.get('/reports/?month=invalid').status_code,200)
        self.assertEqual(self.client.get('/calendar/?month=9999-12').status_code,200)

    def test_team_calendar_does_not_expose_reasons(self):
        item=self.request(reason='Sensitive reason should be private')
        review_leave(self.manager,item.pk,'approved')
        self.client.force_login(self.manager)
        response=self.client.get('/calendar/',{'month':self.day.strftime('%Y-%m')})
        self.assertContains(response,self.employee.display_name)
        self.assertNotContains(response,item.reason)
