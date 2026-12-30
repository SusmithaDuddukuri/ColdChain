from django.db import models
from django.urls import reverse

from .employee import Employee


class DutyHoursLog(models.Model):
    """Duty Hours Log record in the Workforce module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(Employee, verbose_name="Employee",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="duty_hours_log_items")
    driver_ref = models.CharField("Driver ref", max_length=200, blank=True)
    driving_hours = models.DecimalField("Driving hours", max_digits=14, decimal_places=2, null=True, blank=True)
    rest_hours = models.DecimalField("Rest hours", max_digits=14, decimal_places=2, null=True, blank=True)
    limit_breached = models.BooleanField("Limit breached", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "duty hours log"
        verbose_name_plural = "duty hours logs"
        indexes = [models.Index(fields=["status"], name="duty_hours_log_131_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("workforce:duty_hours_log_detail", args=[self.pk])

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
            "driver_ref": self.driver_ref,
            "driving_hours": None if self.driving_hours is None else str(self.driving_hours),
            "rest_hours": None if self.rest_hours is None else str(self.rest_hours),
            "limit_breached": self.limit_breached,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
