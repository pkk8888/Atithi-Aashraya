from django.contrib import admin
from .models import (User, Facility, HotelRequest, Hotel, StaffProfile, RoomType,
                     Room, Booking, BookingRoom, StayRecord, Payment, Invoice,
                     InvoiceItem, HouseKeepingTask)

admin.site.register([User, Facility, HotelRequest, Hotel, StaffProfile, RoomType,
                     Room, Booking, BookingRoom, StayRecord, Payment, Invoice,
                     InvoiceItem, HouseKeepingTask])