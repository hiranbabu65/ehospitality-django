from django.urls import path
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name="admin_dashboard"),
    path('dashboard/', views.admin_dashboard, name="admin_dashboard"),
    
   
    path('users/', views.user_management, name="user_management"),
    path('users/create/', views.user_create, name="user_create"),
    path('users/<int:user_id>/', views.user_view, name="user_view"),
    path('users/<int:user_id>/edit/', views.user_edit, name="user_edit"),
    path('users/<int:user_id>/delete/', views.user_delete, name="user_delete"),
    path('users/<int:user_id>/toggle-active/', views.user_toggle_active, name="user_toggle_active"),
    
   
    path('facilities/', views.facility_list, name="facility_list"),
    path('facilities/add/', views.manage_facility, name="manage_facility"),
    
    
    path('appointments/', views.appointment_list, name="appointment_list"),
    path('appointments/add/', views.manage_appointment, name="manage_appointment"),
]

