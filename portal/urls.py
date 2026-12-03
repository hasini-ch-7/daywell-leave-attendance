from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('attendance/', views.attendance, name='attendance'),
    path('attendance/clock/', views.clock_action, name='clock'),
    path('leave/', views.leave_list, name='leave'),
    path('leave/new/', views.leave_new, name='leave_new'),
    path('leave/<int:pk>/cancel/', views.leave_cancel, name='leave_cancel'),
    path('approvals/', views.approvals, name='approvals'),
    path('approvals/<int:pk>/', views.review, name='review'),
    path('calendar/', views.team_calendar, name='calendar'),
    path('people/', views.people, name='people'),
    path('reports/', views.reports, name='reports'),
]
