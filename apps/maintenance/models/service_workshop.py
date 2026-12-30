from django.db import models
from django.urls import reverse


class ServiceWorkshop(models.Model):
    """Service Workshop record in the Maintenance module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PROBATION = "PROBATION", "Probation"
        INACTIVE = "INACTIVE", "Inactive"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    city = models.CharField("City", max_length=200, blank=True)
    bay_count = models.IntegerField("Bay count", null=True, blank=True)
    contact_phone = models.CharField("Contact phone", max_length=200, blank=True)
    emergency_service = models.BooleanField("Emergency service", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "service workshop"
        verbose_name_plural = "service workshops"
        indexes = [models.Index(fields=["status"], name="service_workshop_72_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("maintenance:service_workshop_detail", args=[self.pk])

    def next_status(self):
        """Return the status that follows the current one, or None at the end."""
        order = list(self.Status.values)
        position = order.index(self.status)
        return order[position + 1] if position + 1 < len(order) else None

    def as_dict(self):
        return {
            "id": self.pk,
            "code": self.code,
            "name": self.name,
            "status": self.status,
            "city": self.city,
            "bay_count": self.bay_count,
            "contact_phone": self.contact_phone,
            "emergency_service": self.emergency_service,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
