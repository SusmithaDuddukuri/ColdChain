from django.db import models
from django.urls import reverse

from .service_workshop import ServiceWorkshop


class CompressorService(models.Model):
    """Compressor Service record in the Maintenance module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(ServiceWorkshop, verbose_name="Service Workshop",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="compressor_service_items")
    oil_level_percent = models.IntegerField("Oil level (%)", null=True, blank=True)
    pressure_bar = models.DecimalField("Pressure bar", max_digits=14, decimal_places=2, null=True, blank=True)
    leak_found = models.BooleanField("Leak found", default=False)
    next_due_date = models.DateField("Next due date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "compressor service"
        verbose_name_plural = "compressor services"
        indexes = [models.Index(fields=["status"], name="compressor_service_78_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("maintenance:compressor_service_detail", args=[self.pk])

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
            "oil_level_percent": self.oil_level_percent,
            "pressure_bar": None if self.pressure_bar is None else str(self.pressure_bar),
            "leak_found": self.leak_found,
            "next_due_date": None if self.next_due_date is None else str(self.next_due_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
