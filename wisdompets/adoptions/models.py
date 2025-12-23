from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

# Create your models here.

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

class Pet(models.Model):
    name = models.CharField(max_length=100)
    species = models.CharField(max_length=50)
    breed = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=255, blank=True)
    photo = models.ImageField(upload_to='pets/', null=True, blank=True)
    status = models.CharField(max_length=20, default='available')
    submitter_user = models.ForeignKey(
        'auth.User', null=True, blank=True, on_delete=models.SET_NULL
    )
    def __str__(self):
        return self.name

class Vaccine(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

class Report(models.Model):
    REPORT_TYPES = (
        ('lost', 'Lost'),
        ('found', 'Found'),
        ('request', 'Request'),
    )
    SPECIES_CHOICES = (
        ('dog', 'Dog'),
        ('cat', 'Cat'),
        ('rabbit', 'Rabbit'),
        ('parrot', 'Parrot'),
        ('hamster', 'Hamster'),
        ('bird', 'Bird'),
        ('reptile', 'Reptile'),
        ('fish', 'Fish'),
        ('other', 'Other'),
    )
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
    )
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    report_type = models.CharField(max_length=10, choices=REPORT_TYPES)
    pet_name = models.CharField(max_length=100, blank=True)
    species = models.CharField(max_length=20, choices=SPECIES_CHOICES, blank=True)
    breed = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=100, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    location = models.CharField(max_length=255, blank=True)
    location_url = models.URLField(blank=True)
    tag = models.BooleanField(default=False)
    pet_image = models.ImageField(upload_to='reports/', null=True, blank=True)
    contact_info = models.CharField(max_length=255, blank=True)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_report_type_display()} - {self.pet_name or 'untitled'} ({self.created_at.date()})"


class ChatRequest(models.Model):
    REQUEST_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )

    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_requests')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='chat_requests')
    message = models.TextField(help_text="Why do you want to chat about this report?")
    status = models.CharField(max_length=10, choices=REQUEST_STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    admin_notes = models.TextField(blank=True, help_text="Admin notes for approval/rejection")

    def __str__(self):
        return f"Chat request by {self.requester.username} for report #{self.report.id}"


class ChatRoom(models.Model):
    name = models.CharField(max_length=100, help_text="Chat room name")
    description = models.TextField(blank=True, help_text="Purpose of this chat room")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_chat_rooms')
    related_report = models.ForeignKey(Report, on_delete=models.SET_NULL, null=True, blank=True, related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (created by {self.created_by.username})"


class ChatRoomMember(models.Model):
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_room_memberships')
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='added_members')
    added_at = models.DateTimeField(auto_now_add=True)
    is_admin = models.BooleanField(default=False, help_text="Room admin (can add/remove members)")

    class Meta:
        unique_together = ('chat_room', 'user')

    def __str__(self):
        return f"{self.user.username} in {self.chat_room.name}"


class Message(models.Model):
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_system_message = models.BooleanField(default=False, help_text="System-generated messages")

    def __str__(self):
        return f"Message by {self.sender.username} in {self.chat_room.name} at {self.sent_at}"
