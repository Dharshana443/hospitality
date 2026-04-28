from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Patient, Doctor, Appointment, MedicalRecord, Bill
from .forms import PatientRegistrationForm, AppointmentForm, PrescriptionForm
from django.utils import timezone

# ---------- Home ----------
def home(request):
    return render(request, 'myapp/home.html')

# ---------- Patient Registration ----------
def register_patient(request):
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            # Create patient profile
            Patient.objects.create(
                user=user,
                phone=request.POST.get('phone'),
                address=request.POST.get('address'),
                date_of_birth=request.POST.get('date_of_birth'),
                emergency_contact=request.POST.get('emergency_contact')
            )
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('patient_dashboard')
    else:
        form = PatientRegistrationForm()
    return render(request, 'myapp/register.html', {'form': form})

# ---------- Login / Logout ----------
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if hasattr(user, 'patient'):
                return redirect('patient_dashboard')
            elif hasattr(user, 'doctor'):
                return redirect('doctor_dashboard')
            else:
                return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'myapp/login.html')

def user_logout(request):
    logout(request)
    return redirect('home')

# ---------- Patient Dashboard ----------
@login_required
def patient_dashboard(request):
    patient = request.user.patient
    appointments = Appointment.objects.filter(patient=patient).order_by('-date')
    medical_records = MedicalRecord.objects.filter(patient=patient).order_by('-date')
    bills = Bill.objects.filter(patient=patient)
    return render(request, 'myapp/patient_dashboard.html', {
        'appointments': appointments,
        'medical_records': medical_records,
        'bills': bills
    })

# ---------- Book Appointment ----------
@login_required
def book_appointment(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user.patient
            appointment.save()
            messages.success(request, "Appointment booked successfully!")
            return redirect('patient_dashboard')
    else:
        form = AppointmentForm()
    doctors = Doctor.objects.all()
    return render(request, 'myapp/book_appointment.html', {'form': form, 'doctors': doctors})

# ---------- Cancel Appointment ----------
@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, patient=request.user.patient)
    appointment.status = 'cancelled'
    appointment.save()
    messages.warning(request, "Appointment cancelled")
    return redirect('patient_dashboard')

# ---------- Doctor Dashboard ----------
@login_required
def doctor_dashboard(request):
    doctor = request.user.doctor
    appointments = Appointment.objects.filter(doctor=doctor, status='confirmed').order_by('date', 'time')
    return render(request, 'myapp/doctor_dashboard.html', {
        'appointments': appointments,
        'doctor': doctor
    })

# ---------- Add Prescription (E-Prescribing) ----------
@login_required
def add_prescription(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=request.user.doctor)
    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.patient = appointment.patient
            record.doctor = request.user.doctor
            record.save()
            appointment.status = 'completed'
            appointment.save()
            messages.success(request, "Prescription added successfully")
            return redirect('doctor_dashboard')
    else:
        form = PrescriptionForm()
    return render(request, 'myapp/add_prescription.html', {'form': form, 'appointment': appointment})

# ---------- Admin Dashboard (User Management) ----------
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('home')
    patients = Patient.objects.all()
    doctors = Doctor.objects.all()
    appointments = Appointment.objects.all()
    return render(request, 'myapp/admin_dashboard.html', {
        'patients': patients,
        'doctors': doctors,
        'appointments': appointments
    })