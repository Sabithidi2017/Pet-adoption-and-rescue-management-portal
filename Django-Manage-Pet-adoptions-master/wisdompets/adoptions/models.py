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
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    report_type = models.CharField(max_length=10, choices=REPORT_TYPES)
    pet_name = models.CharField(max_length=100, blank=True)
    species = models.CharField(max_length=20, choices=SPECIES_CHOICES, blank=True)
    breed = models.CharField(max_length=100, blank=True)
    color = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=255, blank=True)
    pet_image = models.ImageField(upload_to='reports/', null=True, blank=True)
    contact_info = models.CharField(max_length=255, blank=True)
    details = models.TextField(blank=True)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_report_type_display()} - {self.pet_name or 'untitled'} ({self.created_at.date()})"
