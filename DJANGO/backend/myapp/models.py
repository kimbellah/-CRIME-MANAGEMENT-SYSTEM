from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

# Extend Django's AbstractUser to Add User Roles
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE
    ROLE_CHOICES = [
        ('citizen', 'Citizen'),
        ('police', 'Police Officer'),
        ('admin', 'Administrator'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='citizen')

    groups = models.ManyToManyField(
        "auth.Group",
        related_name="custom_user_set",  # Avoids conflict
        blank=True
    )
    
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="custom_user_permissions_set",  # Avoids conflict
        blank=True
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

# Incident Categories (Defined by Admin)
class IncidentCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

# Crime Report Model
class CrimeReport(models.Model):
    OB_number = models.CharField(max_length=100, unique=True, editable=False, default='PENDING')
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=1)
    crime_type = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=255)
    date_time_occurred = models.DateTimeField()
    date_time_reported = models.DateTimeField(auto_now_add=True)
    evidence = models.FileField(upload_to='evidence/', blank=True, null=True)
    witness_name = models.CharField(max_length=100, blank=True, null=True)
    witness_id = models.CharField(max_length=20, blank=True, null=True)
    witness_phone = models.CharField(max_length=15, blank=True, null=True)
    witness_address = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, choices=[('Pending', 'Pending'), ('Under Investigation', 'Under Investigation'), ('Resolved', 'Resolved')], default='Pending')

    def save(self, *args, **kwargs):
        if not self.OB_number:
            self.OB_number = f"OB-{uuid.uuid4().hex[:8]}"
        super().save(*args, **kwargs)

    def generate_OB_number(self):
        # Customize this logic if you want a specific OB format
        return f"OB{uuid.uuid4().hex[:8].upper()}"    

    def __str__(self):
        return f"{self.OB_number} - {self.crime_type}"

# Case Assignment Model (Police Officers Assigned to Cases)
class CaseAssignment(models.Model):
    STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('closed', 'Closed'),
    ]

    report = models.OneToOneField(CrimeReport, on_delete=models.CASCADE, related_name='assignment')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'police'})
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Case {self.report.id} assigned to {self.assigned_to.username}"

# Notifications Model (For Alerts & Case Updates)
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='crime_reports')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
         return f"{self.user.username} - {self.message[:20]}"

class User(AbstractUser):
    email = models.EmailField(unique=True)

    # Fix the clashes by adding related_name to groups and user_permissions
    groups = models.ManyToManyField(
        "auth.Group",
        related_name="User_set",  # Change from 'user_set'
        blank=True
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="User_permissions_set",  # Change from 'user_set'
        blank=True
    )

    def __str__(self):
        return self.username
