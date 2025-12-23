from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.http import Http404, HttpResponseRedirect
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.conf import settings
from django.urls import reverse
from django.utils import timezone

# Create your views here.
from .models import Pet, Report, UserProfile, ChatRequest, ChatRoom, ChatRoomMember, Message
from .forms import RegistrationForm, UnifiedLoginForm, ReportForm, AddPetForm, UserProfileForm, CustomPasswordChangeForm, ChatRequestForm, ChatRoomForm, MessageForm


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


@login_required
def all_reports(request):
    reports = Report.objects.all().order_by('-created_at')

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
        'status_choices': status_choices,
        'species_choices': species_choices,
        'report_type_choices': report_type_choices,
        'current_filters': {
            'status': status_filter,
            'species': species_filter,
            'report_type': report_type_filter,
        },
        'page_title': 'All Reports'
    }
    return render(request, 'reports/all_reports.html', context)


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


@login_required
def request_chat(request, report_id):
    try:
        report = Report.objects.get(id=report_id)
    except Report.DoesNotExist:
        raise Http404('Report not found')

    # Check if user already has a pending request for this report
    existing_request = ChatRequest.objects.filter(
        requester=request.user,
        report=report,
        status='pending'
    ).exists()

    if existing_request:
        messages.warning(request, 'You already have a pending chat request for this report.')
        return redirect('adoptions:all_reports')

    if request.method == 'POST':
        form = ChatRequestForm(request.POST)
        if form.is_valid():
            chat_request = form.save(commit=False)
            chat_request.requester = request.user
            chat_request.report = report
            chat_request.save()
            messages.success(request, 'Your chat request has been submitted to admin for approval.')
            return redirect('adoptions:all_reports')
    else:
        form = ChatRequestForm()

    return render(request, 'chat/request_chat.html', {
        'form': form,
        'report': report
    })


@user_passes_test(lambda u: u.is_staff)
def admin_chat_requests(request):
    chat_requests = ChatRequest.objects.select_related('requester', 'report').order_by('-created_at')

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        action = request.POST.get('action')

        if request_id and action in ['approve', 'reject']:
            try:
                chat_request = ChatRequest.objects.get(id=request_id)
                if action == 'approve':
                    # Automatically create chat room when approving
                    chat_room = ChatRoom.objects.create(
                        name=f"Chat about {chat_request.report.pet_name}",
                        description=f"Discussion regarding {chat_request.report.get_report_type_display().lower()} report",
                        created_by=request.user,
                        related_report=chat_request.report
                    )

                    # Add requester (user1)
                    ChatRoomMember.objects.create(
                        chat_room=chat_room,
                        user=chat_request.requester,
                        added_by=request.user
                    )

                    # Add admin as room admin
                    ChatRoomMember.objects.create(
                        chat_room=chat_room,
                        user=request.user,
                        added_by=request.user,
                        is_admin=True
                    )

                    # Create system message
                    Message.objects.create(
                        chat_room=chat_room,
                        sender=request.user,
                        content=f'Chat room created by admin for report: {chat_request.report.pet_name}',
                        is_system_message=True
                    )

                    # Mark request as approved
                    chat_request.status = 'approved'
                    chat_request.admin_notes = request.POST.get('admin_notes', '')
                    chat_request.reviewed_at = timezone.now()
                    chat_request.save()

                    messages.success(request, f'Chat request approved and room created! Users can now chat.')
                elif action == 'reject':
                    chat_request.status = 'rejected'
                    chat_request.admin_notes = request.POST.get('admin_notes', '')
                    chat_request.reviewed_at = timezone.now()
                    chat_request.save()
                    messages.success(request, 'Chat request rejected.')
            except ChatRequest.DoesNotExist:
                messages.error(request, 'Chat request not found.')

        return redirect('adoptions:admin_chat_requests')

    return render(request, 'chat/admin_requests.html', {
        'chat_requests': chat_requests
    })


