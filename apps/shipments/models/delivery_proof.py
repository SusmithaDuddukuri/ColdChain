from django.db import models
from django.urls import reverse

from .shipment import Shipment


class DeliveryProof(models.Model):
    """Delivery Proof record in the Shipments module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Shipment, verbose_name="Shipment",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="delivery_proof_items")
    receiver_name = models.CharField("Receiver name", max_length=200, blank=True)
    delivered_temp_c = models.DecimalField("Delivered temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    signature_taken = models.BooleanField("Signature taken", default=False)
    delivery_date = models.DateField("Delivery date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "delivery proof"
        verbose_name_plural = "delivery proofs"
        indexes = [models.Index(fields=["status"], name="delivery_proof_40_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("shipments:delivery_proof_detail", args=[self.pk])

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
            "receiver_name": self.receiver_name,
            "delivered_temp_c": None if self.delivered_temp_c is None else str(self.delivered_temp_c),
            "signature_taken": self.signature_taken,
            "delivery_date": None if self.delivery_date is None else str(self.delivery_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
