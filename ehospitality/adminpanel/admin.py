from django.contrib import admin

# Register your models here.

from django.contrib import admin
from .models import Facility, AdminAppointment

admin.site.register(Facility)
admin.site.register(AdminAppointment)

