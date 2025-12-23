from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordChangeForm
from django.conf import settings
from .models import Report, Pet, UserProfile, ChatRequest, ChatRoom, Message


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput)
    phone_number = forms.CharField(required=False, help_text="Enter your phone number")
    admin_pin = forms.CharField(required=False, help_text="Enter admin secret pin if registering as admin.")

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password')

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        pw2 = cleaned.get('password_confirm')
        admin_pin = cleaned.get('admin_pin')
        
        if pw and pw2 and pw != pw2:
            raise forms.ValidationError('Passwords do not match')
            
        if admin_pin:
            if admin_pin != settings.ADMIN_SECRET_PIN:
                raise forms.ValidationError('Invalid admin PIN')
                
        return cleaned


class UnifiedLoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        user = authenticate(username=cleaned.get('username'), password=cleaned.get('password'))
        if not user:
            raise forms.ValidationError('Invalid credentials')
        cleaned['user'] = user
        return cleaned


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['report_type', 'pet_name', 'species', 'breed', 'color', 'gender', 'location', 'location_url', 'tag', 'pet_image', 'contact_info', 'details']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Additional details (where/when seen, distinguishing marks)'}),
            'location': forms.TextInput(attrs={'placeholder': 'Location (city / landmark)'}),
            'location_url': forms.URLInput(attrs={'placeholder': 'Google Maps URL (optional)'}),
            'tag': forms.CheckboxInput(),
        }


class AddPetForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = ['name', 'species', 'breed', 'color', 'location', 'photo']
        widgets = {
            'species': forms.TextInput(attrs={'placeholder': 'Dog, Cat, Rabbit, etc.'}),
            'location': forms.TextInput(attrs={'placeholder': 'City or landmark'}),
        }


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone_number']
        widgets = {
            'phone_number': forms.TextInput(attrs={'placeholder': 'Enter your phone number'}),
        }


class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget.attrs.update({'class': 'form-control'})
        self.fields['new_password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['new_password2'].widget.attrs.update({'class': 'form-control'})


class ChatRequestForm(forms.ModelForm):
    class Meta:
        model = ChatRequest
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Explain why you need to chat about this report (e.g., I think this is my lost pet, I found a similar pet, etc.)',
                'class': 'form-control'
            }),
        }
        labels = {
            'message': 'Message to Admin'
        }


class ChatRoomForm(forms.ModelForm):
    class Meta:
        model = ChatRoom
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Chat room name (e.g., "Lost Dog - Max and Sarah")',
                'class': 'form-control'
            }),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Purpose of this chat room',
                'class': 'form-control'
            }),
        }


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Type your message...',
                'class': 'form-control'
            }),
        }
        labels = {
            'content': ''
        }
