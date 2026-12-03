from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('password/', auth_views.PasswordChangeView.as_view(template_name='password.html', success_url='/'), name='password'),
    path('', include('portal.urls')),
]
admin.site.site_header = 'Daywell administration'
admin.site.site_title = 'Daywell HR'
admin.site.index_title = 'People, policies & holidays'
