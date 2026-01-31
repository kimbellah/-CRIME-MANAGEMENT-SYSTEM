"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include
from myapp import views
from django.contrib import admin

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("dashboard/", views.dashboard_redirect, name="dashboard_redirect"),
    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('police_dashboard/', views.police_dashboard, name='police_dashboard'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.custom_login, name="login"),
    path("logout/", views.custom_logout, name="logout"),
    path("crime-reports/", views.crime_reports_list, name="crime_reports_list"),
    path("crime-reports/<int:report_id>/", views.crime_report_detail, name="crime_report_detail"),
    path("crime-reports/create/", views.create_crime_report, name="create_crime_report"),
    path("crime-reports/delete/<int:report_id>/", views.delete_crime_report, name="delete_crime_report"),
    path("cases/", views.case_list, name="case_list"),
    path("cases/<int:case_id>/", views.case_detail, name="case_detail"),
    path("cases/update/<int:case_id>/", views.update_case_status, name="update_case_status"),
    path("cases/assign/<int:report_id>/", views.assign_case, name="assign_case"),
    path("notifications/", views.notification_list, name="notification_list"),
    path('admin/', admin.site.urls),
    path('', include('myapp.urls')),  # Replace with your actual app name
]
