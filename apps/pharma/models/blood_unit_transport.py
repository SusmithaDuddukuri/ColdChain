from django.db import models
from django.urls import reverse

from .vaccine_lot import VaccineLot


class BloodUnitTransport(models.Model):
    """Blood Unit Transport record in the Pharma & Vaccines module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    parent = models.ForeignKey(VaccineLot, verbose_name="Vaccine Lot",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="blood_unit_transport_items")
    blood_group = models.CharField("Blood group", max_length=200, blank=True)
    unit_count = models.IntegerField("Unit count", null=True, blank=True)
    collected_date = models.DateField("Collected date", null=True, blank=True)
    crossmatched = models.BooleanField("Crossmatched", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "blood unit transport"
        verbose_name_plural = "blood unit transports"
        indexes = [models.Index(fields=["status"], name="blood_unit_transpo_153_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("pharma:blood_unit_transport_detail", args=[self.pk])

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
            "blood_group": self.blood_group,
            "unit_count": self.unit_count,
            "collected_date": None if self.collected_date is None else str(self.collected_date),
            "crossmatched": self.crossmatched,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
