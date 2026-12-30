from django.db import models
from django.urls import reverse

from .service_workshop import ServiceWorkshop


class TechnicianProfile(models.Model):
    """Technician Profile record in the Maintenance module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PROBATION = "PROBATION", "Probation"
        INACTIVE = "INACTIVE", "Inactive"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(ServiceWorkshop, verbose_name="Service Workshop",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="technician_profile_items")
    skill_level = models.CharField("Skill level", max_length=200, blank=True)
    phone_number = models.CharField("Phone number", max_length=200, blank=True)
    certified_refrigeration = models.BooleanField("Certified refrigeration", default=False)
    hourly_rate_inr = models.DecimalField("Hourly rate (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "technician profile"
        verbose_name_plural = "technician profiles"
        indexes = [models.Index(fields=["status"], name="technician_profile_81_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("maintenance:technician_profile_detail", args=[self.pk])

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
            "skill_level": self.skill_level,
            "phone_number": self.phone_number,
            "certified_refrigeration": self.certified_refrigeration,
            "hourly_rate_inr": None if self.hourly_rate_inr is None else str(self.hourly_rate_inr),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
