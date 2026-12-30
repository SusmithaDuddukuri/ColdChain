from django.db import models
from django.urls import reverse

from .food_producer import FoodProducer


class HarvestLot(models.Model):
    """Harvest Lot record in the Food Safety module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(FoodProducer, verbose_name="Food Producer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="harvest_lot_items")
    crop_name = models.CharField("Crop name", max_length=200, blank=True)
    weight_kg = models.DecimalField("Weight (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    harvest_date = models.DateField("Harvest date", null=True, blank=True)
    field_temp_c = models.DecimalField("Field temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "harvest lot"
        verbose_name_plural = "harvest lots"
        indexes = [models.Index(fields=["status"], name="harvest_lot_157_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("food:harvest_lot_detail", args=[self.pk])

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
            "crop_name": self.crop_name,
            "weight_kg": None if self.weight_kg is None else str(self.weight_kg),
            "harvest_date": None if self.harvest_date is None else str(self.harvest_date),
            "field_temp_c": None if self.field_temp_c is None else str(self.field_temp_c),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
