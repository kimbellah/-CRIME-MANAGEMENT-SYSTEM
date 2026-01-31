from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.http import JsonResponse, HttpResponse, Http404
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django.contrib.auth.tokens import default_token_generator
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import get_user_model
from myapp.models import CrimeReport, CaseAssignment, Notification
from myapp.forms import CrimeReportForm
import uuid
import logging 
from django.test import Client
from myapp.utils import send_notification_email
import socket
from django.contrib.auth.models import User
from django.utils import timezone
import random, datetime
from myapp.models import CrimeReport, CaseAssignment, Notification, UserProfile
from myapp.forms import SignUpForm, LoginForm


User = get_user_model()

# GENERAL DASHBOARD REDIRECT
@login_required
def dashboard_redirect(request):
    try:
        user_profile = UserProfile.objects.get(user=request.user)
        role = user_profile.role.lower()

        if role == "admin":
            return redirect("admin_dashboard")
        elif role == "police":
            return redirect("police_dashboard")
        else:
            return redirect("user_dashboard")
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found. Contact admin.")
        return redirect("login")


#HOME PAGES
def home(request):
    return render(request, "index.html")

def about(request):
    return render(request, "about.html")

def contact(request):
    return render(request, "contact.html")

# USER AUTHENTICATION VIEWS
def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "You have successfully created an account!")

            # Send confirmation email
            send_mail(
                "Welcome to the Online Crime Reporting System",
                f"Hello {user.username},\n\nYour account has been created successfully!\n\nBest Regards,\nCrime Report Team",
                "no-reply@crimereport.com",
                [user.email],
                fail_silently=False,
            )

            # Redirect based on role
            return dashboard_redirect(request)
    else:
        form = SignUpForm()
    return render(request, "signup.html", {"form": form})

def custom_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponse("Login successful!")
        else:
            return HttpResponse("Invalid credentials.")
    return render(request, "login.html")

def login_view(request):
    return render(request, 'login.html') 

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("login.html")

def custom_logout(request):
    logout(request)
    return redirect('login.html')  # Redirect to the login page after logout

#setup logging
logger = logging.getLogger(__name__)

# CRIME REPORTS
@login_required
def create_crime_report(request):
    if request.method == 'POST':
        form = CrimeReportForm(request.POST, request.FILES)
        if form.is_valid():
            crime_report = form.save(commit=False)
            crime_report.OB_number = f"OB-{uuid.uuid4().hex[:8].upper()}"  # Unique OB Number
            crime_report.user = request.user
            crime_report.save()           

            # Create notification for user
            Notification.objects.create(
                user=request.user,
                message=f"Your crime report has been submitted successfully. OB Number: {crime_report.OB_number}"
            )

            messages.success(request, f'Crime reported successfully! OB Number: {crime_report.OB_number}')
            return redirect('dashboard')
        else:
            messages.error(request, "There was a problem with your form. Please correct the errors below.")
    else:
        form = CrimeReportForm()

    return render(request, 'create_crime_report.html', {'form': form})

@login_required
def delete_crime_report(request, report_id):
    report = get_object_or_404(CrimeReport, id=report_id)
    if request.user == report.reporter or request.user.is_staff:
        report.delete()
        messages.success(request, "Crime report deleted successfully.")
    else:
        messages.error(request, "You are not authorized to delete this report.")
    return redirect("crime_reports_list")


#  CASE MANAGEMENT
@login_required
def case_list(request):
    search_query = request.GET.get("search", "")
    status_filter = request.GET.get("status", "")
    cases = CaseAssignment.objects.all()

    if search_query.isdigit():
        cases = cases.filter(id=int(search_query)) | cases.filter(assigned_to__username__icontains=search_query)
    else:
        cases = cases.filter(assigned_to__username__icontains=search_query)

    if status_filter:
        cases = cases.filter(status=status_filter)

    return render(request, "case_list.html", {"cases": cases})

