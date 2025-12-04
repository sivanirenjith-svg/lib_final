from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from datetime import datetime, time
from django.db.models import Sum

from .models import Book, FavoriteBook, Complaint, RoomBooking, Issue, LibraryUser
from django.http import JsonResponse
from .models import FavoriteBook

@login_required
def toggle_favorite(request, book_id):
    user = request.user

    try:
        book = Book.objects.get(id=book_id)
    except Book.DoesNotExist:
        return JsonResponse({"status": "error", "msg": "Book not found"}, status=404)

    obj = FavoriteBook.objects.filter(user=user, book=book).first()

    # Remove if exists
    if obj:
        obj.delete()
        return JsonResponse({"status": "removed"})

    # Add if not exists
    FavoriteBook.objects.create(user=user, book=book)
    return JsonResponse({"status": "added"})


@login_required
def my_complaints_view(request):
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')

    return render(request, 'my_complaints.html', {
        'complaints': complaints
    })
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import json
# views.py
# views.py

@login_required
def search_view(request):
    import json

    books_qs = list(Book.objects.values(
        "id", "title", "author", "category", "language", "available", "cover_url"
    ))

    return render(request, 'search.html', {
        "books_json": json.dumps(books_qs),
        "categories": Book.objects.values_list("category", flat=True).distinct(),
        "authors": Book.objects.values_list("author", flat=True).distinct(),
        "languages": Book.objects.values_list("language", flat=True).distinct(),
    })

@login_required
def my_bookings_view(request):
    now = datetime.now()

    bookings = RoomBooking.objects.filter(user=request.user).order_by('-date', 'start_time')

    processed = []
    for bk in bookings:
        booking_end_dt = datetime.combine(bk.date, bk.end_time)
        is_past = booking_end_dt < now
        processed.append((bk, is_past))

    return render(request, 'my_bookings.html', {
        'bookings': processed,
        'now': now,
    })
@login_required
def cancel_booking(request, booking_id):
    booking = RoomBooking.objects.filter(id=booking_id, user=request.user).first()
    if not booking:
        return redirect('my_bookings')

    # prevent deleting past bookings
    booking_end = datetime.combine(booking.date, booking.end_time)
    if booking_end < datetime.now():
        return redirect('my_bookings')

    booking.delete()
    return redirect('my_bookings')
@login_required
def delete_complaint_view(request, id):
    try:
        complaint = Complaint.objects.get(id=id, user=request.user)
        complaint.delete()
    except Complaint.DoesNotExist:
        pass  # silent if not found or not user's

    return redirect('my_complaints')

# ------------------------
# LOGIN
# ------------------------
def login_view(request):
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '').strip()

        if not email.endswith('@christuniversity.in'):
            return render(request, 'login.html', {'error': 'Use @christuniversity.in email only.'})

        name = request.POST.get('name') or email.split('@')[0]
        first, *rest = name.split(' ', 1)
        last = rest[0] if rest else ''

        # Try authentication first
        user = authenticate(username=email, password=password)

        if user:
            login(request, user)
            return redirect('dashboard')

        # If failed, user doesn't exist OR password mismatch → create new user
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first,
            last_name=last
        )
        LibraryUser.objects.create(user=user)

        login(request, user)
        return redirect('dashboard')

    return render(request, 'login.html')


# ------------------------
# DASHBOARDimport json
from django.shortcuts import render
from .models import FavoriteBook, Book

from django.db.models import Sum
import json

@login_required
def dashboard(request):
    user = request.user

    # --- FAVORITES ---
    favorites = (
        FavoriteBook.objects.filter(user=user)
        .select_related("book")
        .order_by("-added_on")
    )

    favorite_books_json = json.dumps([
        {
            "book__id": f.book.id,
            "book__title": f.book.title,
            "book__author": f.book.author,
            "book__cover_url": f.book.cover_url
        }
        for f in favorites
    ])

    # --- BOOK LIST ---
    books = Book.objects.all()
    books_json = json.dumps([
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "category": b.category,
            "language": b.language,
            "cover_url": b.cover_url,
            "available": b.available
        }
        for b in books
    ])

    # --- ISSUE STATS ---
    now = datetime.now()
    all_issues = Issue.objects.filter(user=user).select_related("book")

    past_issued = all_issues.filter(returned_at__isnull=False)
    active_issues = all_issues.filter(returned_at__isnull=True)
    pending_returns = all_issues.filter(due_at__lt=now, returned_at__isnull=True)

    total_fine = all_issues.aggregate(total=Sum("fine_amount"))["total"] or 0

    # --- SERIALIZER for detailed modal ---
    def serialize(qs):
        return [
            {
                "book": {
                    "title": i.book.title,
                    "author": i.book.author,
                    "cover_url": i.book.cover_url,
                },
                "issued_at": i.issued_at.strftime("%Y-%m-%d %H:%M"),
                "due_at": i.due_at.strftime("%Y-%m-%d %H:%M"),
                "returned_at": (
                    i.returned_at.strftime("%Y-%m-%d %H:%M")
                    if i.returned_at else None
                ),
"fine": float(i.fine_amount or 0),
            }
            for i in qs
        ]

    context = {
        # Existing fields (unchanged)
        "books_json": books_json,
        "favorite_books_json": favorite_books_json,

        "past_issued_count": past_issued.count(),
        "active_issues_count": active_issues.count(),
        "pending_returns_count": pending_returns.count(),
"pending_fine": float(total_fine),

        # NEW: data for popup modal
        "past_json": json.dumps(serialize(past_issued)),
        "active_json": json.dumps(serialize(active_issues)),
        "returns_json": json.dumps(serialize(pending_returns)),
    }

    return render(request, "dashboard.html", context)




