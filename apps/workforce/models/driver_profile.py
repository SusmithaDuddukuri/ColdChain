from django.db import models
from django.urls import reverse

from .employee import Employee


class DriverProfile(models.Model):
    """Driver Profile record in the Workforce module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PROBATION = "PROBATION", "Probation"
        INACTIVE = "INACTIVE", "Inactive"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Employee, verbose_name="Employee",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="driver_profile_items")
    licence_number = models.CharField("Licence number", max_length=200, blank=True)
    licence_expiry = models.DateField("Licence expiry", null=True, blank=True)
    experience_years = models.IntegerField("Experience years", null=True, blank=True)
    hazmat_certified = models.BooleanField("Hazmat certified", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "driver profile"
        verbose_name_plural = "driver profiles"
        indexes = [models.Index(fields=["status"], name="driver_profile_121_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("workforce:driver_profile_detail", args=[self.pk])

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
            "parent": self.parent_id,
            "licence_number": self.licence_number,
            "licence_expiry": None if self.licence_expiry is None else str(self.licence_expiry),
            "experience_years": self.experience_years,
            "hazmat_certified": self.hazmat_certified,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
