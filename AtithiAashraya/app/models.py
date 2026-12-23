from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F, Q


class User(AbstractUser):
    class Role(models.TextChoices):
        PLATFORM_OWNER = "PLATFORM_OWNER"
        HOTEL_ADMIN = "HOTEL_ADMIN"
        RECEPTIONIST = "RECEPTIONIST"
        HOUSEKEEPING = "HOUSEKEEPING"
        GUEST = "GUEST"

    first_name = None
    last_name = None
    date_joined = None
    REQUIRED_FIELDS = ["email", "full_name", "phone_number"]

    user_id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.GUEST)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username


class Hotel(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE"
        INACTIVE = "INACTIVE"
        SUSPENDED = "SUSPENDED"

    hotel_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=200)
    hotel_type = models.CharField(max_length=50)
    star_rating = models.PositiveSmallIntegerField(null=True, blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    check_in_time = models.TimeField()
    check_out_time = models.TimeField()
    cancellation_policy = models.TextField(blank=True)
    pan_number = models.CharField(max_length=30, blank=True)
    registration_number = models.CharField(max_length=100, unique=True)
    vat_number = models.CharField(max_length=30, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class HotelImage(models.Model):
    hotel_image_id = models.BigAutoField(primary_key=True)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="images")
    image_path = models.ImageField(upload_to="hotels/")
    is_cover = models.BooleanField(default=False)


class HotelRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        APPROVED = "APPROVED"
        REJECTED = "REJECTED"

    request_id = models.BigAutoField(primary_key=True)
    request_reference = models.CharField(max_length=30, unique=True)
    hotel = models.ForeignKey(Hotel, on_delete=models.SET_NULL, null=True, blank=True, related_name="requests")
    submitted_by_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="submitted_requests")
    reviewed_by_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_requests")
    hotel_name = models.CharField(max_length=200)
    hotel_type = models.CharField(max_length=50)
    star_rating = models.PositiveSmallIntegerField(null=True, blank=True)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)
    check_in_time = models.TimeField()
    check_out_time = models.TimeField()
    cancellation_policy = models.TextField(blank=True)
    pan_number = models.CharField(max_length=30, blank=True)
    owner_name = models.CharField(max_length=150)
    owner_email = models.EmailField()
    owner_phone = models.CharField(max_length=20)
    registration_number = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    rejection_reason = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.hotel_name


class RequestDocument(models.Model):
    request_document_id = models.BigAutoField(primary_key=True)
    request = models.ForeignKey(HotelRequest, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField(max_length=50)
    file_path = models.FileField(upload_to="requests/documents/")


class RequestImage(models.Model):
    request_image_id = models.BigAutoField(primary_key=True)
    request = models.ForeignKey(HotelRequest, on_delete=models.CASCADE, related_name="images")
    image_path = models.ImageField(upload_to="requests/images/")
    is_cover = models.BooleanField(default=False)


class RequestRoomType(models.Model):
    request_room_type_id = models.BigAutoField(primary_key=True)
    request = models.ForeignKey(HotelRequest, on_delete=models.CASCADE, related_name="room_types")
    name = models.CharField(max_length=100)
    number_of_rooms = models.PositiveIntegerField()
    max_guests = models.PositiveSmallIntegerField()
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    image_path = models.ImageField(upload_to="requests/rooms/", blank=True)


class StaffProfile(models.Model):
    staff_id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="staff_profile")
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="staff")
    position = models.CharField(max_length=100)
    shift = models.CharField(max_length=50, blank=True)
    assigned_floors = models.CharField(max_length=100, blank=True)


class Facility(models.Model):
    facility_id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class RoomType(models.Model):
    room_type_id = models.BigAutoField(primary_key=True)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="room_types")
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    bed_type = models.CharField(max_length=50)
    max_guests = models.PositiveSmallIntegerField()
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    image_path = models.ImageField(upload_to="room_types/", blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["hotel", "name"], name="unique_room_type_per_hotel"),
        ]

    def __str__(self):
        return f"{self.hotel.name} - {self.name}"


class Room(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE"
        OCCUPIED = "OCCUPIED"
        NEEDS_CLEANING = "NEEDS_CLEANING"
        MAINTENANCE = "MAINTENANCE"

    room_id = models.BigAutoField(primary_key=True)
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="rooms")
    room_type = models.ForeignKey(RoomType, on_delete=models.RESTRICT, related_name="rooms")
    room_number = models.CharField(max_length=20)
    floor = models.IntegerField()
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    facilities = models.ManyToManyField(Facility, blank=True, related_name="rooms")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["hotel", "room_number"], name="unique_room_number_per_hotel"),
        ]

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

    booking_id = models.BigAutoField(primary_key=True)
    booking_reference = models.CharField(max_length=30, unique=True)
    hotel = models.ForeignKey(Hotel, on_delete=models.PROTECT, related_name="bookings")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    guest_name = models.CharField(max_length=150)
    guest_email = models.EmailField()
    guest_phone = models.CharField(max_length=20)
    source = models.CharField(max_length=30, default="ONLINE")
    check_in_date = models.DateField()
    check_out_date = models.DateField()
    num_guests = models.PositiveSmallIntegerField(default=1)
    estimated_arrival_time = models.TimeField(null=True, blank=True)
    special_requests = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(check_out_date__gt=F("check_in_date")), name="check_out_after_check_in"),
            models.CheckConstraint(condition=Q(num_guests__gt=0), name="guests_above_zero"),
        ]

    def __str__(self):
        return self.booking_reference


class BookingRoom(models.Model):
    booking_room_id = models.BigAutoField(primary_key=True)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="booking_rooms")
    room = models.ForeignKey(Room, on_delete=models.RESTRICT, related_name="booking_rooms")
    price_at_booking = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["booking", "room"], name="unique_room_per_booking"),
        ]


class StayRecord(models.Model):
    stay_id = models.BigAutoField(primary_key=True)
    booking = models.OneToOneField(Booking, on_delete=models.PROTECT, related_name="stay_record")
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_out_at = models.DateTimeField(null=True, blank=True)


class Payment(models.Model):
    class Method(models.TextChoices):
        KHALTI = "KHALTI"
        CASH = "CASH"

    class Status(models.TextChoices):
        PENDING = "PENDING"
        COMPLETED = "COMPLETED"
        FAILED = "FAILED"

    payment_id = models.BigAutoField(primary_key=True)
    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=10, choices=Method.choices)
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="payment_above_zero"),
        ]


class Invoice(models.Model):
    invoice_id = models.BigAutoField(primary_key=True)
    booking = models.OneToOneField(Booking, on_delete=models.PROTECT, related_name="invoice")
    invoice_number = models.CharField(max_length=30, unique=True)
    issue_date = models.DateField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    service_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    vat_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.invoice_number


class InvoiceItem(models.Model):
    invoice_item_id = models.BigAutoField(primary_key=True)
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    amount = models.DecimalField(max_digits=10, decimal_places=2)


class HousekeepingTask(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        IN_PROGRESS = "IN_PROGRESS"
        COMPLETED = "COMPLETED"

    class Priority(models.TextChoices):
        LOW = "LOW"
        NORMAL = "NORMAL"
        HIGH = "HIGH"

    task_id = models.BigAutoField(primary_key=True)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="tasks")
    staff = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    task_type = models.CharField(max_length=50)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.NORMAL)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)