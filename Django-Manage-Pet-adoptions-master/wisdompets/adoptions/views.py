from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.http import Http404, HttpResponseRedirect
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.conf import settings
from django.urls import reverse

# Create your views here.
from .models import Pet, Report, UserProfile
from .forms import RegistrationForm, UnifiedLoginForm, ReportForm, AddPetForm, UserProfileForm, CustomPasswordChangeForm


def home(request):
    return render(request, 'home.html')


def pet_details(request, pet_id):
    try:
        pet = Pet.objects.get(id=pet_id)
    except Pet.DoesNotExist:
        raise Http404('pet not found')
    return render(request, 'pet_details.html', {
        'pet': pet,

    })


def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            # Set user as staff if admin PIN was provided and validated
            if form.cleaned_data.get('admin_pin') == settings.ADMIN_SECRET_PIN:
                user.is_staff = True
            user.save()
            # Create UserProfile with phone number
            phone_number = form.cleaned_data.get('phone_number')
            if phone_number:
                UserProfile.objects.create(user=user, phone_number=phone_number)
            auth_login(request, user)
            return redirect('adoptions:home')
    else:
        form = RegistrationForm()
    return render(request, 'adoptions/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = UnifiedLoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            auth_login(request, user)
            messages.success(request, 'Logged in')
            if user.is_staff:
                return redirect('adoptions:admin_report_list')
            return redirect('adoptions:report_list')
    else:
        form = UnifiedLoginForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    auth_logout(request)
    messages.info(request, 'Logged out')
    return redirect('adoptions:home')


@login_required
def report_create(request):
    if request.method == 'POST':
        form = ReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            if request.user.is_authenticated:
                report.reporter = request.user
            report.save()
            return redirect('adoptions:report_list')
    else:
        form = ReportForm()
    return render(request, 'reports/create.html', {'form': form})


@login_required
def report_list(request):
    reports = Report.objects.filter(reporter=request.user).order_by('-created_at')

    # Apply filters
    status_filter = request.GET.get('status')
    species_filter = request.GET.get('species')
    report_type_filter = request.GET.get('report_type')

    if status_filter:
        reports = reports.filter(status=status_filter)
    if species_filter:
        reports = reports.filter(species=species_filter)
    if report_type_filter:
        reports = reports.filter(report_type=report_type_filter)

    pets = Pet.objects.filter(submitter_user=request.user)

    # Get filter choices for template
    status_choices = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('reunited', 'Reunited'),
    ]
    species_choices = Report.SPECIES_CHOICES
    report_type_choices = Report.REPORT_TYPES

    context = {
        'reports': reports,
        'pets': pets,
        'status_choices': status_choices,
        'species_choices': species_choices,
        'report_type_choices': report_type_choices,
        'current_filters': {
            'status': status_filter,
            'species': species_filter,
            'report_type': report_type_filter,
        }
    }
    return render(request, 'reports/list.html', context)


def is_staff_user(u):
    return u.is_active and u.is_staff


@user_passes_test(is_staff_user)
def admin_report_detail(request, report_id):
    try:
        report = Report.objects.get(id=report_id)
    except Report.DoesNotExist:
        raise Http404('Report not found')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ['pending', 'accepted', 'rejected', 'reunited']:
            report.status = action
            report.save()
            messages.success(request, f'Report status updated to {action.title()}')
            return redirect('adoptions:admin_report_detail', report_id=report_id)
        elif action == 'delete':
            report.delete()
            messages.success(request, 'Report deleted successfully')
            return redirect('adoptions:admin_report_list')

    return render(request, 'reports/admin_detail.html', {'report': report})


@user_passes_test(is_staff_user)
def admin_report_list(request):
    reports = Report.objects.all().order_by('-created_at')

    # Apply status filter
    status_filter = request.GET.get('status')
    if status_filter:
        reports = reports.filter(status=status_filter)

    # Handle quick status updates from buttons
    if request.method == 'POST':
        report_id = request.POST.get('report_id')
        action = request.POST.get('action')
        if report_id and action in ['pending', 'accepted', 'rejected', 'reunited']:
            try:
                report = Report.objects.get(id=report_id)
                report.status = action
                report.save()
                messages.success(request, f'Report #{report_id} status updated to {action.title()}')
            except Report.DoesNotExist:
                messages.error(request, 'Report not found')
        # Preserve the status filter when redirecting
        url = reverse('adoptions:admin_report_list')
        if status_filter:
            url += f'?status={status_filter}'
        return HttpResponseRedirect(url)

    context = {
        'reports': reports,
        'current_status_filter': status_filter,
        'page_title': f"{status_filter.title()} Reports" if status_filter else "All Reports"
    }
    return render(request, 'reports/admin_list.html', context)


