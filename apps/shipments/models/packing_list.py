from django.db import models
from django.urls import reverse

from .shipment import Shipment


class PackingList(models.Model):
    """Packing List record in the Shipments module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Shipment, verbose_name="Shipment",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="packing_list_items")
    box_count = models.IntegerField("Box count", null=True, blank=True)
    gross_kg = models.DecimalField("Gross (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    net_kg = models.DecimalField("Net (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    dry_ice_kg = models.DecimalField("Dry ice (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "packing list"
        verbose_name_plural = "packing lists"
        indexes = [models.Index(fields=["status"], name="packing_list_45_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("shipments:packing_list_detail", args=[self.pk])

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
            "box_count": self.box_count,
            "gross_kg": None if self.gross_kg is None else str(self.gross_kg),
            "net_kg": None if self.net_kg is None else str(self.net_kg),
            "dry_ice_kg": None if self.dry_ice_kg is None else str(self.dry_ice_kg),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
