from django.db import models
from django.urls import reverse

from .guard_post import GuardPost


class FireExtinguisher(models.Model):
    """Fire Extinguisher record in the Security module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(GuardPost, verbose_name="Guard Post",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="fire_extinguisher_items")
    capacity_kg = models.DecimalField("Capacity (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    agent_type = models.CharField("Agent type", max_length=200, blank=True)
    next_refill_date = models.DateField("Next refill date", null=True, blank=True)
    pressure_ok = models.BooleanField("Pressure ok", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "fire extinguisher"
        verbose_name_plural = "fire extinguishers"
        indexes = [models.Index(fields=["status"], name="fire_extinguisher_188_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("security:fire_extinguisher_detail", args=[self.pk])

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
            "capacity_kg": None if self.capacity_kg is None else str(self.capacity_kg),
            "agent_type": self.agent_type,
            "next_refill_date": None if self.next_refill_date is None else str(self.next_refill_date),
            "pressure_ok": self.pressure_ok,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
