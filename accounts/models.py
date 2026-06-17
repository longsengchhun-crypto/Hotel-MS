from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    SUPER_ADMIN = "super_admin"
    OWNER = "owner"
    MANAGER = "manager"
    RECEPTIONIST = "receptionist"
    HOUSEKEEPING = "housekeeping"
    ACCOUNTANT = "accountant"
    GUEST = "guest"

    ROLE_CHOICES = [
        (SUPER_ADMIN, "Super Admin"),
        (OWNER, "Hotel Owner"),
        (MANAGER, "Manager"),
        (RECEPTIONIST, "Receptionist"),
        (HOUSEKEEPING, "Housekeeping"),
        (ACCOUNTANT, "Accountant"),
        (GUEST, "Guest"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=40, blank=True)
    nationality = models.CharField(max_length=80, blank=True)
    passport_or_id = models.CharField(max_length=80, blank=True)
    address = models.TextField(blank=True)
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default=GUEST)
    internal_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["full_name", "user__email"]

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        return self.full_name or self.user.get_full_name() or self.user.email or self.user.username

    @property
    def is_staff_role(self):
        return self.role != self.GUEST


@receiver(post_save, sender=User)
def create_or_update_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(
            user=instance,
            full_name=instance.get_full_name() or instance.email or instance.username,
            role=Profile.SUPER_ADMIN if instance.is_superuser else Profile.GUEST,
        )
    else:
        Profile.objects.get_or_create(
            user=instance,
            defaults={
                "full_name": instance.get_full_name() or instance.email or instance.username,
                "role": Profile.SUPER_ADMIN if instance.is_superuser else Profile.GUEST,
            },
        )
