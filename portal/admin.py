from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Attendance, Employee, Holiday, LeaveAllowance, LeaveRequest

@admin.register(Employee)
class EmployeeAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Work profile',{'fields':('role','department','job_title','manager')}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Work profile',{'fields':('first_name','last_name','email','role','department','job_title','manager')}),)
    list_display = ['username','first_name','last_name','role','department','manager','is_active']
    list_filter = ['role','department','is_active']

@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display=['name','date']
    ordering=['date']

@admin.register(LeaveAllowance)
class AllowanceAdmin(admin.ModelAdmin):
    list_display=['employee','year','kind','days']
    list_filter=['year','kind']
    search_fields=['employee__username','employee__first_name']

@admin.register(LeaveRequest)
class LeaveAdmin(admin.ModelAdmin):
    list_display=['employee','kind','start_date','end_date','days','status','reviewed_by']
    list_filter=['status','kind']
    readonly_fields=[f.name for f in LeaveRequest._meta.fields]
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display=['employee','date','check_in','check_out','work_mode']
    list_filter=['work_mode','date']
    readonly_fields=[f.name for f in Attendance._meta.fields]
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False
