# Django Core Imports
from django.shortcuts import render, redirect, HttpResponseRedirect, get_object_or_404
from django.http import HttpResponse, JsonResponse, FileResponse
from django.contrib import messages
from django.db.models import Q, Max
from django.core.mail import EmailMessage, send_mail
from django.conf import settings
from django.apps import apps
from django.utils import timezone
from django.urls import reverse, reverse_lazy
from django.contrib.auth.views import PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.models import User
from django.views import View
from django.views.decorators.http import require_GET
from django.templatetags.static import static
from django.http import JsonResponse 
import requests
# Models and Forms
from .models import *
from .forms import *
#from .models import Haematology, BloodSugar, Kidney, Urine, HIV, Microalbumin  # ✅ Models को import करें

# Reports Imports
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from pathoapp.reports.haematology_report import HaematologyReport
from .reports.bloodsugar_report import BloodSugarReport
from .reports.kidney_report import KidneyReport
from .reports.urine_report import UrineReport
from .reports.hiv_report import HivReport
from .reports.microalbumin_report import MicroalbuminReport
from pathoapp.models import Haematology, Pathoinfo 
# Other Utilities
import os
from io import BytesIO

# Authentication Views
class ForgotPasswordView(View):
    def get(self, request):
        form = ForgotPasswordForm()
        return render(request, 'pathoapp/forgot_password.html', {'form': form})

    def post(self, request):
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.filter(email=email).first()
            if user:
                # Generate token and send email
                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                reset_url = request.build_absolute_uri(
                    reverse('reset_password', kwargs={'uidb64': uid, 'token': token})
                )
                subject = "Password Reset Request"
                message = f"Click the link below to reset your password:\n\n{reset_url}"
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email])
                messages.success(request, "Password reset link has been sent to your email.")
            else:
                messages.error(request, "No user found with this email address.")
            return redirect('forgot_password')
        return render(request, 'pathoapp/forgot_password.html', {'form': form})

class ResetPasswordView(View):
    def get(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
            if default_token_generator.check_token(user, token):
                form = ResetPasswordForm(user)
                return render(request, 'reset_password.html', {'form': form})
            else:
                messages.error(request, "Invalid or expired token.")
                return redirect('forgot_password')
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            messages.error(request, "Invalid link.")
            return redirect('forgot_password')

    def post(self, request, uidb64, token):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
            if default_token_generator.check_token(user, token):
                form = ResetPasswordForm(user, request.POST)
                if form.is_valid():
                    form.save()
                    messages.success(request, "Your password has been reset successfully.")
                    return redirect('login')
                else:
                    return render(request, 'reset_password.html', {'form': form})
            else:
                messages.error(request, "Invalid or expired token.")
                return redirect('forgot_password')
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            messages.error(request, "Invalid link.")
            return redirect('forgot_password')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'pathoapp/login.html')

