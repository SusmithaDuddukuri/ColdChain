from django.db import models
from django.urls import reverse

from .service_workshop import ServiceWorkshop


class BreakdownTicket(models.Model):
    """Breakdown Ticket record in the Maintenance module."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)
    parent = models.ForeignKey(ServiceWorkshop, verbose_name="Service Workshop",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="breakdown_ticket_items")
    downtime_hours = models.DecimalField("Downtime hours", max_digits=14, decimal_places=2, null=True, blank=True)
    asset_ref = models.CharField("Asset ref", max_length=200, blank=True)
    roadside = models.BooleanField("Roadside", default=False)
    repair_cost_inr = models.DecimalField("Repair cost (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "breakdown ticket"
        verbose_name_plural = "breakdown tickets"
        indexes = [models.Index(fields=["status"], name="breakdown_ticket_75_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("maintenance:breakdown_ticket_detail", args=[self.pk])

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
            "downtime_hours": None if self.downtime_hours is None else str(self.downtime_hours),
            "asset_ref": self.asset_ref,
            "roadside": self.roadside,
            "repair_cost_inr": None if self.repair_cost_inr is None else str(self.repair_cost_inr),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