# ------------------------
# PROFILE
# ------------------------
@login_required
def profile_view(request):
    user = request.user
    lib_user, _ = LibraryUser.objects.get_or_create(user=user)

    if request.method == 'POST':
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        password = request.POST.get('password', '')

        if not email.endswith('@christuniversity.in'):
            return render(request, 'profile.html', {'error': 'Email must be @christuniversity.in'})

        user.username = email
        user.email = email
        first, *rest = name.split(' ', 1)
        user.first_name = first
        user.last_name = rest[0] if rest else ''

        if password:
            user.set_password(password)

        user.save()
        lib_user.phone = phone
        lib_user.save()

        return redirect('dashboard')

    full_name = f"{user.first_name} {user.last_name}".strip()

    return render(
        request,
        'profile.html',
        {
            'lib_user': lib_user,
            'full_name': full_name or user.username
        }
    )


# ------------------------
# COMPLAINT
# ------------------------
@login_required
def complaint_view(request):
    if request.method == 'POST':
        Complaint.objects.create(
            user=request.user,
            type=request.POST.get('complaintType'),
            other_type=request.POST.get('otherComplaint', ''),
            details=request.POST.get('complaintDetails', '')
        )
        return render(request, 'complaint.html', {'success': 'Complaint submitted.'})

    return render(request, 'complaint.html')


# ------------------------
# ROOM BOOKING - SLOT BASED
# ------------------------
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from datetime import datetime, date
from django.utils.timezone import now
from .models import RoomBooking

@login_required
def room_booking_view(request):
    if request.method == 'POST':

        date_str = request.POST.get('roomDate')
        slot_str = request.POST.get('roomSlot')
        people = request.POST.get('roomPeople')

        if not (date_str and slot_str and people):
            return render(request, 'room_booking.html', {
                'error': 'All fields are required.'
            })

        # Validate people count
        try:
            people = int(people)
        except:
            return render(request, 'room_booking.html', {
                'error': 'People count must be a number.'
            })

        if people < 1:
            return render(request, 'room_booking.html', {
                'error': 'Minimum 1 person required.'
            })

        if people > 10:
            return render(request, 'room_booking.html', {
                'error': 'Maximum 10 people allowed.'
            })

        # Parse date
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
        except:
            return render(request, 'room_booking.html', {
                'error': 'Invalid date format.'
            })

        # Past date not allowed
        if date_obj < date.today():
            return render(request, 'room_booking.html', {
                'error': 'Cannot book for past dates.'
            })

        # Sunday restriction
        if date_obj.weekday() == 6:
            return render(request, 'room_booking.html', {
                'error': 'Bookings are not allowed on Sundays.'
            })

        # Parse slot -> "HH:MM-HH:MM"
        try:
            start_str, end_str = slot_str.split("-")
            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time()
        except:
            return render(request, 'room_booking.html', {
                'error': 'Invalid time slot format.'
            })

        # Time bounds (9:00 to 18:00)
        start_minutes = start_time.hour * 60 + start_time.minute
        end_minutes = end_time.hour * 60 + end_time.minute

        if start_minutes < 9 * 60 or end_minutes > 18 * 60:
            return render(request, 'room_booking.html', {
                'error': 'Bookings allowed only between 9 AM and 6 PM.'
            })

        # Logical end > start
        if end_minutes <= start_minutes:
            return render(request, 'room_booking.html', {
                'error': 'End time must be greater than start time.'
            })

        # Max duration = exactly 1 hour slot
        if (end_minutes - start_minutes) != 60:
            return render(request, 'room_booking.html', {
                'error': 'Invalid slot. Slots must be exactly 1 hour.'
            })

        # If booking for today → block past current slots
        current_dt = now()

        if date_obj == current_dt.date():
            slot_start_dt = datetime.combine(date_obj, start_time)

            if slot_start_dt.time() <= current_dt.time():
                return render(request, 'room_booking.html', {
                    'error': 'Selected slot has already passed.'
                })

        # Prevent double booking -> same slot & same date
        slot_taken = RoomBooking.objects.filter(
            date=date_obj,
            start_time=start_time,
            end_time=end_time
        ).exists()

        if slot_taken:
            return render(request, 'room_booking.html', {
                'error': 'This slot is already booked. Try another one.'
            })

        # Create booking
        RoomBooking.objects.create(
            user=request.user,
            date=date_obj,
            start_time=start_time,
            end_time=end_time,
            people=people
        )

        return render(request, 'room_booking.html', {
            'success': 'Room booked successfully!'
        })

    return render(request, 'room_booking.html')


from django.http import JsonResponse
from .models import RoomBooking

@login_required
def booked_slots_api(request):
    date_value = request.GET.get('date')
    if not date_value:
        return JsonResponse([], safe=False)

    bookings = RoomBooking.objects.filter(date=date_value)

    taken = []
    for b in bookings:
        s = f"{b.start_time.strftime('%H:%M')}-{b.end_time.strftime('%H:%M')}"
        taken.append(s)

    return JsonResponse(taken, safe=False)

# ------------------------
# SEARCH

# ------------------------
# LOGOUT
# ------------------------
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