@login_required
def password_change(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')

        # Check if the old password is correct
        if not request.user.check_password(old_password):
            messages.error(request, 'Your old password was entered incorrectly. Please try again.')
            return redirect('password_change')

        # Check if new passwords match
        if new_password1 != new_password2:
            messages.error(request, 'The new passwords do not match. Please try again.')
            return redirect('password_change')

        # Change the password
        request.user.set_password(new_password1)
        request.user.save()

        # Update session to prevent logout
        update_session_auth_hash(request, request.user)

        messages.success(request, 'Your password has been changed successfully!')
        return redirect('home')

    return render(request, 'pathoapp/change_password.html')

def user_logout(request):
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('login')

def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 == password2:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
                return redirect('signup')
            elif User.objects.filter(email=email).exists():
                messages.error(request, 'Email already exists.')
                return redirect('signup')
            else:
                user = User.objects.create_user(username=username, email=email, password=password1)
                user.save()
                messages.success(request, 'Account created successfully. Please login.')
                return redirect('login')
        else:
            messages.error(request, 'Passwords do not match.')
            return redirect('pathoapp/signup')
    else:
        return render(request, 'pathoapp/signup.html')
    
# General Views
@login_required(login_url='login')
def home(request):
    return render(request, 'pathoapp/home.html')

def About(request):
    return render(request, 'pathoapp/about.html')

def Contact(request):
    return render(request, 'pathoapp/contact.html')

def Index(request):
    return render(request, 'pathoapp/index.html')

# Doctor and Patient Views
def adddoctor(request):
    if request.method == 'POST':
        fm = DoctorForm(request.POST)
        if fm.is_valid():
           fm.save()
        messages.add_message(request, messages.SUCCESS, 'Data Saved Successfully !!!')
        fm = DoctorForm() #data save hone ke baad phir se blank form aa jaye isliye
            
    else:
        fm = DoctorForm()
    doctor = Doctor.objects.all()
    return render(request, 'pathoapp/adddoctor.html',{'form':fm, 'doc':doctor})

def deletedoctor(request, doctorname):  # Accept 'doctorname' as a parameter
    if request.method == 'POST':
        Doctor.objects.filter(doctorname=doctorname).delete()  # Filter by doctorname and delete
        messages.add_message(request, messages.SUCCESS, 'Doctor Deleted Successfully !!!')
    return redirect('adddoctor')  # Redirect to 'adddoctor' page after deletion

def get_doctor_email(request):
    doctor_name = request.GET.get('doctorname', None)  # Get doctorname from AJAX request

    if doctor_name:
        try:
            doctor = Doctor.objects.get(doctorname=doctor_name)  # Fetch doctor by name
            return JsonResponse({'email': doctor.email})  # Return email in JSON format
        except Doctor.DoesNotExist:
            return JsonResponse({'email': ''})  # Return empty string if doctor does not exist
    return JsonResponse({'email': ''})



def addpatient(request):
    doctors = Doctor.objects.all()  # Fetch all doctors for dropdown

    # Calculate the next patientid
    last_patient = PatientMaster.objects.order_by('-patientid').first()
    next_patientid = 1 if last_patient is None else last_patient.patientid + 1

    if request.method == 'POST':
        # Extract form data
        patientid = request.POST['patientid']
        patientname = request.POST['patientname']
        age = request.POST['age']
        gender = request.POST['gender']
        mobile = request.POST['mobile']
        email = request.POST['email']
        address = request.POST['address']
        recondate = request.POST['recondate']
        doctor_name = request.POST['refbydoctor']  # Get selected doctor from dropdown

        try:
            # Fetch doctor instance by doctorname (since it's the primary key)
            doctor = Doctor.objects.get(doctorname=doctor_name)

            # Create a new PatientMaster record
            PatientMaster.objects.create(
                patientid=patientid,
                patientname=patientname,
                age=age,
                gender=gender,
                mobile=mobile,
                email=email,
                address=address,
                recondate=recondate,
                refbydoctor=doctor  # Save doctor reference
            )
            messages.success(request, 'Patient added successfully!')
            return redirect('viewpatient')  # Redirect to view patient after saving
        except Doctor.DoesNotExist:
            messages.error(request, 'Selected doctor does not exist.')
            return render(request, 'pathoapp/addpatient.html', {'error': 'yes', 'doctors': doctors, 'next_patientid': next_patientid})
        except Exception as e:
            messages.error(request, f'Something went wrong, please try again. Error: {str(e)}')
            return render(request, 'pathoapp/addpatient.html', {'error': 'yes', 'doctors': doctors, 'next_patientid': next_patientid})

    # Pass the next_patientid and doctors to the template
    return render(request, 'pathoapp/addpatient.html', {'doctors': doctors, 'error': 'no', 'next_patientid': next_patientid})

def viewpatient(request):
    # Fetch all patient records including related doctor details
    patients = PatientMaster.objects.select_related('refbydoctor').all()

    # Pass the patient data to the template
    context = {
        'patients': patients
    }
    return render(request, 'pathoapp/viewpatient.html', context)

def deletepatient(request, patientid):
       # Get the patient object, or return a 404 if not found
    patient_data = get_object_or_404(PatientMaster, patientid=patientid)

    if request.method == 'POST':
        # Delete the patient record
        patient_data.delete()
        messages.success(request, "Record deleted successfully!")
        return redirect('viewpatient')
    return redirect('viewpatient')



def updatepatient(request, patientid):
    # Get the patient instance
    patient = get_object_or_404(PatientMaster, patientid=patientid)
    doctors = Doctor.objects.all()  # Fetch all doctors for dropdown

    if request.method == 'POST':
        # Update patient data from form
        patient.patientname = request.POST['patientname']
        patient.recondate = request.POST['recondate']
        patient.age = request.POST['age']
        patient.gender = request.POST['gender']
        patient.mobile = request.POST['mobile']
        patient.email = request.POST['email']
        patient.address = request.POST['address']
        doctor_name = request.POST['refbydoctor']
        patient.refbydoctor = get_object_or_404(Doctor, doctorname=doctor_name)

        try:
            patient.save()  # Save updated patient information
            messages.success(request, 'Patient updated successfully!')
            return redirect('viewpatient')  # Redirect back to the view patient page
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')

    # Render the update form with patient and doctor data
    return render(request, 'pathoapp/updatepatient.html', {'patient': patient, 'doctors': doctors})

#test views

def addhaematology(request):
    next_test_id = 1  # Default value
    patients = PatientMaster.objects.all()

    if request.method == 'POST':
        form = HaematologyForm(request.POST)  # Pass request.POST to the form
        if form.is_valid():
            patient_id = request.POST.get('patient_id')
            try:
                patient = PatientMaster.objects.get(pk=patient_id)
                doctor = patient.refbydoctor
                haematology_test = form.save(commit=False)
                haematology_test.patient = patient
                haematology_test.doctor = doctor
                haematology_test.patientname = patient.patientname
                haematology_test.age = patient.age
                haematology_test.gender = patient.gender
                haematology_test.mobile = patient.mobile
                haematology_test.email = patient.email
                haematology_test.save()

                # Get the next test ID
                next_test_id_url = reverse('get_next_test_id', args=['Haematology'])
                response = requests.get(request.build_absolute_uri(next_test_id_url))
                if response.status_code == 200:
                    next_test_id = response.json().get('next_test_id', 1)
                else:
                    next_test_id = 1

                # Get checkbox values for sending emails
                send_patient_email = request.POST.get('send_patient_email') == 'on'
                send_doctor_email = request.POST.get('send_doctor_email') == 'on'

                # Generate PDF Report as a BytesIO object
                pdf_buffer = BytesIO()
                pathology_info = {
                    'name': 'Your Pathology Center Name',
                    'add1': 'Address Line 1',
                    'add2': 'Address Line 2',
                    'city': 'City',
                    'mobile': '1234567890',
                }
                report = HaematologyReport(pdf_buffer, haematology_test)
                report.generate(pathology_info)

                # Send email to patient if checked
                if send_patient_email and patient.email:
                    email = EmailMessage(
                        'Haematology Test Result',
                        f'Dear {patient.patientname}, your haematology test (ID: {next_test_id}) has been added successfully. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [patient.email]
                    )
                    email.attach(f'hae_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the patient.')

                # Reset the buffer for the next email
                pdf_buffer.seek(0)

                # Send email to doctor if checked
                if send_doctor_email and doctor and doctor.email:
                    email = EmailMessage(
                        'Haematology Test Notification',
                        f'Dear {doctor.doctorname}, a new haematology test for patient {patient.patientname} (ID: {next_test_id}) has been recorded. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [doctor.email]
                    )
                    email.attach(f'haematology_report_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the doctor.')

                messages.success(request, 'Haematology test added successfully.')
                return redirect('viewhaematology')
            except PatientMaster.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            # If the form is invalid, retain the form data and show a pop-up message
            if 'test_date' in form.errors:
                messages.error(request, 'Please select a date for the test.')
            else:
                messages.error(request, 'Invalid form submission. Please check the data.')
    else:
        # For GET requests, fetch the next test_id
        next_test_id_url = reverse('get_next_test_id', args=['Haematology'])
        response = requests.get(request.build_absolute_uri(next_test_id_url))
        if response.status_code == 200:
            next_test_id = response.json().get('next_test_id', 1)
        else:
            next_test_id = 1

        # Initialize the form with the next_test_id
        form = HaematologyForm(initial={'test_id': next_test_id})

    return render(request, 'pathoapp/addhaematology.html', {'form': form, 'next_test_id': next_test_id, 'patients': patients})

def viewhaematology(request):
    # Fetch all Haematology tests from the database
    haematology_tests = Haematology.objects.all()

    # Pass the test data to the template for rendering
    return render(request, 'pathoapp/viewhaematology.html', {
        'haematology_tests': haematology_tests
    })

def updatehaematology(request, test_id):
    haematology_test = get_object_or_404(Haematology, test_id=test_id)

    if request.method == 'POST':
        form = HaematologyForm(request.POST, instance=haematology_test)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data updated successfully!')
            return redirect('viewhaematology')  # Redirect to the Haematology list page
    else:
        form = HaematologyForm(instance=haematology_test)

    # ✅ Fetch related doctor data
    patient_data = haematology_test.patient
    doctor_data = haematology_test.patient.refbydoctor if haematology_test.patient else None

    return render(request, 'pathoapp/updatehaematology.html', {
        'form': form,
        'test_id': test_id,
        'patient_data': patient_data,
        'doctor_data': doctor_data  # ✅ Pass doctor data to template
    })

def deletehaematology(request, test_id):
    # Get the Haematology test record to be deleted
    haematology_test = get_object_or_404(Haematology, test_id=test_id)
    
    # Delete the record
    haematology_test.delete()
    
    # Add a success message
    messages.success(request, 'Haematology test deleted successfully.')
    
    # Redirect to the view page
    return redirect('viewhaematology')

def get_patient_data(request):
    patient_id = request.GET.get('patient_id')
    if patient_id:
        try:
            # Fetch the patient record
            patient = PatientMaster.objects.get(pk=patient_id)
            
            # Fetch the referring doctor's details
            doctor_name = patient.refbydoctor.doctorname  # Doctor's name
            doctor_email = patient.refbydoctor.email  # Doctor's email
            
            # Prepare the response data
            data = {
                'patientname': patient.patientname,
                'age': patient.age,
                'gender': patient.gender,
                'mobile': patient.mobile,
                'email': patient.email,  # Patient's email
                'doctorname': doctor_name,  # Referring doctor's name
                'doctoremail': doctor_email,  # Referring doctor's email
            }
            return JsonResponse(data)
        except PatientMaster.DoesNotExist:
            return JsonResponse({'error': 'Patient not found'}, status=404)
    return JsonResponse({'error': 'Invalid request'}, status=400)

#Yeh file sirf request handling aur response return karne ke liye hogi. 
# Isme haematology_report.py se HaematologyReport class import ki jayegi.
def generate_haematology_report(request, test_id):
    # Fetch the Haematology test
    haematology_test = get_object_or_404(Haematology, test_id=test_id)

    # Fetch pathology info
    pathology_info = Pathoinfo.objects.first()

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="haematology_report_{test_id}.pdf"'

    # Create the report
    report = HaematologyReport(response, haematology_test)
    report.generate(pathology_info)  # Pass the Pathoinfo instance
    return response


        
def addbloodsugar(request):
    # Initialize next_test_id with a default value
    next_test_id = 1  # Default value

    # Fetch all patients from the PatientMaster model
    patients = PatientMaster.objects.all()

    if request.method == 'POST':
        form = BloodSugarForm(request.POST)
        if form.is_valid():
            patient_id = request.POST.get('patient_id')  # Get patient_id from the form
            try:
                # Fetch the PatientMaster instance using the patient_id
                patient = PatientMaster.objects.get(pk=patient_id)

                # Fetch the Doctor instance using the doctor name
                doctor = patient.refbydoctor  # Get the doctor from the patient's refbydoctor field

                # Create a BloodSugar instance without saving it yet
                bloodsugar_test = form.save(commit=False)
                bloodsugar_test.patient = patient
                bloodsugar_test.doctor = doctor  # Assign the doctor

                # Populate the BloodSugar instance with data from PatientMaster
                bloodsugar_test.patientname = patient.patientname
                bloodsugar_test.age = patient.age
                bloodsugar_test.gender = patient.gender
                bloodsugar_test.mobile = patient.mobile
                bloodsugar_test.email = patient.email

                # Save the BloodSugar instance
                bloodsugar_test.save()

                # Fetch the next test_id after saving the data
                next_test_id_url = reverse('get_next_test_id', args=['BloodSugar'])
                response = requests.get(request.build_absolute_uri(next_test_id_url))
                if response.status_code == 200:
                    next_test_id = response.json().get('next_test_id', 1)
                else:
                    next_test_id = 1  # Fallback in case of error

                # Get checkbox values for sending emails
                send_patient_email = request.POST.get('send_patient_email') == 'on'
                send_doctor_email = request.POST.get('send_doctor_email') == 'on'

                # Generate PDF Report as a BytesIO object
                pdf_buffer = BytesIO()
                pathology_info = {
                    'name': 'Your Pathology Center Name',
                    'add1': 'Address Line 1',
                    'add2': 'Address Line 2',
                    'city': 'City',
                    'mobile': '1234567890',
                }
                report = BloodSugarReport(pdf_buffer, bloodsugar_test)
                report.generate(pathology_info)

                # Send email to patient if checked
                if send_patient_email and patient.email:
                    email = EmailMessage(
                        'Blood Sugar Test Result',
                        f'Dear {patient.patientname}, your blood sugar test (ID: {next_test_id}) has been added successfully. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [patient.email]
                    )
                    email.attach(f'bloodsugar_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the patient.')

                # Reset the buffer for the next email
                pdf_buffer.seek(0)

                # Send email to doctor if checked
                if send_doctor_email and doctor and doctor.email:
                    email = EmailMessage(
                        'Blood Sugar Test Notification',
                        f'Dear {doctor.doctorname}, a new blood sugar test for patient {patient.patientname} (ID: {next_test_id}) has been recorded. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [doctor.email]
                    )
                    email.attach(f'bloodsugar_report_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the doctor.')

                messages.success(request, 'Blood Sugar test added successfully.')
                return redirect('viewbloodsugar')  # Redirect to the viewbloodsugar page
            except PatientMaster.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            # Handle invalid form
            if 'test_date' in form.errors:
                messages.error(request, 'Please select a date for the test.')
            else:
                messages.error(request, 'Invalid form submission. Please check the data.')
    else:
        # For GET requests, fetch the next test_id
        next_test_id_url = reverse('get_next_test_id', args=['BloodSugar'])
        response = requests.get(request.build_absolute_uri(next_test_id_url))
        if response.status_code == 200:
            next_test_id = response.json().get('next_test_id', 1)
        else:
            next_test_id = 1  # Fallback in case of error

        # Initialize the form with the next_test_id
        form = BloodSugarForm(initial={'test_id': next_test_id})

    return render(request, 'pathoapp/addbloodsugar.html', {'form': form, 'next_test_id': next_test_id, 'patients': patients})

def viewbloodsugar(request):
    # Fetch all bloodsugar tests from the database
    bloodsugar_tests = BloodSugar.objects.all()

    # Pass the test data to the template for rendering
    return render(request, 'pathoapp/viewbloodsugar.html', {
        'bloodsugar_tests': bloodsugar_tests
    })

def updatebloodsugar(request, test_id):
    bloodsugar_test = get_object_or_404(BloodSugar, test_id=test_id)

    if request.method == 'POST':
        form = BloodSugarForm(request.POST, instance=bloodsugar_test)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data updated successfully!')
            return redirect('viewbloodsugar')  # Redirect to the Haematology list page
    else:
        form = HaematologyForm(instance=bloodsugar_test)

    # ✅ Fetch related doctor data
    patient_data = bloodsugar_test.patient
    doctor_data = bloodsugar_test.patient.refbydoctor if bloodsugar_test.patient else None

    return render(request, 'pathoapp/updatebloodsugar.html', {
        'form': form,
        'test_id': test_id,
        'patient_data': patient_data,
        'doctor_data': doctor_data  # ✅ Pass doctor data to template
    })

def deletebloodsugar(request, test_id):
    # Get the bloodsugar test record to be deleted
    bloodsugar_test = get_object_or_404(BloodSugar, test_id=test_id)
    
    # Delete the record
    bloodsugar_test.delete()
    
    # Add a success message
    messages.success(request, 'BloodSugar test deleted successfully.')
    
    # Redirect to the view page
    return redirect('viewbloodsugar')

def generate_bloodsugar_report(request, test_id):
    # Fetch the Blood Sugar test
    bloodsugar_test = get_object_or_404(BloodSugar, test_id=test_id)
    # Fetch pathology info
    pathology_info = Pathoinfo.objects.first()
    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="bloodsugar_report_{test_id}.pdf"'
    # Create the report
    report = BloodSugarReport(response, bloodsugar_test)
    report.generate(pathology_info)
    return response

def addkidney(request):
    # Initialize next_test_id with a default value
    next_test_id = 1  # Default value
    
    # Fetch all patients from the PatientMaster model
    patients = PatientMaster.objects.all()

    if request.method == 'POST':
        form = KidneyForm(request.POST)
        if form.is_valid():
            patient_id = request.POST.get('patient_id')  # Get patient_id from the form
            try:
                # Fetch the PatientMaster instance using the patient_id
                patient = PatientMaster.objects.get(pk=patient_id)

                # Fetch the Doctor instance using the doctor name
                doctor = patient.refbydoctor  # Get the doctor from the patient's refbydoctor field

                # Create a Kidney instance without saving it yet
                kidney_test = form.save(commit=False)
                kidney_test.patient = patient
                kidney_test.doctor = doctor  # Assign the doctor

                # Populate the Kidney instance with data from PatientMaster
                kidney_test.patientname = patient.patientname
                kidney_test.age = patient.age
                kidney_test.gender = patient.gender
                kidney_test.mobile = patient.mobile
                kidney_test.email = patient.email

                # Save the Kidney instance
                kidney_test.save()

                # Fetch the next test_id after saving the data
                next_test_id_url = reverse('get_next_test_id', args=['Kidney'])
                response = requests.get(request.build_absolute_uri(next_test_id_url))
                if response.status_code == 200:
                    next_test_id = response.json().get('next_test_id', 1)
                else:
                    next_test_id = 1  # Fallback in case of error

                # Get checkbox values for sending emails
                send_patient_email = request.POST.get('send_patient_email') == 'on'
                send_doctor_email = request.POST.get('send_doctor_email') == 'on'

                # Generate PDF Report as a BytesIO object
                pdf_buffer = BytesIO()
                pathology_info = {
                    'name': 'Your Pathology Center Name',
                    'add1': 'Address Line 1',
                    'add2': 'Address Line 2',
                    'city': 'City',
                    'mobile': '1234567890',
                }
                report = KidneyReport(pdf_buffer, kidney_test)
                report.generate(pathology_info)

                # Send email to patient if checked
                if send_patient_email and patient.email:
                    email = EmailMessage(
                        'Kidney Test Result',
                        f'Dear {patient.patientname}, your kidney test (ID: {next_test_id}) has been added successfully. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [patient.email]
                    )
                    email.attach(f'kidney_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the patient.')

                # Reset the buffer for the next email
                pdf_buffer.seek(0)

                # Send email to doctor if checked
                if send_doctor_email and doctor and doctor.email:
                    email = EmailMessage(
                        'Kidney Test Notification',
                        f'Dear {doctor.doctorname}, a new kidney test for patient {patient.patientname} (ID: {next_test_id}) has been recorded. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [doctor.email]
                    )
                    email.attach(f'kidney_report_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the doctor.')

                messages.success(request, 'Kidney test added successfully.')
                return redirect('viewkidney')  # Redirect to the viewkidney page
            except PatientMaster.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            # Handle invalid form
            if 'test_date' in form.errors:
                messages.error(request, 'Please select a date for the test.')
            else:
                messages.error(request, 'Invalid form submission. Please check the data.')
    else:
        # For GET requests, fetch the next test_id
        next_test_id_url = reverse('get_next_test_id', args=['Kidney'])
        response = requests.get(request.build_absolute_uri(next_test_id_url))
        if response.status_code == 200:
            next_test_id = response.json().get('next_test_id', 1)
        else:
            next_test_id = 1  # Fallback in case of error

        # Initialize the form with the next_test_id
        form = KidneyForm(initial={'test_id': next_test_id})

    return render(request, 'pathoapp/addkidney.html', {'form': form, 'next_test_id': next_test_id, 'patients': patients})

def viewkidney(request):
    # Fetch all kidney tests from the database
    kidney_tests = Kidney.objects.all()

    # Pass the test data to the template for rendering
    return render(request, 'pathoapp/viewkidney.html', {
        'kidney_tests': kidney_tests
    })

def updatekidney(request, test_id):
    kidney_test = get_object_or_404(Kidney, test_id=test_id)

    if request.method == 'POST':
        form = KidneyForm(request.POST, instance=kidney_test)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data updated successfully!')
            return redirect('viewkidney')  # Redirect to the Haematology list page
    else:
        form = KidneyForm(instance=kidney_test)

    # ✅ Fetch related doctor data
    patient_data = kidney_test.patient
    doctor_data = kidney_test.patient.refbydoctor if kidney_test.patient else None

    return render(request, 'pathoapp/updatekidney.html', {
        'form': form,
        'test_id': test_id,
        'patient_data': patient_data,
        'doctor_data': doctor_data  # ✅ Pass doctor data to template
    })

def deletekidney(request, test_id):
    # Get the kidney test record to be deleted
    kidney_test = get_object_or_404(Kidney, test_id=test_id)
    
    # Delete the record
    kidney_test.delete()
    
    # Add a success message
    messages.success(request, 'kidney test deleted successfully.')
    
    # Redirect to the view page
    return redirect('viewkidney')


def generate_kidney_report(request, test_id):
    # Fetch the Kidney test
    kidney_test = get_object_or_404(Kidney, test_id=test_id)

    # Fetch pathology info
    pathology_info = Pathoinfo.objects.first()

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="kidney_report_{test_id}.pdf"'

    # Create the report
    report = KidneyReport(response, kidney_test)
    report.generate(pathology_info)
    return response

def addurine(request):
    # Initialize next_test_id with a default value
    next_test_id = 1  # Default value
    
    # Fetch all patients from the PatientMaster model
    patients = PatientMaster.objects.all()

    if request.method == 'POST':
        form = UrineForm(request.POST)
        if form.is_valid():
            patient_id = request.POST.get('patient_id')  # Get patient_id from the form
            try:
                # Fetch the PatientMaster instance using the patient_id
                patient = PatientMaster.objects.get(pk=patient_id)

                # Fetch the Doctor instance using the doctor name
                doctor = patient.refbydoctor  # Get the doctor from the patient's refbydoctor field

                # Create a Urine instance without saving it yet
                urine_test = form.save(commit=False)
                urine_test.patient = patient
                urine_test.doctor = doctor  # Assign the doctor

                # Populate the Urine instance with data from PatientMaster
                urine_test.patientname = patient.patientname
                urine_test.age = patient.age
                urine_test.gender = patient.gender
                urine_test.mobile = patient.mobile
                urine_test.email = patient.email

                # Save the Urine instance
                urine_test.save()

                # Fetch the next test_id after saving the data
                next_test_id_url = reverse('get_next_test_id', args=['Urine'])
                response = requests.get(request.build_absolute_uri(next_test_id_url))
                if response.status_code == 200:
                    next_test_id = response.json().get('next_test_id', 1)
                else:
                    next_test_id = 1  # Fallback in case of error

                # Get checkbox values for sending emails
                send_patient_email = request.POST.get('send_patient_email') == 'on'
                send_doctor_email = request.POST.get('send_doctor_email') == 'on'

                # Generate PDF Report as a BytesIO object
                pdf_buffer = BytesIO()
                pathology_info = {
                    'name': 'Your Pathology Center Name',
                    'add1': 'Address Line 1',
                    'add2': 'Address Line 2',
                    'city': 'City',
                    'mobile': '1234567890',
                }
                report = UrineReport(pdf_buffer, urine_test)
                report.generate(pathology_info)

                # Send email to patient if checked
                if send_patient_email and patient.email:
                    email = EmailMessage(
                        'Urine Test Result',
                        f'Dear {patient.patientname}, your urine test (ID: {next_test_id}) has been added successfully. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [patient.email]
                    )
                    email.attach(f'urine_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the patient.')

                # Reset the buffer for the next email
                pdf_buffer.seek(0)

                # Send email to doctor if checked
                if send_doctor_email and doctor and doctor.email:
                    email = EmailMessage(
                        'Urine Test Notification',
                        f'Dear {doctor.doctorname}, a new urine test for patient {patient.patientname} (ID: {next_test_id}) has been recorded. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [doctor.email]
                    )
                    email.attach(f'urine_report_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the doctor.')

                messages.success(request, 'Urine test added successfully.')
                return redirect('viewurine')  # Redirect to the viewurine page
            except PatientMaster.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            # Handle invalid form
            if 'test_date' in form.errors:
                messages.error(request, 'Please select a date for the test.')
            else:
                messages.error(request, 'Invalid form submission. Please check the data.')
    else:
        # For GET requests, fetch the next test_id
        next_test_id_url = reverse('get_next_test_id', args=['Urine'])
        response = requests.get(request.build_absolute_uri(next_test_id_url))
        if response.status_code == 200:
            next_test_id = response.json().get('next_test_id', 1)
        else:
            next_test_id = 1  # Fallback in case of error

        # Initialize the form with the next_test_id
        form = UrineForm(initial={'test_id': next_test_id})

    return render(request, 'pathoapp/addurine.html', {'form': form, 'next_test_id': next_test_id, 'patients': patients})


def viewurine(request):
    # Fetch all Urine tests from the database
    urine_test = Urine.objects.all()

    # Pass the test data to the template for rendering
    return render(request, 'pathoapp/viewurine.html', {
        'urine_tests': urine_test
    })

def updateurine(request, test_id):
    urine_test = get_object_or_404(Urine, test_id=test_id)

    if request.method == 'POST':
        form = UrineForm(request.POST, instance=urine_test)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data updated successfully!')
            return redirect('viewurine')  # Redirect to the Haematology list page
    else:
        form = UrineForm(instance=urine_test)

    # ✅ Fetch related doctor data
    patient_data = urine_test.patient
    doctor_data = urine_test.patient.refbydoctor if urine_test.patient else None

    return render(request, 'pathoapp/updateurine.html', {
        'form': form,
        'test_id': test_id,
        'patient_data': patient_data,
        'doctor_data': doctor_data  # ✅ Pass doctor data to template
    })

def deleteurine(request, test_id):
    # Get the Haematology test record to be deleted
    urine_test = get_object_or_404(Urine, test_id=test_id)
    
    # Delete the record
    urine_test.delete()
    
    # Add a success message
    messages.success(request, 'Urine test deleted successfully.')
    
    # Redirect to the view page
    return redirect('viewurine')

def generate_urine_report(request, test_id):
    # Fetch the Urine test
    urine_test = get_object_or_404(Urine, test_id=test_id)

    # Fetch pathology info
    pathology_info = Pathoinfo.objects.first()

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="urine_report_{test_id}.pdf"'

    # Create the report
    report = UrineReport(response, urine_test)
    report.generate(pathology_info)
    return response

def addhiv(request):
    # Initialize next_test_id with a default value
    next_test_id = 1  # Default value
    
    # Fetch all patients from the PatientMaster model
    patients = PatientMaster.objects.all()

    if request.method == 'POST':
        form = HivForm(request.POST)
        if form.is_valid():
            patient_id = request.POST.get('patient_id')  # Get patient_id from the form
            try:
                # Fetch the PatientMaster instance using the patient_id
                patient = PatientMaster.objects.get(pk=patient_id)

                # Fetch the Doctor instance using the doctor name
                doctor = patient.refbydoctor  # Get the doctor from the patient's refbydoctor field

                # Create an Hiv instance without saving it yet
                hiv_test = form.save(commit=False)
                hiv_test.patient = patient
                hiv_test.doctor = doctor  # Assign the doctor

                # Populate the Hiv instance with data from PatientMaster
                hiv_test.patientname = patient.patientname
                hiv_test.age = patient.age
                hiv_test.gender = patient.gender
                hiv_test.mobile = patient.mobile
                hiv_test.email = patient.email

                # Save the Hiv instance
                hiv_test.save()

                # Fetch the next test_id after saving the data
                next_test_id_url = reverse('get_next_test_id', args=['Hiv'])
                response = requests.get(request.build_absolute_uri(next_test_id_url))
                if response.status_code == 200:
                    next_test_id = response.json().get('next_test_id', 1)
                else:
                    next_test_id = 1  # Fallback in case of error

                # Get checkbox values for sending emails
                send_patient_email = request.POST.get('send_patient_email') == 'on'
                send_doctor_email = request.POST.get('send_doctor_email') == 'on'

                # Generate PDF Report as a BytesIO object
                pdf_buffer = BytesIO()
                pathology_info = {
                    'name': 'Your Pathology Center Name',
                    'add1': 'Address Line 1',
                    'add2': 'Address Line 2',
                    'city': 'City',
                    'mobile': '1234567890',
                }
                report = HivReport(pdf_buffer, hiv_test)
                report.generate(pathology_info)

                # Send email to patient if checked
                if send_patient_email and patient.email:
                    email = EmailMessage(
                        'HIV Test Result',
                        f'Dear {patient.patientname}, your HIV test (ID: {next_test_id}) has been added successfully. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [patient.email]
                    )
                    email.attach(f'hiv_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the patient.')

                # Reset the buffer for the next email
                pdf_buffer.seek(0)

                # Send email to doctor if checked
                if send_doctor_email and doctor and doctor.email:
                    email = EmailMessage(
                        'HIV Test Notification',
                        f'Dear {doctor.doctorname}, a new HIV test for patient {patient.patientname} (ID: {next_test_id}) has been recorded. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [doctor.email]
                    )
                    email.attach(f'hiv_report_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the doctor.')

                messages.success(request, 'HIV test added successfully.')
                return redirect('viewhiv')  # Redirect to the viewhiv page
            except PatientMaster.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            if 'test_date' in form.errors:
                messages.error(request, 'Please select a date for the test.')
            else:
                messages.error(request, 'Invalid form submission. Please check the data.')
    else:
        # For GET requests, fetch the next test_id
        next_test_id_url = reverse('get_next_test_id', args=['Hiv'])
        response = requests.get(request.build_absolute_uri(next_test_id_url))
        if response.status_code == 200:
            next_test_id = response.json().get('next_test_id', 1)
        else:
            next_test_id = 1  # Fallback in case of error

        # Initialize the form with the next_test_id
        form = HivForm(initial={'test_id': next_test_id})

    return render(request, 'pathoapp/addhiv.html', {'form': form, 'next_test_id': next_test_id, 'patients': patients})

def viewhiv(request):
    # Fetch all Hiv tests from the database
    hiv_tests = Hiv.objects.all()

    # Pass the test data to the template for rendering
    return render(request, 'pathoapp/viewhiv.html', {
        'hiv_tests': hiv_tests
    })

def updatehiv(request, test_id):
    hiv_test = get_object_or_404(Hiv, test_id=test_id)

    if request.method == 'POST':
        form = HivForm(request.POST, instance=hiv_test)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data updated successfully!')
            return redirect('viewhiv')  # Redirect to the Haematology list page
    else:
        form = HivForm(instance=hiv_test)

    # ✅ Fetch related doctor data
    patient_data = hiv_test.patient
    doctor_data = hiv_test.patient.refbydoctor if hiv_test.patient else None

    return render(request, 'pathoapp/updatehiv.html', {
        'form': form,
        'test_id': test_id,
        'patient_data': patient_data,
        'doctor_data': doctor_data  # ✅ Pass doctor data to template
    })


def deletehiv(request, test_id):
    # Get the Hiv test record to be deleted
    hiv_test = get_object_or_404(Hiv, test_id=test_id)
    
    # Delete the record
    hiv_test.delete()
    
    # Add a success message
    messages.success(request, 'HIV test deleted successfully.')
    
    # Redirect to the view page
    return redirect('viewhiv')

def generate_hiv_report(request, test_id):
    # Fetch the HIV test
    hiv_test = get_object_or_404(Hiv, test_id=test_id)

    # Fetch pathology info
    pathology_info = Pathoinfo.objects.first()

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="hiv_report_{test_id}.pdf"'

    # Create the report
    report = HivReport(response, hiv_test)
    report.generate(pathology_info)

    return response


def addmicroalbumin(request):
    # Initialize next_test_id with a default value
    next_test_id = 1  # Default value
    
    # Fetch all patients from the PatientMaster model
    patients = PatientMaster.objects.all()

    if request.method == 'POST':
        form = MicroalbuminForm(request.POST)
        if form.is_valid():
            patient_id = request.POST.get('patient_id')  # Get patient_id from the form
            try:
                # Fetch the PatientMaster instance using the patient_id
                patient = PatientMaster.objects.get(pk=patient_id)

                # Fetch the Doctor instance using the doctor name
                doctor = patient.refbydoctor  # Get the doctor from the patient's refbydoctor field

                # Create a Microalbumin instance without saving it yet
                microalbumin_test = form.save(commit=False)
                microalbumin_test.patient = patient
                microalbumin_test.doctor = doctor  # Assign the doctor

                # Populate the Microalbumin instance with data from PatientMaster
                microalbumin_test.patientname = patient.patientname
                microalbumin_test.age = patient.age
                microalbumin_test.gender = patient.gender
                microalbumin_test.mobile = patient.mobile
                microalbumin_test.email = patient.email

                # Save the Microalbumin instance
                microalbumin_test.save()

                # Fetch the next test_id after saving the data
                next_test_id_url = reverse('get_next_test_id', args=['Microalbumin'])
                response = requests.get(request.build_absolute_uri(next_test_id_url))
                if response.status_code == 200:
                    next_test_id = response.json().get('next_test_id', 1)
                else:
                    next_test_id = 1  # Fallback in case of error

                # Get checkbox values for sending emails
                send_patient_email = request.POST.get('send_patient_email') == 'on'
                send_doctor_email = request.POST.get('send_doctor_email') == 'on'

                # Generate PDF Report as a BytesIO object
                pdf_buffer = BytesIO()
                pathology_info = {
                    'name': 'Your Pathology Center Name',
                    'add1': 'Address Line 1',
                    'add2': 'Address Line 2',
                    'city': 'City',
                    'mobile': '1234567890',
                }
                report = MicroalbuminReport(pdf_buffer, microalbumin_test)
                report.generate(pathology_info)

                # Send email to patient if checked
                if send_patient_email and patient.email:
                    email = EmailMessage(
                        'Microalbumin Test Result',
                        f'Dear {patient.patientname}, your microalbumin test (ID: {next_test_id}) has been added successfully. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [patient.email]
                    )
                    email.attach(f'microalbumin_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the patient.')

                # Reset the buffer for the next email
                pdf_buffer.seek(0)

                # Send email to doctor if checked
                if send_doctor_email and doctor and doctor.email:
                    email = EmailMessage(
                        'Microalbumin Test Notification',
                        f'Dear {doctor.doctorname}, a new microalbumin test for patient {patient.patientname} (ID: {next_test_id}) has been recorded. Please find the report attached.',
                        'your-email@example.com',  # Sender email
                        [doctor.email]
                    )
                    email.attach(f'microalbumin_report_{next_test_id}.pdf', pdf_buffer.getvalue(), 'application/pdf')
                    email.send()
                    messages.success(request, 'Email sent to the doctor.')

                messages.success(request, 'Microalbumin test added successfully.')
                return redirect('viewmicroalbumin')  # Redirect to the viewmicroalbumin page
            except PatientMaster.DoesNotExist:
                messages.error(request, 'Patient ID not found.')
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
        else:
            # Handle invalid form
            if 'test_date' in form.errors:
                messages.error(request, 'Please select a date for the test.')
            else:
                messages.error(request, 'Invalid form submission. Please check the data.')
    else:
        # For GET requests, fetch the next test_id
        next_test_id_url = reverse('get_next_test_id', args=['Microalbumin'])
        response = requests.get(request.build_absolute_uri(next_test_id_url))
        if response.status_code == 200:
            next_test_id = response.json().get('next_test_id', 1)
        else:
            next_test_id = 1  # Fallback in case of error

        # Initialize the form with the next_test_id
        form = MicroalbuminForm(initial={'test_id': next_test_id})

    return render(request, 'pathoapp/addmicroalbumin.html', {'form': form, 'next_test_id': next_test_id, 'patients': patients})


def viewmicroalbumin(request):
    # Fetch all Haematology tests from the database
    microalbumin_tests = Microalbumin.objects.all()

    # Pass the test data to the template for rendering
    return render(request, 'pathoapp/viewmicroalbumin.html', {
        'microalbumin_tests': microalbumin_tests
    })

def updatemicroalbumin(request, test_id):
    microalbumin_test = get_object_or_404(Hiv, test_id=test_id)

    if request.method == 'POST':
        form = MicroalbuminForm(request.POST, instance=microalbumin_test)
        if form.is_valid():
            form.save()
            messages.success(request, 'Data updated successfully!')
            return redirect('viewmicroalbumin')  # Redirect to the Haematology list page
    else:
        form = MicroalbuminForm(instance=microalbumin_test)

    # ✅ Fetch related doctor data
    patient_data = microalbumin_test.patient
    doctor_data = microalbumin_test.patient.refbydoctor if microalbumin_test.patient else None

    return render(request, 'pathoapp/updatemicroalbumin.html', {
        'form': form,
        'test_id': test_id,
        'patient_data': patient_data,
        'doctor_data': doctor_data  # ✅ Pass doctor data to template
    })

def deletemicroalbumin(request, test_id):
    # Get the Haematology test record to be deleted
    microalbumin_test = get_object_or_404(Microalbumin, test_id=test_id)
    
    # Delete the record
    microalbumin_test.delete()
    
    # Add a success message
    messages.success(request, 'Microalbumin test deleted successfully.')
    
    # Redirect to the view page
    return redirect('viewmicroalbumin')

def generate_microalbumin_report(request, test_id):
    # Fetch the Microalbumin test
    microalbumin_test = get_object_or_404(Microalbumin, test_id=test_id)

    # Fetch pathology info
    pathology_info = Pathoinfo.objects.first()

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="microalbumin_report_{test_id}.pdf"'

    # Create the report
    report = MicroalbuminReport(response, microalbumin_test)
    report.generate(pathology_info)
    return response


def doctor_st(request):
     # Initialize variables
    doctors = Doctor.objects.all()
    selected_doctor = None
    tests = []

    if request.method == 'POST':
        # Get selected doctor's name from the form
        doctorname = request.POST.get('doctorname')
        if doctorname:
            selected_doctor = Doctor.objects.get(doctorname=doctorname)
            # Fetch tests conducted by the selected doctor
            tests = Haematology.objects.filter(doctor=selected_doctor)

    # Prepare context
    context = {
        'doctors': doctors,
        'selected_doctor': selected_doctor,
        'tests': tests,
    }

    return render(request, 'pathoapp/doctor_st.html', context)


def daily_report(request):
    # Initialize variables
    tests = []
    start_date = None
    end_date = None

    if request.method == 'POST':
        # Get start_date and end_date from the form
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        # Fetch tests conducted within the selected date range
        if start_date and end_date:
            tests = Haematology.objects.filter(
                test_date__gte=start_date,
                test_date__lte=end_date
            )

    # Prepare context
    context = {
        'start_date': start_date,
        'end_date': end_date,
        'tests': tests,
    }

    return render(request, 'pathoapp/daily_report.html', context)


    
@require_GET
def get_next_test_id(request, model_name):
    """
    Generic view to get the next test_id for a given model.
    """
    try:
        # Dynamically get the model class
        model = apps.get_model('pathoapp', model_name)
        print(f"Model: {model}")  # Debug: Print the model

        # Get the maximum test_id for the model
        max_test_id = model.objects.aggregate(Max('test_id'))['test_id__max']
        print(f"Max test_id: {max_test_id}")  # Debug: Print the max test_id

        # Calculate the next test_id
        next_test_id = (max_test_id + 1) if max_test_id is not None else 1
        print(f"Next test_id: {next_test_id}")  # Debug: Print the next test_id

        return JsonResponse({'next_test_id': next_test_id})
    except LookupError:
        return JsonResponse({'error': 'Invalid model name'}, status=400)


def addpathoinfo(request):
    if request.method == "POST":
        form = PathoinfoForm(request.POST)
        if form.is_valid():
            form.save()  # Save the data to the database
            messages.success(request, "Pathoinfo has been added successfully.")
            return redirect('addpathoinfo')  # Redirect to the same page or another page
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PathoinfoForm()
    
    context = {
        'form': form
    }
    return render(request, 'pathoapp/addpathoinfo.html', context)  

def testcreation_view(request):
    selected_test = None
    tests = HeadTest.objects.all()
    form = HeadTestForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        testname = request.POST.get('testname')

        # Agar test select kiya gaya hai
        if testname:
            try:
                selected_test = HeadTest.objects.get(testname=testname)
            except HeadTest.DoesNotExist:
                selected_test = None

        if action == 'save':
            form = HeadTestForm(request.POST, instance=selected_test)
            if form.is_valid():
                form.save()
                messages.success(request, "✅ Test saved successfully!")
                return redirect('testcreation')  # Refresh after save

        elif action == 'delete' and selected_test:
            selected_test.delete()
            messages.success(request, "🗑️ Test deleted successfully!")
            return redirect('testcreation')

        elif action == 'close':
            return redirect('home')  # Redirect to your dashboard/home

    return render(request, 'pathoapp/testcreation.html', {
        'form': form,
        'tests': tests,
    })
    
def template_view(request):
    tests = HeadTest.objects.all().order_by('testname')
    templates = HeadTemplate.objects.values('nameoftemplate').distinct()
    selected_template = request.GET.get('template', None)
    template_tests = []

    if selected_template:
        template_tests = HeadTemplate.objects.filter(nameoftemplate=selected_template)

    if request.method == 'POST':
        action = request.POST.get('action')
        nameoftemplate = request.POST.get('nameoftemplate')
        test_names = request.POST.getlist('nameoftest[]')
        normal_values = request.POST.getlist('normalvalues[]')

        if action == 'save':
            # prevent duplicate template
            if HeadTemplate.objects.filter(nameoftemplate=nameoftemplate).exists():
                messages.error(request, "❌ Template already exists. Use Update instead.")
            else:
                for test, value in zip(test_names, normal_values):
                    HeadTemplate.objects.create(
                        nameoftemplate=nameoftemplate,
                        nameoftest=test,
                        normalvalues=value
                    )
                messages.success(request, "✅ Template saved successfully!")
            return redirect('template')

        elif action == 'update':
            HeadTemplate.objects.filter(nameoftemplate=nameoftemplate).delete()
            for test, value in zip(test_names, normal_values):
                HeadTemplate.objects.create(
                    nameoftemplate=nameoftemplate,
                    nameoftest=test,
                    normalvalues=value
                )
            messages.success(request, "✅ Template updated successfully!")
            return redirect(f"{reverse('template')}?template={nameoftemplate}")

        elif action == 'delete':
            HeadTemplate.objects.filter(nameoftemplate=nameoftemplate).delete()
            messages.success(request, "🗑️ Template deleted successfully!")
            return redirect('template')

    return render(request, 'pathoapp/template.html', {
        'tests': tests,
        'templates': templates,
        'selected_template': selected_template,
        'template_data': template_tests,
        'redirect_url': reverse('home'),
    })



# Optional API for AJAX if you want to auto-fill normal value
def get_normal_value(request):
    test_name = request.GET.get('test_name')
    try:
        # Use correct field names from HeadTest
        test = HeadTest.objects.get(testname=test_name)
        return JsonResponse({'normalvalue': test.normalvalues})
    except HeadTest.DoesNotExist:
        return JsonResponse({'normalvalue': ''})