from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('profile/', views.profile_view, name='profile'),
    path('complaint/', views.complaint_view, name='complaint'),
    path('room-booking/', views.room_booking_view, name='room_booking'),
    path('search/', views.search_view, name='search'),
    path('logout/', views.logout_view, name='logout'),

    path('api/booked-slots/', views.booked_slots_api),
    path('my-bookings/', views.my_bookings_view, name='my_bookings'),
path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
path('my-complaints/', views.my_complaints_view, name='my_complaints'),
    path('api/fav/<int:book_id>/', views.toggle_favorite, name="toggle_favorite"),
path('', views.dashboard, name='dashboard'),

path('delete-complaint/<int:id>/', views.delete_complaint_view, name='delete_complaint'),


]
