from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from myapp.models import User
from .models import Notification

admin.site.register(User, UserAdmin)
admin.site.register(Notification)


