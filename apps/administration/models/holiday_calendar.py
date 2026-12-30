from django.db import models
from django.urls import reverse

from .branch import Branch


class HolidayCalendar(models.Model):
    """Holiday Calendar record in the Administration module."""

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        SCHEDULED = "SCHEDULED", "Scheduled"
        RUNNING = "RUNNING", "Running"
        DONE = "DONE", "Done"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.PLANNED)
    parent = models.ForeignKey(Branch, verbose_name="Branch",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="holiday_calendar_items")
    holiday_date = models.DateField("Holiday date", null=True, blank=True)
    region_name = models.CharField("Region name", max_length=200, blank=True)
    optional_holiday = models.BooleanField("Optional holiday", default=False)
    working_hours = models.IntegerField("Working hours", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "holiday calendar"
        verbose_name_plural = "holiday calendars"
        indexes = [models.Index(fields=["status"], name="holiday_calendar_231_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("administration:holiday_calendar_detail", args=[self.pk])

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
            "holiday_date": None if self.holiday_date is None else str(self.holiday_date),
            "region_name": self.region_name,
            "optional_holiday": self.optional_holiday,
            "working_hours": self.working_hours,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