def add_pet(request):
    if request.method == 'POST':
        form = AddPetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            if request.user.is_authenticated:
                pet.submitter_user = request.user
            pet.save()
            return redirect('adoptions:home')
    else:
        form = AddPetForm()
    return render(request, 'add_pet.html', {'form': form})


@login_required
def profile_view(request):
    user = request.user
    is_admin = user.is_staff
    return render(request, 'profile.html', {'user': user, 'is_admin': is_admin})


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    from .models import Report, Pet
    from django.contrib.auth import get_user_model
    User = get_user_model()
    total_users = User.objects.count()
    total_reports = Report.objects.count()
    total_found_pets = Report.objects.filter(report_type='found').count()
    total_lost_pets = Report.objects.filter(report_type='lost').count()
    pending_reports = Report.objects.filter(status='pending').count()
    accepted_reports = Report.objects.filter(status='accepted').count()
    return render(request, 'admin_dashboard.html', {
        'total_users': total_users,
        'total_reports': total_reports,
        'total_found_pets': total_found_pets,
        'total_lost_pets': total_lost_pets,
        'pending_reports': pending_reports,
        'accepted_reports': accepted_reports,
    })


@user_passes_test(lambda u: u.is_staff)
def admin_users(request):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    users = User.objects.select_related('userprofile').all().order_by('-date_joined')
    return render(request, 'admin_users.html', {
        'users': users,
        'page_title': 'User Management'
    })


@user_passes_test(lambda u: u.is_staff)
def admin_found_pets(request):
    reports = Report.objects.filter(report_type='found').order_by('-created_at')

    # Handle quick status updates from buttons
    if request.method == 'POST':
        report_id = request.POST.get('report_id')
        action = request.POST.get('action')
        if report_id and action in ['pending', 'accepted', 'rejected', 'reunited']:
            try:
                report = Report.objects.get(id=report_id)
                report.status = action
                report.save()
                messages.success(request, f'Report #{report_id} status updated to {action.title()}')
            except Report.DoesNotExist:
                messages.error(request, 'Report not found')
        return redirect('adoptions:admin_found_pets')

    return render(request, 'reports/admin_list.html', {'reports': reports, 'page_title': 'Found Pets'})


@user_passes_test(lambda u: u.is_staff)
def admin_lost_pets(request):
    reports = Report.objects.filter(report_type='lost').order_by('-created_at')

    # Handle quick status updates from buttons
    if request.method == 'POST':
        report_id = request.POST.get('report_id')
        action = request.POST.get('action')
        if report_id and action in ['pending', 'accepted', 'rejected', 'reunited']:
            try:
                report = Report.objects.get(id=report_id)
                report.status = action
                report.save()
                messages.success(request, f'Report #{report_id} status updated to {action.title()}')
            except Report.DoesNotExist:
                messages.error(request, 'Report not found')
        return redirect('adoptions:admin_lost_pets')

    return render(request, 'reports/admin_list.html', {'reports': reports, 'page_title': 'Lost Pets'})


@login_required
def view_profile(request):
    user = request.user

    # Get or create user profile
    user_profile, created = UserProfile.objects.get_or_create(user=user)

    if request.method == 'POST':
        if 'profile_update' in request.POST:
            # Handle profile update
            profile_form = UserProfileForm(request.POST, instance=user_profile)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('adoptions:view_profile')
        elif 'password_change' in request.POST:
            # Handle password change
            password_form = CustomPasswordChangeForm(user=user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, password_form.user)
                messages.success(request, 'Password changed successfully!')
                return redirect('adoptions:view_profile')
            else:
                messages.error(request, 'Please correct the errors below.')
    else:
        profile_form = UserProfileForm(instance=user_profile)
        password_form = CustomPasswordChangeForm(user=user)

    return render(request, 'user_profile.html', {
        'user': user,
        'profile_form': profile_form,
        'password_form': password_form,
    })
