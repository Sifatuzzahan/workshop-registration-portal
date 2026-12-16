import secrets

from django.db import IntegrityError, models, transaction


class Workshop(models.Model):
    code = models.CharField(max_length=20, unique=True, help_text="Unique code, e.g. PY101")
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration = models.CharField(max_length=50, help_text='e.g. "4 weeks" or "12 hours"')
    venue = models.CharField(max_length=150, help_text='Location or "Online"')
    scheduled_date = models.DateField()
    registration_open = models.BooleanField(default=True)

    class Meta:
        ordering = ["scheduled_date", "code"]

    def __str__(self):
        return f"{self.code} - {self.title}"


class Registration(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"

    ID_PREFIX = "REG-"

    registration_id = models.CharField(max_length=12, unique=True, editable=False)
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    # PROTECT: a workshop cannot be deleted while registrations point to it
    workshop = models.ForeignKey(
        Workshop, on_delete=models.PROTECT, related_name="registrations"
    )
    message = models.TextField(blank=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return self.registration_id

    @classmethod
    def generate_registration_id(cls):
        """REG- + 8 random uppercase hex characters, checked against existing rows."""
        while True:
            candidate = f"{cls.ID_PREFIX}{secrets.token_hex(4).upper()}"
            if not cls.objects.filter(registration_id=candidate).exists():
                return candidate

    def save(self, *args, **kwargs):
        if self.registration_id:
            return super().save(*args, **kwargs)
        # The unique constraint is the real guarantee; retry if two requests
        # ever generate the same ID at the same moment.
        for attempt in range(5):
            self.registration_id = self.generate_registration_id()
            try:
                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                self.registration_id = ""
                if attempt == 4:
                    raise
