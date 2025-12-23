from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'adoptions'

urlpatterns = [
    path('', views.home, name='home'),
    path('pets/<int:pet_id>/', views.pet_details, name='pet_detail'),
    path('reports/', views.report_list, name='report_list'),
    path('reports/all/', views.all_reports, name='all_reports'),
    path('reports/create/', views.report_create, name='report_create'),
    path('add-pet/', views.add_pet, name='add_pet'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.view_profile, name='view_profile'),
    # Admin URLs
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/reports/', views.admin_report_list, name='admin_report_list'),
    path('admin/reports/<int:report_id>/', views.admin_report_detail, name='admin_report_detail'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/found-pets/', views.admin_found_pets, name='admin_found_pets'),
    path('admin/lost-pets/', views.admin_lost_pets, name='admin_lost_pets'),
    # Chat URLs
    path('chat/request/<int:report_id>/', views.request_chat, name='request_chat'),
    path('admin/chat-requests/', views.admin_chat_requests, name='admin_chat_requests'),
    path('admin/create-room/', views.create_chat_room, name='create_chat_room'),
    path('admin/create-room/<int:request_id>/', views.create_chat_room, name='create_chat_room_from_request'),
    path('chat/rooms/', views.user_chat_rooms, name='user_chat_rooms'),
    path('chat/room/<int:room_id>/', views.chat_room, name='chat_room'),
    path('chat/room/<int:room_id>/close/', views.close_chat_room, name='close_chat_room'),
    path('chat/room/<int:room_id>/add-users/', views.add_users_to_chat_room, name='add_users_to_chat_room'),
    path('admin/chat-rooms/', views.admin_chat_rooms, name='admin_chat_rooms'),
]
