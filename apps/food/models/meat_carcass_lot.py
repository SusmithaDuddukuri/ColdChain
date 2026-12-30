from django.db import models
from django.urls import reverse

from .food_producer import FoodProducer


class MeatCarcassLot(models.Model):
    """Meat Carcass Lot record in the Food Safety module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(FoodProducer, verbose_name="Food Producer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="meat_carcass_lot_items")
    carcass_count = models.IntegerField("Carcass count", null=True, blank=True)
    core_temp_c = models.DecimalField("Core temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    slaughter_date = models.DateField("Slaughter date", null=True, blank=True)
    vet_approved = models.BooleanField("Vet approved", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "meat carcass lot"
        verbose_name_plural = "meat carcass lots"
        indexes = [models.Index(fields=["status"], name="meat_carcass_lot_162_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("food:meat_carcass_lot_detail", args=[self.pk])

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
            "carcass_count": self.carcass_count,
            "core_temp_c": None if self.core_temp_c is None else str(self.core_temp_c),
            "slaughter_date": None if self.slaughter_date is None else str(self.slaughter_date),
            "vet_approved": self.vet_approved,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
