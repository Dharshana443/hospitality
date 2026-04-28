from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Patient Profile (extends User)
class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    date_of_birth = models.DateField()
    emergency_contact = models.CharField(max_length=15)
    
    def __str__(self):
        return self.user.username

# Doctor Profile
class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    available_from = models.TimeField(default='09:00')
    available_to = models.TimeField(default='17:00')
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()}"

# Appointment
class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.patient.user.username} - {self.doctor.user.username} on {self.date}"

# Medical History
class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True)
    diagnosis = models.TextField()
    prescription = models.TextField()  # e-prescribing
    medications = models.TextField(blank=True)
    allergies = models.TextField(blank=True)
    date = models.DateField(default=timezone.now)
    
    def __str__(self):
        return f"Record for {self.patient.user.username} on {self.date}"

# Billing
class Bill(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    appointment = models.OneToOneField(Appointment, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid = models.BooleanField(default=False)
    payment_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Bill {self.id} - {self.patient.user.username} - ${self.amount}"