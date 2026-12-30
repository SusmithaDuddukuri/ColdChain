from django.db import models
from django.urls import reverse

from .food_producer import FoodProducer


class DairyTankerLoad(models.Model):
    """Dairy Tanker Load record in the Food Safety module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    parent = models.ForeignKey(FoodProducer, verbose_name="Food Producer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="dairy_tanker_load_items")
    litres = models.DecimalField("Litres", max_digits=14, decimal_places=2, null=True, blank=True)
    fat_percent = models.DecimalField("Fat (%)", max_digits=14, decimal_places=2, null=True, blank=True)
    receipt_temp_c = models.DecimalField("Receipt temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    antibiotic_free = models.BooleanField("Antibiotic free", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "dairy tanker load"
        verbose_name_plural = "dairy tanker loads"
        indexes = [models.Index(fields=["status"], name="dairy_tanker_load_160_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("food:dairy_tanker_load_detail", args=[self.pk])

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
            "litres": None if self.litres is None else str(self.litres),
            "fat_percent": None if self.fat_percent is None else str(self.fat_percent),
            "receipt_temp_c": None if self.receipt_temp_c is None else str(self.receipt_temp_c),
            "antibiotic_free": self.antibiotic_free,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
