from django.db import models
from django.contrib.auth.models import User

class LibraryUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username

# Create your models here.
class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    language = models.CharField(max_length=50)
    available = models.BooleanField(default=True)
    cover_url = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return self.title

class LibraryStats(models.Model):
    past_issued_count = models.IntegerField(default=0)
    active_issues_count = models.IntegerField(default=0)
    pending_returns_count = models.IntegerField(default=0)
    pending_fine = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return "Library Statistics"

class FavoriteBook(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')  # prevent duplicates

    def __str__(self):
        return f"{self.user.username} → {self.book.title}"

from django.utils import timezone

class Issue(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='issues')
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    issued_at = models.DateTimeField(default=timezone.now)
    due_at = models.DateTimeField()
    returned_at = models.DateTimeField(null=True, blank=True)
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.book.title} issued to {self.user.username}"
    
class Complaint(models.Model):
    COMPLAINT_TYPES = [
        ('Book damaged', 'Book damaged'),
        ('Missing book', 'Missing book'),
        ('Account issue', 'Account issue'),
        ('Reservation issue', 'Reservation issue'),
        ('WiFi / Facilities', 'WiFi / Facilities'),
        ('Other', 'Other'),
    ]

    STATUS_TYPES = [
        ('Open', 'Open'),
        ('In-Progress', 'In-Progress'),
        ('Resolved', 'Resolved'),
        ('Rejected', 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='complaints')
    type = models.CharField(max_length=50, choices=COMPLAINT_TYPES)
    other_type = models.CharField(max_length=100, blank=True)
    details = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_TYPES, default='Open')

    def __str__(self):
        return f"{self.type} - {self.status}"

class RoomBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='room_bookings')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    people = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Booked')

    def __str__(self):
        return f"{self.date} {self.start_time}-{self.end_time} by {self.user.username}"
