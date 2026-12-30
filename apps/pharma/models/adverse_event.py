from django.db import models
from django.urls import reverse

from .vaccine_lot import VaccineLot


class AdverseEvent(models.Model):
    """Adverse Event record in the Pharma & Vaccines module."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)
    parent = models.ForeignKey(VaccineLot, verbose_name="Vaccine Lot",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="adverse_event_items")
    lot_ref = models.CharField("Lot ref", max_length=200, blank=True)
    patient_count = models.IntegerField("Patient count", null=True, blank=True)
    severity_score = models.IntegerField("Severity score", null=True, blank=True)
    reported_to_authority = models.BooleanField("Reported to authority", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "adverse event"
        verbose_name_plural = "adverse events"
        indexes = [models.Index(fields=["status"], name="adverse_event_154_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("pharma:adverse_event_detail", args=[self.pk])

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
            "lot_ref": self.lot_ref,
            "patient_count": self.patient_count,
            "severity_score": self.severity_score,
            "reported_to_authority": self.reported_to_authority,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
