from django.db import models
from django.urls import reverse

from .route import Route


class DeliveryWindow(models.Model):
    """Delivery Window record in the Routes module."""

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        SCHEDULED = "SCHEDULED", "Scheduled"
        RUNNING = "RUNNING", "Running"
        DONE = "DONE", "Done"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.PLANNED)
    parent = models.ForeignKey(Route, verbose_name="Route",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="delivery_window_items")
    opens_hour = models.IntegerField("Opens hour", null=True, blank=True)
    closes_hour = models.IntegerField("Closes hour", null=True, blank=True)
    weekday_name = models.CharField("Weekday name", max_length=200, blank=True)
    strict = models.BooleanField("Strict", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "delivery window"
        verbose_name_plural = "delivery windows"
        indexes = [models.Index(fields=["status"], name="delivery_window_51_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("routes:delivery_window_detail", args=[self.pk])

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
            "opens_hour": self.opens_hour,
            "closes_hour": self.closes_hour,
            "weekday_name": self.weekday_name,
            "strict": self.strict,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
