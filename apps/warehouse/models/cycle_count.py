from django.db import models
from django.urls import reverse

from .warehouse import Warehouse


class CycleCount(models.Model):
    """Cycle Count record in the Warehouses module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(Warehouse, verbose_name="Warehouse",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="cycle_count_items")
    expected_qty = models.IntegerField("Expected qty", null=True, blank=True)
    counted_qty = models.IntegerField("Counted qty", null=True, blank=True)
    variance_qty = models.IntegerField("Variance qty", null=True, blank=True)
    counted_by = models.CharField("Counted by", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "cycle count"
        verbose_name_plural = "cycle counts"
        indexes = [models.Index(fields=["status"], name="cycle_count_21_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("warehouse:cycle_count_detail", args=[self.pk])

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
            "expected_qty": self.expected_qty,
            "counted_qty": self.counted_qty,
            "variance_qty": self.variance_qty,
            "counted_by": self.counted_by,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
