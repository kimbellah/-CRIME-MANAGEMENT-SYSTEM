from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views
from myapp.views import send_notification, notify_user, get_notifications

urlpatterns = [
    # Authentication
    path('', views.custom_login, name='login'),  # Login page (home page)
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),

    # Dashboard
    path('dashboard/', views.dashboard_redirect, name='dashboard'),
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),
    path('police-dashboard/', views.police_dashboard, name='police_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Home, About & Contact
    path('home/', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),

    # Crime Reports
    path('crime-reports/', views.crime_reports_list, name='crime_reports_list'),
    path('crime-reports/<int:report_id>/', views.crime_report_detail, name='crime_report_detail'),
    path('crime-reports/create/', views.create_crime_report, name='create_crime_report'),
    path('crime-reports/delete/<int:report_id>/', views.delete_crime_report, name='delete_crime_report'),

    # Case Management
    path('cases/', views.case_list, name='case_list'),
    path('cases/<int:case_id>/', views.case_detail, name='case_detail'),
    path('cases/<int:case_id>/update/', views.update_case_status, name='update_case_status'),
    path('cases/assign/<int:report_id>/', views.assign_case, name='assign_case'),

    # Notifications
    path('notifications/api', get_notifications, name='get_notificatons'),

    # Messages & User Management
    path('messages/', views.message_list, name='message_list'),
    path('manage_users/', views.manage_users, name='manage_users'),

    # Incident Categories
    path('incident-categories/', views.incident_categories, name='incident_categories'),

    # Password Reset (Using Django's built-in views)
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('password-reset/', views.reset_password, name='reset_password'), 
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='auth/password_reset_confirm.html'), name='password_reset_confirm'),

    # SMS Notifications
    path("send-sms/", send_notification, name="send_sms"),
    path('notify_user/', notify_user, name='notify_user'),
    path('accounts/', include('accounts.urls')),

    path('admin/manage_users/', views.manage_users, name='manage_users'),
    path('admin/promote_user/<int:user_id>/', views.promote_user, name='promote_user'),
    path('admin/demote_user/<int:user_id>/', views.demote_user, name='demote_user'),
    path('admin/delete_user/<int:user_id>/', views.delete_user, name='delete_user'),

    path('admin/manage_reports/', views.manage_reports, name='manage_reports'),
    path('admin/view_report/<int:report_id>/', views.view_report, name='view_report'),
    path('admin/edit_report/<int:report_id>/', views.edit_report, name='edit_report'),
    path('admin/delete_report/<int:report_id>/', views.delete_report, name='delete_report'),
    path('notifications/api/', views.fetch_notifications, name='fetch_notifications'),
    path('api/unread-notifications/', views.unread_notifications, name='unread-notifications'),
    path('api/mark-notification-read/<int:pk>/', views.mark_notification_read, name='mark-notification-read'),
]
