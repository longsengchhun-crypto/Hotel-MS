from django.conf import settings
from django.db import models


class RoomType(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Amenity(models.Model):
    name = models.CharField(max_length=120, unique=True)
    icon = models.CharField(max_length=80, blank=True, help_text="Optional CSS icon class.")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Amenities"

    def __str__(self):
        return self.name


class Room(models.Model):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    CLEANING = "cleaning"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"

    STATUS_CHOICES = [
        (AVAILABLE, "Available"),
        (OCCUPIED, "Occupied"),
        (CLEANING, "Cleaning"),
        (MAINTENANCE, "Maintenance"),
        (OUT_OF_SERVICE, "Out of Service"),
    ]

    room_number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=160)
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name="rooms")
    description = models.TextField()
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    max_guests = models.PositiveSmallIntegerField(default=2)
    bed_type = models.CharField(max_length=120)
    room_size = models.CharField(max_length=80, blank=True)
    amenities = models.ManyToManyField(Amenity, blank=True, related_name="rooms")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=AVAILABLE)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["room_number"]

    def __str__(self):
        return f"{self.room_number} - {self.name}"

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first() or self.images.first()

    @property
    def accepts_reservations(self):
        return self.is_active and self.status not in {self.MAINTENANCE, self.OUT_OF_SERVICE}

    def is_available_for_dates(self, check_in, check_out):
        if not check_in or not check_out or check_out <= check_in:
            return False
        if not self.accepts_reservations:
            return False
        from bookings.models import Booking

        return not Booking.objects.filter(
            room=self,
            status__in=Booking.blocking_statuses(),
            check_in__lt=check_out,
            check_out__gt=check_in,
        ).exists()


class RoomImage(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="rooms/", blank=True, null=True)
    external_url = models.URLField(blank=True)
    caption = models.CharField(max_length=160, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_primary", "id"]

    def __str__(self):
        return self.caption or f"Image for {self.room}"

    @property
    def source(self):
        if self.image:
            return self.image.url
        return self.external_url


class MaintenanceLog(models.Model):
    REPORTED = "reported"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"

    STATUS_CHOICES = [
        (REPORTED, "Reported"),
        (IN_PROGRESS, "In Progress"),
        (RESOLVED, "Resolved"),
    ]

    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="maintenance_logs")
    issue_title = models.CharField(max_length=160)
    description = models.TextField()
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default=REPORTED)
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reported_maintenance",
    )
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resolved_maintenance",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.room} - {self.issue_title}"