@user_passes_test(lambda u: u.is_staff)
def create_chat_room(request, request_id=None):
    if request_id:
        try:
            chat_request = ChatRequest.objects.get(id=request_id, status='approved')
        except ChatRequest.DoesNotExist:
            messages.error(request, 'Approved chat request not found.')
            return redirect('adoptions:admin_chat_requests')
    else:
        chat_request = None

    if request.method == 'POST':
        form = ChatRoomForm(request.POST)
        selected_users = request.POST.getlist('users')

        if form.is_valid():
            chat_room = form.save(commit=False)
            chat_room.created_by = request.user
            if chat_request:
                chat_room.related_report = chat_request.report
            chat_room.save()

            # Always add the requester and admin to the room when creating from a request
            if chat_request:
                # Add requester (user1)
                ChatRoomMember.objects.create(
                    chat_room=chat_room,
                    user=chat_request.requester,
                    added_by=request.user
                )
                # Add admin (current user) as room admin
                ChatRoomMember.objects.create(
                    chat_room=chat_room,
                    user=request.user,
                    added_by=request.user,
                    is_admin=True
                )

            # Add any additional selected users
            for user_id in selected_users:
                try:
                    user = User.objects.get(id=user_id)
                    # Don't add requester or admin again if they're already in the list
                    if not ChatRoomMember.objects.filter(chat_room=chat_room, user=user).exists():
                        ChatRoomMember.objects.create(
                            chat_room=chat_room,
                            user=user,
                            added_by=request.user
                        )
                except User.DoesNotExist:
                    continue

            # Mark chat request as completed
            if chat_request:
                # Create a system message about room creation
                Message.objects.create(
                    chat_room=chat_room,
                    sender=request.user,
                    content=f'Chat room created by admin for report: {chat_request.report.pet_name}',
                    is_system_message=True
                )

            messages.success(request, f'Chat room "{chat_room.name}" created successfully!')
            return redirect('adoptions:chat_room', room_id=chat_room.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        initial_data = {}
        if chat_request:
            initial_data = {
                'name': f"Chat about {chat_request.report.pet_name}",
                'description': f"Discussion regarding {chat_request.report.get_report_type_display().lower()} report"
            }
        form = ChatRoomForm(initial=initial_data)

    # Get all users for selection (exclude admin who is creating)
    users = User.objects.filter(is_active=True).exclude(id=request.user.id)

    return render(request, 'chat/create_room.html', {
        'form': form,
        'users': users,
        'chat_request': chat_request
    })


@login_required
def chat_room(request, room_id):
    try:
        # Check if user is a member of this room
        membership = ChatRoomMember.objects.get(chat_room_id=room_id, user=request.user)
        chat_room = membership.chat_room
    except ChatRoomMember.DoesNotExist:
        messages.error(request, 'You are not a member of this chat room.')
        return redirect('adoptions:user_chat_rooms')

    messages_list = Message.objects.filter(chat_room=chat_room).order_by('sent_at')
    members = ChatRoomMember.objects.filter(chat_room=chat_room).select_related('user')

    # Check if room is closed
    is_closed = not chat_room.is_active

    if request.method == 'POST' and not is_closed:
        form = MessageForm(request.POST)
        if form.is_valid():
            message = form.save(commit=False)
            message.chat_room = chat_room
            message.sender = request.user
            message.save()
            return redirect('adoptions:chat_room', room_id=room_id)
    else:
        form = MessageForm()

    return render(request, 'chat/room.html', {
        'chat_room': chat_room,
        'messages': messages_list,
        'members': members,
        'form': form,
        'is_admin': membership.is_admin,
        'is_closed': is_closed
    })


@user_passes_test(lambda u: u.is_staff)
def close_chat_room(request, room_id):
    try:
        chat_room = ChatRoom.objects.get(id=room_id)
        membership = ChatRoomMember.objects.get(chat_room=chat_room, user=request.user, is_admin=True)
    except (ChatRoom.DoesNotExist, ChatRoomMember.DoesNotExist):
        messages.error(request, 'Chat room not found or you are not an admin.')
        return redirect('adoptions:user_chat_rooms')

    if request.method == 'POST':
        chat_room.is_active = False
        chat_room.save()

        # Create system message about room closure
        Message.objects.create(
            chat_room=chat_room,
            sender=request.user,
            content='Chat room closed by admin',
            is_system_message=True
        )

        messages.success(request, f'Chat room "{chat_room.name}" has been closed.')
        return redirect('adoptions:chat_room', room_id=room_id)

    return render(request, 'chat/close_room.html', {
        'chat_room': chat_room
    })


@login_required
def user_chat_rooms(request):
    memberships = ChatRoomMember.objects.filter(
        user=request.user,
        chat_room__is_active=True
    ).select_related('chat_room').order_by('-chat_room__created_at')

    return render(request, 'chat/user_rooms.html', {
        'memberships': memberships
    })


@user_passes_test(lambda u: u.is_staff)
def add_users_to_chat_room(request, room_id):
    try:
        chat_room = ChatRoom.objects.get(id=room_id, is_active=True)
    except ChatRoom.DoesNotExist:
        messages.error(request, 'Chat room not found.')
        return redirect('adoptions:admin_chat_rooms')

    if request.method == 'POST':
        selected_users = request.POST.getlist('users')

        added_count = 0
        for user_id in selected_users:
            try:
                user = User.objects.get(id=user_id)
                # Check if user is already a member
                if not ChatRoomMember.objects.filter(chat_room=chat_room, user=user).exists():
                    ChatRoomMember.objects.create(
                        chat_room=chat_room,
                        user=user,
                        added_by=request.user
                    )
                    added_count += 1
                    # Create system message about user being added
                    Message.objects.create(
                        chat_room=chat_room,
                        sender=request.user,
                        content=f'{user.username} was added to the chat by admin',
                        is_system_message=True
                    )
            except User.DoesNotExist:
                continue

        if added_count > 0:
            messages.success(request, f'Successfully added {added_count} user(s) to the chat room.')
        else:
            messages.info(request, 'No new users were added (they may already be members).')

        return redirect('adoptions:chat_room', room_id=room_id)

    # Get users who are not already members of this room
    existing_member_ids = ChatRoomMember.objects.filter(chat_room=chat_room).values_list('user_id', flat=True)
    available_users = User.objects.filter(is_active=True).exclude(id__in=existing_member_ids)

    return render(request, 'chat/add_users.html', {
        'chat_room': chat_room,
        'available_users': available_users
    })


@user_passes_test(lambda u: u.is_staff)
def admin_chat_rooms(request):
    chat_rooms = ChatRoom.objects.filter(is_active=True).order_by('-created_at')

    return render(request, 'chat/admin_rooms.html', {
        'chat_rooms': chat_rooms
    })
