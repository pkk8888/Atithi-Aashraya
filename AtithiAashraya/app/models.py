from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        PLATFORM_OWNER = "PLATFORM_OWNER"
        HOTEL_ADMIN = "HOTEL_ADMIN"
        RECEPTIONIST = "RECEPTIONIST"
        HOUSEKEEPING = "HOUSEKEEPING"
        GUEST = "GUEST"

    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.GUEST)

    def __str__(self):
        return self.username


class Facility(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class HotelRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        APPROVED = "APPROVED"
        REJECTED = "REJECTED"

    hotel_name = models.CharField(max_length=150)
    contact_name = models.CharField(max_length=150)
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    city = models.CharField(max_length=100)
    address = models.TextField()
    description = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    remarks = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(User, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="reviewed_requests")
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.hotel_name


class Hotel(models.Model):
    owner = models.ForeignKey(User, on_delete=models.PROTECT, related_name="hotels")
    request = models.OneToOneField(HotelRequest, null=True, blank=True,
                                   on_delete=models.SET_NULL)
    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100, blank=True)
    address = models.TextField()
    description = models.TextField(blank=True)
    cancellation_policy = models.TextField(blank=True)
    vat_percent = models.DecimalField(max_digits=5, decimal_places=2, default=13)
    service_charge_percent = models.DecimalField(max_digits=5, decimal_places=2, default=10)
    facilities = models.ManyToManyField(Facility, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class StaffProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="staff_profile")
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="staff")
    position = models.CharField(max_length=100)
    hire_date = models.DateField(null=True, blank=True)


class RoomType(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="room_types")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.PositiveIntegerField()
    facilities = models.ManyToManyField(Facility, blank=True)

    def __str__(self):
        return f"{self.hotel.name} - {self.name}"


class Room(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE"
        OCCUPIED = "OCCUPIED"
        NEEDS_CLEANING = "NEEDS_CLEANING"
        MAINTENANCE = "MAINTENANCE"

    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name="rooms")
    room_number = models.CharField(max_length=20)
    floor = models.CharField(max_length=10, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)

    class Meta:
        unique_together = ("room_type", "room_number")

    def __str__(self):
        return self.room_number


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        CONFIRMED = "CONFIRMED"
        CHECKED_IN = "CHECKED_IN"
        CHECKED_OUT = "CHECKED_OUT"
        CANCELLED = "CANCELLED"
        EXPIRED = "EXPIRED"

    class PaymentMethod(models.TextChoices):
        ONLINE = "ONLINE"
        PAY_AT_HOTEL = "PAY_AT_HOTEL"

    guest = models.ForeignKey(User, on_delete=models.PROTECT, related_name="bookings")
    hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT, related_name="bookings")
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    guests_count = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    payment_method = models.CharField(max_length=15, choices=PaymentMethod.choices)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    hold_expires_at = models.DateTimeField(null=True, blank=True)
    special_requests = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class BookingRoom(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="booking_rooms")
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="booking_rooms")
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ("booking", "room")


class StayRecord(models.Model):
    booking_room = models.OneToOneField(BookingRoom, on_delete=models.CASCADE,
                                        related_name="stay_record")
    actual_check_in = models.DateTimeField(null=True, blank=True)
    actual_check_out = models.DateTimeField(null=True, blank=True)
    checked_in_by = models.ForeignKey(User, null=True, blank=True,
                                      on_delete=models.SET_NULL, related_name="checkins_handled")
    notes = models.TextField(blank=True)


class Payment(models.Model):
    class Method(models.TextChoices):
        KHALTI = "KHALTI"
        CASH = "CASH"

    class Status(models.TextChoices):
        PENDING = "PENDING"
        COMPLETED = "COMPLETED"
        FAILED = "FAILED"

    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=10, choices=Method.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    transaction_id = models.CharField(max_length=100, blank=True)
    recorded_by = models.ForeignKey(User, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="payments_recorded")
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)


class Invoice(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="invoices")
    payment = models.OneToOneField(Payment, null=True, blank=True, on_delete=models.SET_NULL)
    invoice_number = models.CharField(max_length=30, unique=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    vat_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    service_charge_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    issued_at = models.DateTimeField(auto_now_add=True)


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    amount = models.DecimalField(max_digits=12, decimal_places=2)


class HouseKeepingTask(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        IN_PROGRESS = "IN_PROGRESS"
        COMPLETED = "COMPLETED"

    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="cleaning_tasks")
    assigned_to = models.ForeignKey(User, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="cleaning_assigned")
    assigned_by = models.ForeignKey(User, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="cleaning_created")
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)