@login_required
def update_case_status(request, case_id):
    case = get_object_or_404(CaseAssignment, id=case_id)

    if request.user != case.assigned_to:
        messages.error(request, "You are not authorized to update this case.")
        return redirect("case_detail", case_id=case.id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in ["in_progress", "resolved"]:
            case.status = new_status
            case.save()
            Notification.objects.create(
                recipient=case.report.reporter,
                message=f"Your reported case (ID: {case.report.id}) is now {new_status.replace('_', ' ').title()}."
            )
            messages.success(request, "Case status updated successfully!")
            return redirect("case_detail", case_id=case.id)

    return render(request, "update_case.html", {"case": case})

@login_required
def case_detail(request, case_id):
    case = get_object_or_404(CaseAssignment, id=case_id)
    return render(request, "case_detail.html", {"case": case})


# NOTIFICATIONS
@login_required
def notification_list(request):
    notifications = Notification.objects.filter(recipient=request.user)
    return render(request, "notification_list.html", {"notifications": notifications})

# MESSAGES
@login_required
def message_list(request):
    return render(request, "message_list.html")

# ERROR HANDLING
def error_404_view(request, exception):
    return render(request, "404.html", status=404)

def error_500_view(request):
    return render(request, "500.html", status=500)

def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')

def user_dashboard(request):
    return render(request, 'user_dashboard.html')

def police_dashboard(request):
    return render(request, 'police_dashboard.html')

def crime_reports_list(request):
    reports = CrimeReport.objects.all()
    return render(request, 'crime_reports_list.html', {'reports': reports})

def crime_report_detail(request, report_id):
    report = get_object_or_404(CrimeReport, id=report_id)
    return render(request, 'crime_report_detail.html', {'report': report})

def assign_case(request, report_id):
    report = get_object_or_404(CrimeReport, id=report_id)
    
    if request.method == "POST":
        officer_id = request.POST.get("officer_id")
        officer = get_object_or_404(User, id=officer_id)
        CaseAssignment.objects.create(crime_report=report, assigned_officer=officer)
        return redirect("case_list")  # Redirect to a case list page
    
    officers = User.objects.filter(role="officer")  # Filter officers
    return render(request, "assign_case.html", {"report": report, "officers": officers})


def notify_user(request):
    user_email = request.GET.get('email', None)  # Get email from request (modify as needed)
    
    if not user_email:
        return JsonResponse({"error": "User email is required"}, status=400)

    try:
        # Attempt to get the fully qualified domain name
        domain = socket.getfqdn()
        print(f"Domain: {domain}")

        # Send notification email
        send_notification_email(
            subject="Account Registered",
            message=f"Your account has been successfully registered.\n\nServer: {domain}",
            recipient_email=user_email
        )

        return render(request, 'success.html')  # Success page
    except Exception as e:
        print(f"Error: {e}")
        return JsonResponse({"error": "An error occurred while sending the notification."}, status=500)

def manage_users(request):
    def manage_users(request):
     if not request.user.is_superuser:
        raise Http404("You are not authorized to view this page.")
    
    users = User.objects.all()  # Fetch all users (adjust according to your needs)
    return render(request, 'manage_users.html', {'users': users})

# View to promote a user
def promote_user(request, user_id):
    if not request.user.is_superuser:
        raise Http404("You are not authorized to perform this action.")

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        raise Http404("User not found.")
    
    # Assuming you have a 'role' field or similar to manage user roles
    user.profile.role = 'Admin'  # Example of promoting a user to Admin role
    user.profile.save()
    messages.success(request, f'{user.username} has been promoted to Admin.')

    return redirect('manage_users')

# View to demote a user
def demote_user(request, user_id):
    if not request.user.is_superuser:
        raise Http404("You are not authorized to perform this action.")

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        raise Http404("User not found.")

    # Assuming you have a 'role' field or similar to manage user roles
    user.profile.role = 'User'  # Example of demoting a user to regular User
    user.profile.save()
    messages.success(request, f'{user.username} has been demoted to User.')

    return redirect('manage_users')

# View to delete a user
def delete_user(request, user_id):
    if not request.user.is_superuser:
        raise Http404("You are not authorized to perform this action.")
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        raise Http404("User not found.")
    
    user.delete()
    messages.success(request, f'{user.username} has been deleted from the system.')

    return redirect('manage_users')
    

def incident_categories(request):
    return render(request, 'incident_categories.html')

otp_store = {}

def forgot_password(request):
    message = ""
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = User.objects.get(email=email)
            otp = random.randint(100000, 999999)
            otp_store[email] = {'otp': str(otp), 'time': timezone.now()}

            # Send email
            send_mail(
                'Password Reset OTP',
                f'Your OTP is: {otp}',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            request.session['reset_email'] = email
            return redirect('verify_otp')

        except User.DoesNotExist:
            message = "No account found with this email."

    return render(request, 'accounts/forgot-password.html', {'message': message})

def verify_otp(request):
    email = request.session.get('reset_email')
    if not email:
        return redirect('forgot_password')

    if request.method == "POST":
        user_otp = request.POST.get("otp")
        real_otp = otp_store.get(email, {}).get("otp")

        if real_otp == user_otp:
            return redirect('reset_password')
        else:
            return render(request, 'accounts/verify-otp.html', {'error': "Incorrect OTP"})

    return render(request, 'accounts/verify-otp.html')

def reset_password(request):
    email = request.session.get('reset_email')
    if not email:
        return redirect('forgot_password')

    if request.method == "POST":
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            return render(request, 'accounts/reset-password.html', {'error': "Passwords do not match"})

        user = User.objects.get(email=email)
        user.set_password(password1)
        user.save()

        # Clear session
        del request.session['reset_email']
        otp_store.pop(email, None)

        return redirect('login')  # or a success page

    return render(request, 'accounts/reset-password.html')

def manage_reports(request):
    reports = CrimeReport.objects.all().order_by('-created_at')
    return render(request, 'manage_reports.html', {'reports': reports})

def view_report(request, report_id):
    report = get_object_or_404(CrimeReport, pk=report_id)
    return render(request, 'view_report.html', {'report': report})

# Edit a report
def edit_report(request, report_id):
    report = get_object_or_404(CrimeReport, pk=report_id)
    if request.method == 'POST':
        report.title = request.POST['title']
        report.description = request.POST['description']
        report.status = request.POST['status']
        report.save()
        return redirect('manage_reports')
    return render(request, 'edit_report.html', {'report': report})

# Delete a report
def delete_report(request, report_id):
    report = get_object_or_404(CrimeReport, pk=report_id)
    report.delete()
    return redirect('manage_reports')

def report_crime(request):
    if request.method == "POST":
        # Process the form data
        # Assuming form data is valid, do something with it, such as saving it to the database
        messages.success(request, "Information successfully recorded!")  # Add success message
        return redirect('success_page')  # Redirect to a success page or the same page with a message
    return render(request, 'user dashboard.html')

def submit_report(request):
    if request.method == 'POST':
        form = CrimeReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.user = request.user
            report.ob_number = generate_ob_number()  # your OB number logic
            report.save()
            return render(request, 'report_form.html', {'form': CrimeReportForm(), 'ob_number': report.ob_number})
    else:
        form = CrimeReportForm()
    return render(request, 'report_form.html', {'form': form})


@login_required
def get_notifications(request):
    notifications = Notification.objects.filter(user=request.user, is_seen=False).order_by('-timestamp')[:10]
    data = {
        "notifications": [
            {"message": n.message, "timestamp": n.timestamp.strftime('%Y-%m-%d %H:%M')}
            for n in notifications
        ]
    }
    return JsonResponse(data)

@login_required
def fetch_notifications(request):
    # Get unread notifications from the database
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-timestamp')[:5]

    # Format the data
    data = [
        {
            "message": n.message,
            "timestamp": n.timestamp.strftime("%Y-%m-%d %H:%M")
        }
        for n in notifications
    ]

    # Return as JSON
    return JsonResponse({"notifications": data})

def dashboard(request):
    notifications = Notification.objects.filter(user=request.user, is_read=False)
    return render(request, 'dashboard.html', {'notifications': notifications})

def send_notification(user, message):
    """
    Creates an in-app notification for the given user.
    """
    if not isinstance(user, User):
        raise ValueError("Expected a user instance")
    
    notification = Notification.objects.create(
        user=user,
        message=message
    )
    return notification

@login_required
def unread_notifications(request):
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-timestamp')
    data = {
        "count": notifications.count(),
        "notifications": [
            {"id": n.id, "message": n.message, "timestamp": n.timestamp.strftime('%Y-%m-%d %H:%M')}
            for n in notifications
        ]
    }
    return JsonResponse(data)

@login_required
def mark_notification_read(request, pk):
    notif = Notification.objects.get(pk=pk, user=request.user)
    notif.is_read = True
    notif.save()
    return JsonResponse({"status": "success"})

def generate_ob_number():
    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = random.randint(100, 999)
    return f"OB{timestamp}{random_part}"