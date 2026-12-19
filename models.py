import secrets
from django.db import models


class Workshop(models.Model):
    workshop_code = models.CharField(
        max_length=20,
        unique=True,
        help_text="Unique identifier such as PY101.",
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration = models.CharField(
        max_length=100,
        help_text='Duration such as "4 weeks" or "12 hours".',
    )
    venue = models.CharField(
        max_length=200,
        help_text='Physical location or "Online".',
    )
    scheduled_date = models.DateField()
    registration_open = models.BooleanField(default=True)

    class Meta:
        ordering = ["scheduled_date", "workshop_code"]

    def __str__(self):
        return f"{self.workshop_code} — {self.title}"


class Registration(models.Model):
    STATUS_PENDING = "Pending"
    STATUS_CONFIRMED = "Confirmed"
    STATUS_CANCELLED = "Cancelled"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    registration_id = models.CharField(
        max_length=12,
        unique=True,
        editable=False,
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    workshop = models.ForeignKey(
        Workshop,
        on_delete=models.PROTECT,
        related_name="registrations",
    )
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.registration_id} ({self.full_name})"

    @classmethod
    def generate_unique_registration_id(cls):
        while True:
            hex_part = secrets.token_hex(4).upper()
            candidate = f"REG-{hex_part}"
            if not cls.objects.filter(registration_id=candidate).exists():
                return candidate

    def save(self, *args, **kwargs):
        if not self.registration_id:
            self.registration_id = self.generate_unique_registration_id()
        else:
            self.registration_id = self.registration_id.strip().upper()
        super().save(*args, **kwargs)
