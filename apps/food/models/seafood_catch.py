from django.db import models
from django.urls import reverse

from .food_producer import FoodProducer


class SeafoodCatch(models.Model):
    """Seafood Catch record in the Food Safety module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(FoodProducer, verbose_name="Food Producer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="seafood_catch_items")
    species_name = models.CharField("Species name", max_length=200, blank=True)
    weight_kg = models.DecimalField("Weight (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    vessel_name = models.CharField("Vessel name", max_length=200, blank=True)
    ice_ratio = models.DecimalField("Ice ratio", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "seafood catch"
        verbose_name_plural = "seafood catches"
        indexes = [models.Index(fields=["status"], name="seafood_catch_161_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("food:seafood_catch_detail", args=[self.pk])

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
            "species_name": self.species_name,
            "weight_kg": None if self.weight_kg is None else str(self.weight_kg),
            "vessel_name": self.vessel_name,
            "ice_ratio": None if self.ice_ratio is None else str(self.ice_ratio),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
