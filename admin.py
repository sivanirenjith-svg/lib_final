from django.contrib import admin
from django.utils.safestring import mark_safe
from .models import Book, FavoriteBook, Complaint, RoomBooking, Issue, LibraryUser

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "category", "language", "thumbnail")
    search_fields = ("title", "author", "category", "language")
    
    # Ensure all fields appear in edit page
    fields = ("title", "author", "category", "language", "available", "cover_url")

    def thumbnail(self, obj):
        if obj.cover_url:
            return mark_safe(f"<img src='{obj.cover_url}' style='height:60px;border-radius:4px;' />")
        return "No Image"
    thumbnail.short_description = "Cover"

admin.site.register(FavoriteBook)
admin.site.register(Complaint)
admin.site.register(RoomBooking)
admin.site.register(Issue)
admin.site.register(LibraryUser)
from .models import LibraryStats

admin.site.register(LibraryStats)