from django.db import models
from django.urls import reverse

from .food_producer import FoodProducer


class PrecoolingRun(models.Model):
    """Precooling Run record in the Food Safety module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(FoodProducer, verbose_name="Food Producer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="precooling_run_items")
    entry_temp_c = models.DecimalField("Entry temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    exit_temp_c = models.DecimalField("Exit temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    duration_minutes = models.IntegerField("Duration (minutes)", null=True, blank=True)
    method_name = models.CharField("Method name", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "precooling run"
        verbose_name_plural = "precooling runs"
        indexes = [models.Index(fields=["status"], name="precooling_run_158_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("food:precooling_run_detail", args=[self.pk])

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
            "entry_temp_c": None if self.entry_temp_c is None else str(self.entry_temp_c),
            "exit_temp_c": None if self.exit_temp_c is None else str(self.exit_temp_c),
            "duration_minutes": self.duration_minutes,
            "method_name": self.method_name,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
