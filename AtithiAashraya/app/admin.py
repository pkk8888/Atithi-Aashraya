from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (User, Hotel, HotelImage, HotelRequest, RequestDocument,
                     RequestImage, RequestRoomType, StaffProfile, RoomType, Room,
                     Facility, Booking, BookingRoom, StayRecord, Payment, Invoice,
                     InvoiceItem, HousekeepingTask)


@admin.register(User)
class AppUserAdmin(UserAdmin):
    list_display = ["username", "full_name", "email", "role", "is_active"]
    search_fields = ["username", "full_name", "email"]
    fieldsets = [
        (None, {"fields": ["username", "password"]}),
        ("Profile", {"fields": ["full_name", "email", "phone_number", "role"]}),
        ("Permissions", {"fields": ["is_active", "is_staff", "is_superuser",
                                    "groups", "user_permissions"]}),
    ]
    add_fieldsets = [(None, {"fields": ["username", "full_name", "email",
                                        "phone_number", "role",
                                        "password1", "password2"]})]


# RoomFacility has a composite key, which Django admin does not support.
admin.site.register([Hotel, HotelImage, HotelRequest, RequestDocument, RequestImage,
                     RequestRoomType, StaffProfile, RoomType, Room, Facility,
                     Booking, BookingRoom, StayRecord, Payment, Invoice,
                     InvoiceItem, HousekeepingTask])
