from django.contrib import admin
from .models import Patient, Doctor, Appointment, MedicalRecord, Bill

admin.site.register(Patient)
admin.site.register(Doctor)
admin.site.register(Appointment)
admin.site.register(MedicalRecord)
admin.site.register(Bill)